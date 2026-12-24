"""Does an hourly pattern beat simply repeating a stored reading? See README.md in this folder."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HORIZONS = (1, 3, 6, 12, 24)
TEST_DAYS = 4
VALIDATION_DAYS = 2
MIN_GAIN = 0.05
IST = "Asia/Kolkata"

# The multipliers the site used until December 2026, kept here only so they can be scored.
# Their weekday and month factors cancel out, because the estimate was anchored at the current reading.
FIXED = np.array([
    0.87, 0.85, 0.83, 0.83, 0.86, 0.92, 1.05, 1.28, 1.32, 1.20, 1.08, 1.00,
    0.95, 0.93, 0.97, 1.05, 1.15, 1.30, 1.35, 1.25, 1.10, 1.00, 0.93, 0.89,
])
NAMES = {"a": "Value stays the same", "b": "Same hour yesterday",
         "c": "Fixed multipliers (old)", "d": "Learned hourly pattern"}


def load(folder):
    """One column per city, one row per hour (India time). Missing hours stay missing."""
    series = {}
    for path in sorted(Path(folder).glob("hourly_*.json")):
        rows = json.loads(path.read_text(encoding="utf-8")).get("readings") or []
        if rows:
            times = pd.to_datetime([r["timestamp"] for r in rows], utc=True, format="ISO8601").tz_convert(IST)
            s = pd.Series([r["aqi"] for r in rows], index=times.floor("h"), dtype=float)
            series[path.stem[len("hourly_"):]] = s[~s.index.duplicated(keep="last")]
    frame = pd.DataFrame(series)
    return frame.reindex(pd.date_range(frame.index.min(), frame.index.max(), freq="h"))


def learn(train, per_city):
    """Hour-of-day factors: each reading divided by its city's mean that day, averaged by hour."""
    days = train.index.normalize()
    full = train.groupby(days).transform("count") >= 18
    ratio = (train / train.groupby(days).transform("mean")).where(full)
    by_hour = ratio.groupby(ratio.index.hour).mean().reindex(range(24))
    pooled = by_hour.mean(axis=1)
    if not per_city:
        by_hour = pd.DataFrame({c: pooled for c in train.columns})
    return by_hour.apply(lambda col: col.fillna(pooled)).fillna(1.0)


def score(data, start, factors):
    """Absolute errors for every origin and target at or after `start`. All methods share the same rows."""
    out = []
    hours = data.index.hour.to_numpy()
    fixed = pd.DataFrame({c: FIXED[hours] for c in data}, index=data.index)
    learned = pd.DataFrame({c: factors[c].to_numpy()[hours] for c in data}, index=data.index)
    for h in HORIZONS:
        base = data.shift(h)
        guess = {"a": base, "b": data.shift(24),
                 "c": (base * fixed / fixed.shift(h)).clip(0, 500),
                 "d": (base * learned / learned.shift(h)).clip(0, 500)}
        errors = pd.concat({m: (g - data).abs().stack() for m, g in guess.items()}, axis=1).dropna()
        errors.index.names = ["target", "city"]
        errors = errors.reset_index()
        errors = errors[errors["target"] - pd.Timedelta(hours=h) >= start]
        errors["h"] = h
        out.append(errors)
    return pd.concat(out)


def clearly_better(errors, seed=0):
    """The pre-set rule from README.md. Returns (decision, details)."""
    by_h = errors.groupby("h")[list("abcd")].mean()
    city = errors.groupby(["city", "h"])[list("abcd")].mean().groupby("city").mean()
    draws = np.random.default_rng(seed).integers(0, len(city), (4000, len(city)))
    detail, good = {}, True
    for rival in "ab":
        diff = (city["d"] - city[rival]).to_numpy()
        low, high = np.percentile(diff[draws].mean(axis=1), [2.5, 97.5])
        gain = 1 - by_h["d"].mean() / by_h[rival].mean()
        passed = bool(gain >= MIN_GAIN and high < 0 and (by_h["d"] <= by_h[rival]).all())
        detail[rival] = {"gain": gain, "low": low, "high": high,
                         "cities_better": int((diff < 0).sum()), "cities": len(diff), "passed": passed}
        good &= passed
    return good, detail


def markdown(frame):
    frame = frame.reset_index()
    cells = [[f"{v:.1f}" if isinstance(v, float) else str(v) for v in row] for row in frame.to_numpy(dtype=object)]
    return "\n".join("| " + " | ".join(r) + " |" for r in [list(map(str, frame.columns)), ["---"] * len(frame.columns), *cells])


def data_check(folder, data):
    count = data.notna().sum()
    longest = {}
    for c in data:
        s = data[c].dropna()
        longest[c] = int(s.groupby((s != s.shift()).cumsum()).size().max())
    step = data.diff().abs()
    lines = [
        f"- Hourly readings: {int(count.sum()):,} from {data.shape[1]} cities, {data.index[0]:%d %b %Y %H:%M} to "
        f"{data.index[-1]:%d %b %Y %H:%M} India time ({len(data)} hours).",
        f"- Missing: {100 * data.isna().to_numpy().mean():.1f}% of city-hours. Hours with no city at all: "
        f"{int(data.isna().all(axis=1).sum())}. Fewest readings: {count.idxmin()} ({int(count.min())}).",
        f"- Same value as the hour before: {100 * (step == 0).sum().sum() / step.notna().sum().sum():.1f}% of hours. "
        f"Longest unchanged run: {max(longest.values())} hours ({max(longest, key=longest.get)}).",
        f"- Typical change from one hour to the next: {np.nanmean(step.to_numpy()):.1f} AQI points.",
    ]
    empty = data.notna().sum(axis=1) < data.shape[1] / 2
    for _, block in empty[empty].groupby((~empty).cumsum()[empty]):
        if len(block) >= 3:
            lines.append(f"- Outage (fewer than half the cities stored): {block.index[0]:%d %b %H:%M} to "
                         f"{block.index[-1]:%d %b %H:%M}, {len(block)} hours.")
    days, first = [], []
    for path in Path(folder).glob("daily_*.json"):
        dates = [d["date"] for d in json.loads(path.read_text(encoding="utf-8")).get("history") or []]
        if dates:
            days.append(len(dates))
            first.append(min(dates))
    lines += ["- Times are stored in UTC and read here in India time.",
              "- The API gives at most 12 days of hourly and 30 days of daily readings, so the 15 October stored "
              "snapshot and the feed outage around it are outside this copy and could not be checked."]
    if days:
        lines.append(f"- Daily summaries: {len(days)} cities, {min(days)} to {max(days)} days each, the earliest from {min(first)}.")
    return lines


def main(folder, out):
    data = load(folder)
    split = data.index[-1].floor("D") - pd.Timedelta(days=TEST_DAYS - 1)
    older = data[data.index < split]
    inner = split - pd.Timedelta(days=VALIDATION_DAYS)
    trial = {per_city: score(older, inner, learn(older[older.index < inner], per_city))["d"].mean()
             for per_city in (False, True)}
    per_city = min(trial, key=trial.get)
    errors = score(data, split, learn(older, per_city))
    good, detail = clearly_better(errors)

    overall = errors.groupby("h")[list("abcd")].mean()
    overall.loc["Average"] = overall.mean()
    overall["Test readings"] = [*errors.groupby("h").size(), len(errors)]
    overall.index.name = "Hours ahead"
    city = errors.groupby("city")[list("abcd")].mean()
    city["Test readings"] = errors.groupby("city").size()
    city.index.name = "City"

    text = ["# Results: daily pattern test", "", "## Stored data", "", *data_check(folder, data), "", "## Split", "",
            f"- Learned on readings before {split:%d %b %Y %H:%M}, tested from then on (India time).",
            f"- Pattern type chosen on the last {VALIDATION_DAYS} older days: "
            f"{'one per city' if per_city else 'one for all cities'} "
            f"(average error {trial[per_city]:.1f} against {trial[not per_city]:.1f}).",
            "", "## Average error (MAE, AQI points), all cities", "", markdown(overall.rename(columns=NAMES)), "",
            "At 24 hours, \"stays the same\" and \"same hour yesterday\" are the same rule.",
            "", "## Decision", ""]
    for rival, d in detail.items():
        text.append(f"- Learned pattern against \"{NAMES[rival].lower()}\": error {100 * abs(d['gain']):.1f}% "
                    f"{'lower' if d['gain'] > 0 else 'higher'}, 95% interval of the difference {d['low']:+.2f} to "
                    f"{d['high']:+.2f} points, better in {d['cities_better']} of {d['cities']} cities. "
                    f"Clearly better: {'yes' if d['passed'] else 'no'}.")
    text += ["", "The same test with other numbers of newest days (average error over the five horizons):", ""]
    repeat = {}
    for n in (2, 3, 4, 5, 6, 7):
        start = data.index[-1].floor("D") - pd.Timedelta(days=n - 1)
        again = score(data, start, learn(data[data.index < start], per_city))
        repeat[n] = again.groupby("h")[list("abcd")].mean().mean()
    repeat = pd.DataFrame(repeat).T
    repeat.index.name = "Test days"
    text += [markdown(repeat.rename(columns=NAMES))]
    text += ["", f"**Use the learned pattern: {'yes' if good else 'no'}.**", "", "## Average error by city, all horizons", "",
             markdown(city.rename(columns=NAMES)), ""]
    Path(out).mkdir(parents=True, exist_ok=True)
    Path(out, "RESULTS.md").write_text("\n".join(text), encoding="utf-8", newline="\n")
    print("\n".join(text))


if __name__ == "__main__":
    main(*sys.argv[1:3])
