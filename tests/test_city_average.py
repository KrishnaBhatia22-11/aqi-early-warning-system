"""A city's AQI is the plain average of its valid stations; only broken sensors are left out."""

from datetime import datetime

from src.data import cpcb_client as cc


def station(name, pm25, low=None, high=None, city="Jaipur", **gases):
    """Feed records for one station. PM2.5 sets the AQI unless a gas is higher."""
    now = datetime.now(cc.IST).strftime("%d-%m-%Y %H:%M:%S")
    readings = {"PM2.5": (low if low is not None else pm25 - 15, high if high is not None else pm25 + 15, pm25),
                "PM10": (30, 60, 45), "NO2": (10, 30, 20), **gases}
    return [{"city": city, "station": name, "state": "", "last_update": now, "latitude": "26.91", "longitude": "75.79",
             "pollutant_id": p, "min_value": str(lo), "max_value": str(hi), "avg_value": str(avg)}
            for p, (lo, hi, avg) in readings.items()]


def jaipur(*stations):
    return cc.build_city_map([rec for s in stations for rec in s])["Jaipur"]


def test_much_cleaner_stations_are_kept():
    # Far below the others, as in Jaipur on 24 December 2026, but moving during the day: valid.
    values = [300, 280, 262, 254, 151, 137, 100]
    city = jaipur(*(station(f"S{i}", v) for i, v in enumerate(values)))
    assert city["station_count"] == 7
    assert city["aqi"] == round(sum(values) / 7) == 212
    assert city["cleanest_aqi"] == 100
    assert city["excluded_stations"] == []


def test_much_dirtier_station_is_kept():
    city = jaipur(station("A", 100), station("B", 110), station("C", 390))
    assert (city["aqi"], city["station_count"]) == (200, 3)


def test_stuck_sensor_does_not_decide_the_city():
    city = jaipur(station("A", 100), station("B", 120), station("Stuck", 480, low=480, high=480))
    assert (city["aqi"], city["station_count"]) == (110, 2)
    assert "stuck on one value for 24 hours: PM2.5" in city["excluded_stations"][0]["reason"]


def test_only_the_stuck_sensor_is_ignored_if_the_station_has_enough_others():
    city = jaipur(station("A", 100), station("B", 480, low=480, high=480, CO=(20, 40, 30)))
    assert city["station_count"] == 2
    assert city["aqi"] == round((100 + 45) / 2)   # B falls back to its working PM10 sensor


def test_impossible_values_are_ignored():
    for bad in (999, -5, 650):
        city = jaipur(station("A", 100), station("B", 120), station("Broken", bad))
        assert (city["aqi"], city["station_count"]) == (110, 2), bad


def test_low_gas_value_that_rounds_to_one_number_is_not_stuck():
    rec = {"min_value": "5", "max_value": "5"}
    assert not cc._is_stuck("NH3", rec)
    assert cc._is_stuck("PM10", rec)
    assert cc._is_stuck("OZONE", {"min_value": "80", "max_value": "80"})
    assert not cc._is_stuck("PM2.5", {"min_value": "NA", "max_value": "NA"})
