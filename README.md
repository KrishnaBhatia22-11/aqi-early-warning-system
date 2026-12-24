# 🌫️ AQI Early Warning System — India

[![Live Demo](https://img.shields.io/badge/Live-aqi--early--warning--system.vercel.app-orange?style=for-the-badge)](https://aqi-early-warning-system.vercel.app)
[![API](https://img.shields.io/badge/API-Render-46E3B7?style=for-the-badge&logo=render)](https://aqi-api-y2qs.onrender.com/docs)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python)](https://python.org)
[![XGBoost](https://img.shields.io/badge/XGBoost-2020%20test%20R²%3D0.898-FF6600?style=for-the-badge)](https://xgboost.readthedocs.io)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-hourly%20readings-336791?style=for-the-badge&logo=postgresql)](https://www.postgresql.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)

> Live air quality, health information and email alerts for 45 Indian cities, from official CPCB readings.  

---

## 🌐 Live

| Service | URL |
|---|---|
| Web App | https://aqi-early-warning-system.vercel.app |
| API | https://aqi-api-y2qs.onrender.com |
| API Docs (Swagger) | https://aqi-api-y2qs.onrender.com/docs |

---

## Why This Exists

Air pollution in Indian cities is often far above the World Health Organization's guideline. Yet many people lack a simple, free tool to check conditions, understand which pollutant is causing harm, or get an alert when the air turns bad.

This project was built to change that. One student, one laptop, Faridabad.

---

## What Makes This Different

- **Real data only** — live CPCB station readings straight from the government feed (data.gov.in), averaged over all valid stations of a city
- **NASA satellite** — FIRMS VIIRS fire detections are one of the four signals of the crop burning page
- **XGBoost + SHAP** — every prediction is explainable, showing exactly which pollutant drives the AQI
- **Real database** — hourly readings stored since May 13, 2026, with some gaps (see Known limits)
- **Honest** — cities with no CPCB station coverage are shown as NO_DATA, never faked. Readings older than 48h are dropped rather than shown as current, and CPCB's own rule (3+ pollutants, at least one particulate) is enforced before any AQI is published
- **India CPCB National AQI** — the official Indian scale (Good / Satisfactory / Moderate / Poor / Very Poor / Severe), not the US EPA scale

---

## Features

### Live Monitoring
- 45 Indian cities with real CPCB data (255 valid stations on 24 December 2026)
- City AQI — the plain average of all valid stations of the city, as CPCB does (see City AQI)
- Broken sensors ignored — impossible values, or one value for 24 hours
- India map — clickable city dots, color-coded by AQI category (Leaflet.js)
- Threat Matrix — all cities ranked by AQI in real time
- Live ticker — scrolling city AQI feed across the top
- Last 24 hours — the real stored readings, hour by hour, with a CSV download. This is not a forecast (see Why There Is No Forecast)

### AI & ML
- XGBoost prediction — temporal 2020 test R²≈0.90, MAE≈15.8 AQI points (see ML Pipeline), trained on city_day.csv across 26 Indian cities (2015–2020)
- SHAP TreeExplainer — shows which pollutant drives each prediction
- Anomaly detection — Z-score spike flagging against the readings sent with the request
- Model benchmarks — XGBoost temporal-test results; LightGBM and Random Forest not re-evaluated
- AI chatbot — GPT-OSS 20B (openai/gpt-oss-20b) via Groq with live city AQI injected as context per query

### Unique Features
- **Crop Burn Detector** — 4-signal system: seasonal calendar + Punjab AQI spike + downwind city pattern + NASA FIRMS VIIRS satellite fire count
- **AQI Time Machine** — real hourly readings from PostgreSQL, Recharts visualization, 1d/3d/7d/12d selector
- **Health Impact Calculator** — cigarette equivalent, WHO limit %, PM2.5 inhaled (µg) and life minutes lost, for children, adults, elderly people and athletes. These are rough estimates from simple formulas
- **Weather + AQI Correlation** — OpenWeatherMap integration showing how temperature, humidity, wind speed, and rainfall affect pollution
- **City Intelligence Dashboard** — 7-day trend, pollutant breakdown (pie), 30-day AQI calendar heatmap, readings of the last 24 hours
- **City Comparison** — side-by-side AQI, pollutants, population, cigarette equivalent diff
- **Email Alerts** — threshold-based alerts via Resend, at most one every 4 hours per alert
- **PWA** — installable on Android/desktop. Pages already opened can load offline, but readings need a connection

### Security
- Rate limiting per IP via slowapi on the main endpoints (for example 30 req/min on /cities, 10 req/min on /chat)
- Security headers — XSS protection, clickjacking prevention, Content Security Policy
- CORS allows only the production site and localhost for development
- Database queries go through SQLAlchemy with bound parameters
- Secrets are kept in environment variables, not in the code

---

## Architecture

```
┌─────────────────────┐       ┌─────────────────────┐
│   React 18 + Vite   │──────▶│   FastAPI Backend   │
│   Vercel            │◀──────│   Render.com        │
└─────────────────────┘       └──────────┬──────────┘
                                          │
         ┌────────────────────────────────┼──────────────────────┐
         ▼                                ▼                      ▼
┌─────────────────┐        ┌─────────────────────┐   ┌──────────────────┐
│  PostgreSQL DB  │        │  CPCB / data.gov.in │   │  XGBoost Model   │
│  AQI readings   │        │  via India relay    │   │  R²=0.898 (2020) │
│  Hourly cron    │        │  15-min cache       │   │  SHAP explainer  │
└─────────────────┘        └─────────────────────┘   └──────────────────┘
         │
┌─────────────────┐        ┌─────────────────────┐
│  NASA FIRMS     │        │  GPT-OSS 20B (Groq) │
│  VIIRS Satellite│        │  Live AQI context   │
│  Fire detection │        │  injected per query │
└─────────────────┘        └─────────────────────┘
```

---

## City Coverage

**45 cities with CPCB station coverage** (verified against the live feed, 2026-12-24):

Delhi · Mumbai · Bengaluru · Chennai · Kolkata · Hyderabad · Ahmedabad · Pune · Jaipur · Lucknow · Kanpur · Patna · Bhopal · Nagpur · Surat · Indore · Visakhapatnam · Chandigarh · Agra · Varanasi · Amritsar · Jodhpur · Udaipur · Mysuru · Pondicherry · Ghaziabad · Noida · Faridabad · Gurugram · Meerut · Moradabad · Ludhiana · Jalandhar · Bhubaneswar · Guwahati · Raipur · Dehradun · Srinagar · Thiruvananthapuram · Vijayawada · Nashik · Aurangabad · Kolhapur · Solapur · Guntur

**8 cities shown as NO_DATA** (no valid station in the CPCB feed on that day; Coimbatore had one on some earlier days):
Coimbatore · Kochi · Ranchi · Shimla · Jammu · Madurai · Warangal · Tiruchirappalli

Coverage went up with the move to the official feed — Pune, Surat, Raipur,
Nashik, Aurangabad, Kolhapur, Solapur, Guntur, Vijayawada and Bhubaneswar all
have live stations now that WAQI never surfaced.

The number actually showing a reading at any given hour is a little lower than
45, and that is deliberate: CPCB will not publish an AQI for a station
reporting fewer than three pollutants, or none of PM2.5/PM10, and this app
enforces the same rule rather than computing a flattering number from whatever
happens to be reporting. A station whose last reading is over 48h old is
dropped outright. /api/v1/cpcb/status shows the live count right now.

---

## City AQI: How Stations Are Combined

CPCB's daily AQI Bulletin says: "In case of a city with multiple monitoring locations, average value is used to indicate air quality. Air quality may show variations across locations, and averaging is not a scientifically sound approach. However, for the sake of simplicity this method is being followed."

This app does the same: a city's AQI is the plain average of the AQI of all its valid stations. A station is left out only when:

- it has no reading from the last 48 hours, or fewer than 3 pollutants, or neither PM2.5 nor PM10 (CPCB's own rule)
- its value is impossible (below 0, above 500, or the error code 999)
- its sensor is stuck: the lowest and highest value of 24 hours are equal. Only that pollutant is ignored. A gas that stays flat at a low value (below 20) is kept, because clean air can do that
- the feed places it more than 200 km from the city (another place with the same name)

Until 24 December 2026 the app also dropped every station more than 100 AQI from the city median. That was wrong: a station is not broken because its air is cleaner. On 24 December 2026 (readings of 14:00 India time) the old rule dropped 13 stations in 5 cities, all of them cleaner ones:

| City | Old rule | Average of all valid stations (used now) | Median, for comparison | Stations, old → now |
|---|---|---|---|---|
| Delhi | 392 | **376** | 390 | 53 → 59 |
| Kolkata | 207 | **193** | 213 | 6 → 7 |
| Jaipur | 274 | **212** | 266 | 4 → 7 |
| Lucknow | 225 | **204** | 216 | 5 → 6 |
| Ghaziabad | 279 | **240** | 268.5 | 6 → 8 |

The other 40 cities did not change. Stored readings were not changed, so history charts mix both methods and say so.

Sources: CPCB AQI Bulletin of [14 November 2024](https://cpcb.nic.in//upload/Downloads/AQI_Bulletin_20241114.pdf) ([archived copy](https://web.archive.org/web/20241116074819/https://cpcb.nic.in//upload/Downloads/AQI_Bulletin_20241114.pdf)) and [9 November 2020](https://cpcb.nic.in/upload/Downloads/AQI_Bulletin_20201109.pdf) ([archived copy](https://web.archive.org/web/20220120023310/https://cpcb.nic.in/upload/Downloads/AQI_Bulletin_20201109.pdf)); [How AQI is calculated](https://airquality.cpcb.gov.in/ccr_docs/How_AQI_Calculated.pdf). CPCB's own bulletin links do not always open, so use the archived copies. We could not open a bulletin from 2026.

---

## Why There Is No Forecast

The app used to show a "next 24 hours" estimate made from fixed, guessed multipliers and random noise. It was tested in December 2026 on the app's own stored readings, together with a pattern learned from the data. The learning used readings from 12 to 20 December, and the test used the newer readings from 21 to 24 December (46 cities).

Average error (MAE) in AQI points, lower is better:

| Hours ahead | (a) Value stays the same | (b) Same hour yesterday | (c) Fixed multipliers (old) | (d) Pattern learned from data |
|---|---|---|---|---|
| 1 | **2.2** | 24.5 | 11.1 | 2.9 |
| 3 | **5.5** | 24.5 | 30.2 | 6.4 |
| 6 | **9.2** | 24.6 | 39.2 | 9.8 |
| 12 | **15.3** | 24.7 | 32.6 | 15.7 |
| 24 | 24.6 | 24.6 | 24.6 | 24.6 |
| Average | **11.4** | 24.6 | 27.5 | 11.9 |

The learned pattern was not better than assuming the value stays the same, so it is not used. The old multipliers were much worse, so they were removed, and the page now shows the real readings of the last 24 hours.

A likely reason: CPCB's AQI is a running 24-hour average, so it moves slowly and has little daily rhythm.

The test is small: about 12 days in one winter, with two outages (36 and 61 hours). Code, rule and full results: [`research/daily_pattern/`](research/daily_pattern/results/RESULTS.md).

---

## ML Pipeline

| Item | Detail |
|---|---|
| Dataset | CPCB India city_day.csv — 29,531 raw rows; 24,850 with a recorded AQI, 26 cities, 2015–2020 |
| Features (deployed model) | PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3, Month, Year, Season_Code |
| Model | XGBoost Regressor (depth 8, 200 trees, lr 0.1, subsample 0.8) |
| Temporal 2020 test (train 2015–2018, tune 2019, test Jan–Jul 2020; pollutant-only features) | XGBoost tuned on 2019: R² **0.898**, MAE **15.8**; deployed hyperparameters: R² 0.870, MAE 17.9; CPCB formula on daily means: R² 0.842, MAE 18.1; linear: R² 0.834, MAE 21.1 |
| Earlier R²=0.932 | Random 80/20 row split (MAE 17.9); overstates real-world accuracy — not a forecast/estimation guarantee |
| Cross-validation | None reported |
| Explainability | SHAP TreeExplainer |
| Tracking | MLflow |
| Benchmarked | XGBoost re-evaluated; LightGBM and Random Forest not re-evaluated |

Source: `research/aqi_estimation/results/20261012T135944Z-6e220f0c/RESULTS_SUMMARY.md`.

---

## API Endpoints (24 total)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/cities` | All 53 configured cities; 45 have readings |
| GET | `/api/v1/cities/list` | City names |
| GET | `/api/v1/city/{city_name}` | Single city — pollutants and stations |
| POST | `/api/v1/predict` | XGBoost AQI estimate from pollutant values + SHAP values |
| POST | `/api/v1/chat` | GPT-OSS 20B (openai/gpt-oss-20b) via Groq, with live AQI context |
| POST | `/api/v1/anomaly/detect` | Z-score anomaly detection on the readings you send |
| POST | `/api/v1/health/impact` | Health impact calculator |
| GET | `/api/v1/compare` | Side-by-side city comparison |
| GET | `/api/v1/history/{city}` | Daily averages of stored readings |
| GET | `/api/v1/db/history` | Stored hourly readings, up to 12 days (times in UTC) |
| GET | `/api/v1/db/latest` | Newest stored readings |
| GET | `/api/v1/db/all` | Stored readings |
| GET | `/api/v1/db/status` | Database row count |
| GET | `/api/v1/db/audit` | Data quality audit report |
| GET | `/api/v1/cpcb/status` | State of the CPCB feed |
| GET | `/api/v1/cpcb/city/{city_name}` | CPCB feed details for one city |
| GET | `/api/v1/cropburn/status` | Crop burning 4-signal detection |
| GET | `/api/v1/weather/{city}` | Weather and AQI |
| GET | `/api/v1/models/comparison` | ML model test results |
| POST | `/api/v1/alerts/subscribe` | Email alert subscription |
| GET | `/api/v1/alerts/unsubscribe/{token}` | Stop an email alert |
| GET | `/api/v1/og/{slug}.png` | Share card image |
| GET | `/api/v1/share/{slug}` | Share page |
| GET | `/health` | Backend health check |

---

## Pages (16 total)

| Route | Page |
|---|---|
| `/` | Live Map — India map, 45 cities, Threat Matrix |
| `/predict` | AQI Predictor — XGBoost dials + SHAP chart |
| `/health` | Health Impact Calculator |
| `/last-24-hours` | Real readings of the last 24 hours (the old `/forecast` address opens it too) |
| `/cities` | City Intelligence Dashboard |
| `/compare` | Side-by-side City Comparison |
| `/history` | AQI Time Machine — real DB data |
| `/weather` | Weather + AQI Correlation |
| `/cropburn` | Crop Burning Early Warning |
| `/chatbot` | GPT-OSS 20B Chatbot |
| `/alerts` | Email Threshold Alerts |
| `/models` | ML Model Benchmarks |
| `/about` | About + Mission |
| `/api` | Public API Documentation |
| `/login` | Log in |
| `/register` | Create an account |

---

## Database

| Item | Detail |
|---|---|
| Engine | PostgreSQL (address in `DATABASE_URL`) |
| Table | `aqi_readings` |
| Rows | 16,122 on May 30, 2026; `/api/v1/db/status` shows the current number |
| Coverage | May 13, 2026 → present, with gaps |
| Frequency | Every 60 minutes via APScheduler |
| Columns | city, aqi, pm25, pm10, no2, co, so2, o3, station_name, timestamp |
| Validation | Readings with a missing or out-of-range AQI are not stored; `/db/audit` counts suspicious rows |

---

## Project Structure

```
aqi-early-warning-system/
├── api/                        # FastAPI backend
│   ├── main.py                 # App entry, CORS, rate limiting, security headers
│   ├── models.py               # SQLAlchemy ORM models
│   ├── database.py             # Async PostgreSQL connection pool
│   ├── scheduler.py            # APScheduler — hourly city snapshots
│   └── routes/
│       ├── city.py             # /cities, /city/{name}
│       ├── predict.py          # /predict (XGBoost + SHAP)
│       ├── chat.py             # /chat (GPT-OSS 20B via Groq)
│       ├── alerts.py           # /alerts/subscribe (Resend)
│       ├── db.py               # /db/history, /db/latest, /db/all, /db/status, /db/audit
│       ├── cropburn.py         # /cropburn/status (NASA FIRMS)
│       ├── weather.py          # /weather/{city} (OpenWeatherMap)
│       ├── health.py           # /health/impact
│       ├── anomaly.py          # /anomaly/detect
│       ├── compare.py          # /compare
│       ├── history.py          # /history/{city}
│       ├── cpcb.py             # /cpcb/status, /cpcb/city/{name}
│       ├── share.py            # share cards and pages
│       └── models.py           # /models/comparison
├── config/
│   └── settings.py             # 53 cities config (45 with CPCB coverage), coordinates, station lists
├── src/data/
│   ├── cpcb_client.py          # National CPCB pull, station grouping, filters, cache
│   └── india_aqi.py            # India CPCB National AQI: breakpoints, sub-indices, categories
├── frontend/                   # React 18 + Vite 5
│   ├── api/cpcb.js             # India relay for the CPCB feed (Vercel function)
│   └── src/
│       ├── components/         # Navbar, Map, Charts, Cards, Ticker, etc.
│       ├── pages/              # 16 page components
│       └── utils/api.js        # Centralized API calls
├── models/
│   ├── best_model.pkl          # Trained XGBoost model
│   ├── feature_cols.pkl        # Its input columns
│   └── shap_explainer.pkl      # SHAP explainer
├── data/raw/
│   └── city_day.csv            # CPCB training data (not used at runtime)
├── research/                   # Studies, with their own tests and results
├── tests/                      # Tests of the app
├── .github/workflows/ci.yml    # Tests and frontend build on every push
├── requirements.txt
└── README.md
```

---

## Local Setup

### Prerequisites
- Python 3.11 (used on Render and in CI)
- Node.js 18+
- PostgreSQL database
- API keys: data.gov.in · Groq · NASA FIRMS · Resend · OpenWeatherMap

### Backend

```bash
git clone https://github.com/KrishnaBhatia22-11/aqi-early-warning-system.git
cd aqi-early-warning-system

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

Create `.env` in root:
```
DATABASE_URL=your_postgresql_url
DATA_GOV_API_KEY=your_key      # register free at https://data.gov.in
GROQ_API_KEY=your_key
NASA_FIRMS_API_KEY=your_key
RESEND_API_KEY=your_key
OPENWEATHER_API_KEY=your_key
# Only if the server is outside India (see frontend/api/cpcb.js):
CPCB_RELAY_URL=
CPCB_RELAY_TOKEN=
```

```bash
uvicorn api.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`

### Tests

```bash
pip install pytest
python -m pytest tests research/aqi_forecasting/tests research/aqi_estimation/tests research/assistant_eval/tests
cd frontend && npm run build
```

The tests need `DATABASE_URL` to be set to any PostgreSQL-style address, but never connect to it. GitHub Actions runs the tests and the build on every push, without any secret.

---

## Deployment

| Platform | Purpose |
|---|---|
| Vercel | React + Vite frontend, auto-deploy from GitHub main |
| Render (Web Service) | FastAPI backend + APScheduler hourly cron |
| PostgreSQL | Stored hourly readings |

---

## AQI Scale (India CPCB)

| AQI | Category |
|---|---|
| 0–50 | Good 🟢 |
| 51–100 | Satisfactory 🟡 |
| 101–200 | Moderate 🟠 |
| 201–300 | Poor 🔴 |
| 301–400 | Very Poor 🟣 |
| 401–500 | Severe ⚫ |

---

## Tech Stack

**ML** — XGBoost · Scikit-learn · SHAP · MLflow · Pandas · NumPy

**Backend** — FastAPI · SQLAlchemy · PostgreSQL · APScheduler · Slowapi · Pydantic · Uvicorn

**Frontend** — React 18 · Vite 5 · Tailwind CSS · Recharts · Leaflet.js

**AI** — GPT-OSS 20B (openai/gpt-oss-20b) via Groq

**Data Sources** — CPCB India via data.gov.in · NASA FIRMS VIIRS · OpenWeatherMap · Resend

**Infra** — Vercel · Render · GitHub

---

## Known Limits

- **No forecast.** The app shows what was measured. It does not say what the air will be later.
- **Mixed history.** City values before 24 December 2026 were calculated without the stations far from the median. They were not recalculated, so a jump on that day can come from the method.
- **A city average hides differences.** CPCB itself says averaging is not a scientifically sound approach. In Jaipur and Delhi, stations on the same day differed by more than 100 AQI.
- **Gaps.** The CPCB feed or the server is sometimes down and nothing is stored: in December 2026 for 36 and 61 hours in a row. The feed also refused servers outside India from mid-October 2026 until a relay was added on 16 November. The History page draws a line across such gaps; the 24-hour charts do not.
- **Broken sensors.** Only impossible and completely stuck values can be recognised. A sensor that is simply wrong is still counted.
- **Concentrations are converted.** The feed gives sub-indices, and the app converts them back to approximate concentrations.
- **The XGBoost model is not a forecast.** It estimates the AQI from pollutant values, and it was trained on data from 2015–2020.
- **Email alerts.** They are sent from Resend's shared test address, which normally delivers only to the owner of the Resend account. Other people need a verified sender domain first. The address is not confirmed before alerts start, so someone could enter another person's address. Every email has an unsubscribe link.
- **Login is a demo.** Accounts exist only in your own browser, and the password is saved there unencrypted, so do not use a real password. No page needs a login.
- **Free hosting.** The first request can be slow when the server has just restarted.

---

## Built By

**Krishna Bhatia**  
B.Tech CSE, 6th Semester  
Manav Rachna International Institute of Research and Studies, Faridabad, India

[LinkedIn](https://linkedin.com/in/krishna-bhatia09/) · [GitHub](https://github.com/KrishnaBhatia22-11) · krishnabhatia09@gmail.com

> Every line of code — the XGBoost ML model, FastAPI backend, React frontend,  
> PostgreSQL database, NASA FIRMS satellite integration, SHAP explainability,  
> and email alert system — was built and deployed solo.  
> Built in Faridabad. Free forever. No ads. No paywall. Ever.

---

## License

MIT — free to use, modify, and distribute with attribution.
