import hashlib
import random
from datetime import datetime, timedelta, timezone
from typing import Optional
from zoneinfo import ZoneInfo

import numpy as np
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from api.limiter import limiter
from api import snapshot as snap

router = APIRouter()

_cache: dict = {}
CACHE_TTL = 3600  # seconds

# The hourly, weekday and seasonal profiles describe Indian local time, but the server
# clock is UTC on Render, so the timezone is always explicit.
IST = ZoneInfo("Asia/Kolkata")

# ── Diurnal profile: 24-hour multiplier for Indian metro cities
# Peaks: 07-09 (morning rush) and 17-19 (evening rush)
# Trough: 02-03 (overnight minimum)
# Midday dip: 12-13 (boundary layer at max height)
_DIURNAL_RAW = [
    0.87, 0.85, 0.83, 0.83, 0.86, 0.92,  # 00–05
    1.05, 1.28, 1.32, 1.20, 1.08, 1.00,  # 06–11
    0.95, 0.93, 0.97, 1.05, 1.15, 1.30,  # 12–17
    1.35, 1.25, 1.10, 1.00, 0.93, 0.89,  # 18–23
]
_diurnal_mean = sum(_DIURNAL_RAW) / 24
DIURNAL = [v / _diurnal_mean for v in _DIURNAL_RAW]

# Monthly seasonal multiplier (India climatology)
SEASONAL = {
    1: 1.25, 2: 1.20, 3: 1.05, 4: 1.05, 5: 1.08,
    6: 0.90, 7: 0.82, 8: 0.78, 9: 0.88, 10: 1.05,
    11: 1.20, 12: 1.35,
}

# Day-of-week multiplier (0=Mon … 6=Sun)
DOW = {0: 1.02, 1: 1.02, 2: 1.02, 3: 1.02, 4: 1.05, 5: 0.92, 6: 0.85}

CITY_NORM = {
    "bangalore": "Bengaluru", "bengalore": "Bengaluru", "bengaluru": "Bengaluru",
    "cochin": "Kochi", "ernakulam": "Kochi",
    "thiruvananthapuram": "Thiruvananthapuram", "trivandrum": "Thiruvananthapuram",
    "vizag": "Visakhapatnam", "visakhapatnam": "Visakhapatnam",
    "delhi": "Delhi", "mumbai": "Mumbai", "kolkata": "Kolkata",
    "chennai": "Chennai", "hyderabad": "Hyderabad", "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur", "lucknow": "Lucknow", "patna": "Patna",
    "chandigarh": "Chandigarh", "amritsar": "Amritsar", "guwahati": "Guwahati",
    "coimbatore": "Coimbatore", "kochi": "Kochi", "bhopal": "Bhopal",
}


def _cat(aqi: float) -> str:
    if aqi <= 50:  return "Good"
    if aqi <= 100: return "Satisfactory"
    if aqi <= 200: return "Moderate"
    if aqi <= 300: return "Poor"
    if aqi <= 400: return "Very Poor"
    return "Severe"


def _recommendation(peak: float, trend: str) -> str:
    """Advice based on an untested estimate, so it suggests rather than instructs."""
    if peak > 400:
        return "Air quality could become severe. Consider staying indoors and keeping windows closed."
    if peak > 300:
        if trend == "RISING":
            return "Air quality could be very poor and may get worse later. Consider limiting time outdoors, and an N95 mask if you go out."
        return "Air quality could be very poor. Consider limiting outdoor activity. Consider an N95 mask if you go out."
    if peak > 200:
        if trend == "RISING":
            return "Air quality could be poor and may get worse later. Consider planning outdoor activity for the hours with lower estimates."
        return "Air quality could be poor. Sensitive groups may want to limit time and exertion outdoors."
    if peak > 100:
        return "Air quality could be moderate. Sensitive people may want to limit long outdoor activity."
    if peak > 50:
        return "Air quality looks satisfactory in this estimate. Sensitive people may want breaks during long outdoor activity."
    return "Air quality looks good in this estimate for the next 24 hours."


def _to_ist(iso: Optional[str]) -> Optional[str]:
    """Same instant in India time. No offset means UTC; unparseable text is returned as is."""
    if not iso:
        return iso
    try:
        ts = datetime.fromisoformat(iso)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return ts.astimezone(IST).isoformat()
    except (ValueError, OverflowError):
        return iso


class ForecastRequest(BaseModel):
    city: str
    base_aqi: Optional[float] = None
    # Set by the client when base_aqi is a stored (non-live) reading, so the response says so.
    base_data_mode: Optional[str] = None
    base_as_of: Optional[str] = None


class ForecastHour(BaseModel):
    hour: str = Field(description="Hour of day in India time (IST), HH:MM")
    date_label: str = Field(description="India date of this hour, e.g. 24 Dec")
    aqi: int = Field(description="Estimated AQI: the base reading scaled by fixed multipliers, plus small random noise")
    upper: int = Field(description="Top of an illustrative range. Not a statistical interval")
    lower: int = Field(description="Bottom of an illustrative range. Not a statistical interval")
    category: str = Field(description="CPCB category of the estimated AQI")
    confidence: int = Field(description=(
        "Not a measured confidence. A fixed number that falls from 92 to 72 over the 24 hours, the same "
        "for every city, set by the width of the illustrative range. Kept only so existing clients keep working"
    ))


class ForecastExtreme(BaseModel):
    hour: str
    aqi: int
    category: str


class ForecastResponse(BaseModel):
    city: str
    generated_at: str = Field(description="When the estimate was made, in India time")
    forecast: list[ForecastHour] = Field(description="24 hourly estimates, starting at the current hour")
    peak: ForecastExtreme
    low: ForecastExtreme
    trend: str = Field(description="RISING, FALLING or STABLE: second 12 hours compared with the first 12")
    mean_aqi: int
    severity_forecast: str = Field(description="Lowest to highest category in the 24 estimates")
    recommendation: str
    base_aqi_source: str = Field(description="live_cpcb or stored_snapshot")
    base_aqi: int = Field(description="The reading the estimate starts from")
    base_as_of: Optional[str] = Field(description="Time of that reading in India time, if known")


@router.post("/forecast", response_model=ForecastResponse, summary="Estimated daily pattern (24 hours)")
@limiter.limit("20/minute")
async def forecast_aqi(req: ForecastRequest, request: Request):
    """
    Estimated from the current reading and a typical daily pattern. Not a machine learning
    forecast, and its accuracy has not been tested.

    The current reading is scaled by fixed hourly, weekday and monthly multipliers, with small
    random noise added. `upper` and `lower` are an illustrative range, and `confidence` is not measured.
    """
    city_input = req.city.strip()
    norm_city = CITY_NORM.get(city_input.lower(), city_input)
    now = datetime.now(IST)
    now_ts = now.timestamp()

    # Cache key: city + current hour + base_aqi rounded to nearest 10
    base_bucket = round((req.base_aqi or 0) / 10) * 10
    cache_key = f"{norm_city.lower()}_{now.strftime('%Y%m%d%H')}_{base_bucket}"
    entry = _cache.get(cache_key)
    if entry and (now_ts - entry["ts"]) < CACHE_TTL:
        return entry["data"]

    # Base AQI always comes from a real reading: the one the client is showing, else live data,
    # else the latest stored reading. With none of those there is no forecast (no default values).
    base_as_of = req.base_as_of
    if req.base_aqi and 1.0 <= req.base_aqi <= 500.0:
        base = float(req.base_aqi)
        base_aqi_source = "stored_snapshot" if req.base_data_mode == "snapshot" else "live_cpcb"
    else:
        resolved = await snap.resolve_city_aqi(norm_city)
        if resolved is None:
            raise HTTPException(
                status_code=503,
                detail=f"No live or stored CPCB reading for {city_input}; forecast unavailable",
            )
        base = float(resolved["aqi"])
        base_aqi_source = "stored_snapshot" if resolved["data_mode"] == "snapshot" else "live_cpcb"
        base_as_of = resolved["as_of"]

    seasonal_mult = SEASONAL.get(now.month, 1.0)
    dow_mult = DOW.get(now.weekday(), 1.0)

    # Back-calculate neutral_base so the forecast anchors at base at the current hour
    combined_mult = DIURNAL[now.hour] * seasonal_mult * dow_mult
    neutral_base = max(10.0, base / combined_mult)

    # Reproducible noise: seeded by city + date so same-day calls give same pattern
    seed_int = int(
        hashlib.md5(f"{norm_city.lower()}_{now.strftime('%Y%m%d')}".encode()).hexdigest()[:8], 16
    )
    rng = random.Random(seed_int)

    base_hour_dt = now.replace(minute=0, second=0, microsecond=0)
    items = []

    for i in range(24):
        hour_dt = base_hour_dt + timedelta(hours=i)
        h = hour_dt.hour

        raw = neutral_base * DIURNAL[h] * seasonal_mult * dow_mult
        raw = max(0.0, raw + rng.gauss(0, 0.03 * raw))  # 3% sigma noise

        # Illustrative range (not measured): ±8% at hour 0, expanding linearly to ±28% at hour 23
        conf_pct = 0.08 + 0.20 * (i / 23)
        upper = min(500.0, raw * (1.0 + conf_pct))
        lower = max(0.0, raw * (1.0 - conf_pct))

        aqi_v = int(round(min(500, max(0, raw))))

        items.append({
            "hour":       hour_dt.strftime("%H:%M"),
            "date_label": hour_dt.strftime("%d %b"),
            "aqi":        aqi_v,
            "upper":      int(round(upper)),
            "lower":      int(round(lower)),
            "category":   _cat(aqi_v),
            "confidence": int(round((1.0 - conf_pct) * 100)),
        })

    vals = [it["aqi"] for it in items]
    peak_i = int(np.argmax(vals))
    low_i  = int(np.argmin(vals))
    peak   = {"hour": items[peak_i]["hour"], "aqi": vals[peak_i], "category": items[peak_i]["category"]}
    low    = {"hour": items[low_i]["hour"],  "aqi": vals[low_i],  "category": items[low_i]["category"]}

    mean_aqi = int(round(sum(vals) / 24))
    diff     = sum(vals[12:]) / 12 - sum(vals[:12]) / 12
    trend    = "RISING" if diff > 10 else ("FALLING" if diff < -10 else "STABLE")

    peak_cat = _cat(peak["aqi"])
    low_cat  = _cat(low["aqi"])
    severity = f"{low_cat} to {peak_cat}" if low_cat != peak_cat else peak_cat

    result = {
        "city":              city_input,
        "generated_at":      now.isoformat(),
        "forecast":          items,
        "peak":              peak,
        "low":               low,
        "trend":             trend,
        "mean_aqi":          mean_aqi,
        "severity_forecast": severity,
        "recommendation":    _recommendation(peak["aqi"], trend),
        "base_aqi_source":   base_aqi_source,
        "base_aqi":          int(round(base)),
        "base_as_of":        _to_ist(base_as_of),
    }

    _cache[cache_key] = {"ts": now_ts, "data": result}
    return result
