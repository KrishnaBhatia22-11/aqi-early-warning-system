# Results: daily pattern test

## Stored data

- Hourly readings: 8,467 from 46 cities, 12 Dec 2026 15:00 to 24 Dec 2026 14:00 India time (288 hours).
- Missing: 36.1% of city-hours. Hours with no city at all: 48. Fewest readings: Coimbatore (54).
- Same value as the hour before: 29.1% of hours. Longest unchanged run: 22 hours (Thiruvananthapuram).
- Typical change from one hour to the next: 2.4 AQI points.
- Outage (fewer than half the cities stored): 14 Dec 22:00 to 16 Dec 09:00, 36 hours.
- Outage (fewer than half the cities stored): 19 Dec 04:00 to 21 Dec 16:00, 61 hours.
- Times are stored in UTC and read here in India time.
- The API gives at most 12 days of hourly and 30 days of daily readings, so the 15 October stored snapshot and the feed outage around it are outside this copy and could not be checked.
- Daily summaries: 29 cities, 16 to 30 days each, the earliest from 2026-11-24.

## Split

- Learned on readings before 21 Dec 2026 00:00, tested from then on (India time).
- Pattern type chosen on the last 2 older days: one for all cities (average error 6.7 against 7.2).

## Average error (MAE, AQI points), all cities

| Hours ahead | Value stays the same | Same hour yesterday | Fixed multipliers (old) | Learned hourly pattern | Test readings |
| --- | --- | --- | --- | --- | --- |
| 1 | 2.2 | 24.5 | 11.1 | 2.9 | 1955 |
| 3 | 5.5 | 24.5 | 30.2 | 6.4 | 1954 |
| 6 | 9.2 | 24.6 | 39.2 | 9.8 | 1947 |
| 12 | 15.3 | 24.7 | 32.6 | 15.7 | 1937 |
| 24 | 24.6 | 24.6 | 24.6 | 24.6 | 1989 |
| Average | 11.4 | 24.6 | 27.5 | 11.9 | 9782 |

At 24 hours, "stays the same" and "same hour yesterday" are the same rule.

## Decision

- Learned pattern against "value stays the same": error 4.5% higher, 95% interval of the difference +0.39 to +0.67 points, better in 2 of 46 cities. Clearly better: no.
- Learned pattern against "same hour yesterday": error 51.7% lower, 95% interval of the difference -15.66 to -9.96 points, better in 46 of 46 cities. Clearly better: yes.

The same test with other numbers of newest days (average error over the five horizons):

| Test days | Value stays the same | Same hour yesterday | Fixed multipliers (old) | Learned hourly pattern |
| --- | --- | --- | --- | --- |
| 2 | 11.3 | 24.8 | 27.7 | 11.7 |
| 3 | 11.4 | 24.7 | 27.6 | 11.9 |
| 4 | 11.4 | 24.6 | 27.5 | 11.9 |
| 5 | 11.3 | 24.5 | 27.4 | 11.8 |
| 6 | 11.3 | 24.3 | 27.1 | 11.8 |
| 7 | 11.6 | 25.1 | 26.4 | 11.9 |

**Use the learned pattern: no.**

## Average error by city, all horizons

| City | Value stays the same | Same hour yesterday | Fixed multipliers (old) | Learned hourly pattern | Test readings |
| --- | --- | --- | --- | --- | --- |
| Agra | 4.2 | 5.2 | 23.1 | 4.9 | 216 |
| Ahmedabad | 3.8 | 8.3 | 18.8 | 4.5 | 216 |
| Amritsar | 3.3 | 10.0 | 22.1 | 4.5 | 216 |
| Aurangabad | 24.9 | 50.0 | 34.2 | 25.1 | 216 |
| Bengaluru | 5.1 | 10.1 | 18.3 | 5.2 | 216 |
| Bhopal | 2.6 | 5.1 | 17.6 | 3.2 | 216 |
| Bhubaneswar | 10.7 | 19.3 | 24.0 | 10.7 | 216 |
| Chandigarh | 18.1 | 48.6 | 27.6 | 18.4 | 216 |
| Chennai | 6.5 | 13.4 | 20.3 | 6.7 | 216 |
| Coimbatore | 7.6 | 22.7 | 16.0 | 8.3 | 47 |
| Dehradun | 7.4 | 21.6 | 14.2 | 7.7 | 216 |
| Delhi | 14.3 | 37.3 | 54.4 | 16.4 | 216 |
| Faridabad | 17.0 | 31.5 | 43.0 | 18.1 | 216 |
| Ghaziabad | 13.7 | 21.6 | 47.1 | 14.4 | 216 |
| Guntur | 6.9 | 15.1 | 15.8 | 7.1 | 311 |
| Gurugram | 12.3 | 29.1 | 46.0 | 14.0 | 216 |
| Guwahati | 4.8 | 11.0 | 21.6 | 5.5 | 247 |
| Hyderabad | 4.5 | 8.5 | 14.1 | 4.6 | 216 |
| Indore | 5.6 | 6.5 | 15.7 | 5.7 | 216 |
| Jaipur | 23.7 | 50.2 | 35.1 | 24.6 | 216 |
| Jalandhar | 7.6 | 12.1 | 21.1 | 7.8 | 216 |
| Jodhpur | 26.2 | 60.3 | 36.3 | 26.7 | 216 |
| Kanpur | 19.7 | 51.1 | 35.6 | 20.3 | 216 |
| Kolhapur | 9.3 | 12.1 | 16.4 | 9.5 | 116 |
| Kolkata | 17.0 | 34.4 | 33.6 | 17.2 | 216 |
| Lucknow | 26.5 | 55.9 | 49.2 | 26.8 | 216 |
| Ludhiana | 20.7 | 47.9 | 33.6 | 20.6 | 216 |
| Meerut | 17.6 | 24.9 | 43.2 | 17.7 | 216 |
| Moradabad | 11.1 | 22.7 | 27.4 | 10.7 | 216 |
| Mumbai | 7.5 | 18.3 | 25.1 | 7.7 | 216 |
| Mysuru | 11.2 | 21.5 | 25.4 | 11.4 | 169 |
| Nagpur | 13.9 | 35.9 | 36.6 | 14.9 | 216 |
| Nashik | 16.2 | 33.6 | 26.2 | 16.7 | 216 |
| Noida | 8.1 | 17.4 | 39.5 | 9.8 | 216 |
| Patna | 5.7 | 14.7 | 32.5 | 6.9 | 221 |
| Pondicherry | 7.9 | 17.2 | 18.9 | 8.1 | 216 |
| Pune | 10.5 | 21.9 | 32.1 | 11.1 | 216 |
| Raipur | 6.6 | 15.9 | 18.1 | 6.9 | 216 |
| Solapur | 4.9 | 8.4 | 16.7 | 5.2 | 216 |
| Srinagar | 5.1 | 14.7 | 6.8 | 5.2 | 216 |
| Surat | 34.1 | 79.7 | 42.8 | 34.7 | 216 |
| Thiruvananthapuram | 4.3 | 6.8 | 11.5 | 4.9 | 216 |
| Udaipur | 13.6 | 27.1 | 30.5 | 14.1 | 179 |
| Varanasi | 12.1 | 25.1 | 34.0 | 12.7 | 216 |
| Vijayawada | 3.5 | 7.0 | 12.0 | 3.7 | 250 |
| Visakhapatnam | 8.0 | 20.5 | 25.1 | 8.5 | 250 |
