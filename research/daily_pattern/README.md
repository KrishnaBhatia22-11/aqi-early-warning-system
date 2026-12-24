# Daily pattern test

`evaluate.py` compares four ways of estimating a city's AQI 1, 3, 6, 12 and 24 hours ahead, on the app's own stored
hourly readings. The readings were copied once, slowly, from the public read-only API
(`/api/v1/db/history` and `/api/v1/history/{city}`) and are kept outside git.

    python -m research.daily_pattern.evaluate <folder with the saved JSON files> research/daily_pattern/results

The split is by time: the pattern is learned on the older days and scored on the newest four days. Whether to learn one
pattern per city or one for all cities is chosen on the last two of the older days, never on the test days.

"Clearly better" was fixed in the code before any score was seen. The learned pattern must beat both simple rules by at
least 5% on average, must not be worse at any horizon, and the 95% interval of the difference (resampling cities) must
stay below zero. The result is in [`results/RESULTS.md`](results/RESULTS.md).
