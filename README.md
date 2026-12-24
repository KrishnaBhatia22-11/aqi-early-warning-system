# 🌫️ AQI Early Warning System — India

[![Live Demo](https://img.shields.io/badge/Live-aqi--early--warning--system.vercel.app-orange?style=for-the-badge)](https://aqi-early-warning-system.vercel.app)
[![API](https://img.shields.io/badge/API-Render-46E3B7?style=for-the-badge&logo=render)](https://aqi-api-y2qs.onrender.com/docs)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python)](https://python.org)
[![XGBoost](https://img.shields.io/badge/XGBoost-2020%20test%20R²%3D0.898-FF6600?style=for-the-badge)](https://xgboost.readthedocs.io)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16K%2B%20rows-336791?style=for-the-badge&logo=postgresql)](https://render.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> Real-time AI-powered air quality monitoring, prediction, and early warning for 45 Indian cities.  

---

## 🌐 Live

| Service | URL |
|---|---|
| Web App | https://aqi-early-warning-system.vercel.app |
| API | https://aqi-api-y2qs.onrender.com |
| API Docs (Swagger) | https://aqi-api-y2qs.onrender.com/docs |

---

## Why This Exists

7 of the world's 10 most polluted cities are in India. PM2.5 in Delhi regularly hits 10–20× the WHO safe limit. Yet most Indians have no reliable, free tool to check real-time conditions, understand which pollutant is causing harm, or get advance warnings before bad air days arrive.

This project was built to change that. One student, one laptop, Faridabad.

---

## What Makes This Different

- **Real data only** — live CPCB station readings straight from the government feed (data.gov.in), multi-station averaged, bad sensors filtered
- **NASA satellite** — actual FIRMS VIIRS fire detection for crop burning alerts, not estimates
- **XGBoost + SHAP** — every prediction is explainable, showing exactly which pollutant drives the AQI
- **Real database** — 16,000+ hourly readings collected since May 13, 2026, growing every hour
- **Honest** — cities with no CPCB station coverage are shown as NO_DATA, never faked. Readings older than 48h are dropped rather than shown as current, and CPCB's own rule (3+ pollutants, at least one particulate) is enforced before any AQI is published
- **India CPCB National AQI** — the official Indian scale (Good / Satisfactory / Moderate / Poor / Very Poor / Severe), not the US EPA scale

---

## Features

### Live Monitoring
- 45 Indian cities with real CPCB data from 200+ stations
- Multi-station averaging — up to 15 stations per city (Delhi), weighted by data freshness
- Bad sensor filtering — stations reporting impossible PM values (≥500 µg/m³) automatically excluded
- India map — clickable city dots, color-coded by AQI category (Leaflet.js)
- Threat Matrix — all cities ranked by AQI in real time
- Live ticker — scrolling city AQI feed across the top
- Estimated daily pattern (24h) — the current reading scaled by fixed hourly, weekday and monthly multipliers plus small random noise. Not a machine learning forecast, and its accuracy has not been tested

### AI & ML
- XGBoost prediction — temporal 2020 test R²≈0.90, MAE≈15.8 AQI points (see ML Pipeline), trained on city_day.csv across 26 Indian cities (2015–2020)
- SHAP TreeExplainer — shows which pollutant drives each prediction
- Anomaly detection — Z-score spike flagging with city baseline comparison
- Model benchmarks — XGBoost temporal-test results; LightGBM and Random Forest not re-evaluated
- AI chatbot — GPT-OSS 20B (openai/gpt-oss-20b) via Groq with live city AQI injected as context per query

### Unique Features
- **Crop Burn Detector** — 4-signal system: seasonal calendar + Punjab AQI spike + downwind city pattern + NASA FIRMS VIIRS satellite fire count
- **AQI Time Machine** — 16,000+ real hourly readings from PostgreSQL, Recharts visualization, 1d/3d/7d/12d selector
- **Health Impact Calculator** — cigarette equivalent, WHO limit %, PM2.5 inhaled (mg), life minutes lost per day, across 7 population groups
- **Weather + AQI Correlation** — OpenWeatherMap integration showing how temperature, humidity, wind speed, and rainfall affect pollution
- **City Intelligence Dashboard** — 7-day trend, pollutant breakdown (pie), 30-day AQI calendar heatmap, 24h estimated daily pattern chart
- **City Comparison** — side-by-side AQI, pollutants, population, cigarette equivalent diff
- **Email Alerts** — threshold-based alerts via Resend, 3000/month free tier
- **PWA** — installable on Android/desktop, works offline

### Security
- Rate limiting per IP via slowapi (30 req/min on /cities, 10 req/min on /chat)
- Security headers — XSS protection, clickjacking prevention, Content Security Policy
- CORS locked to production Vercel domain only
- SQL injection prevention on all endpoints
- All secrets in Render environment variables — nothing hardcoded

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
│  AQI readings   │        │  1 national pull    │   │  R²=0.898 (2020) │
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

**45 cities with CPCB station coverage** (verified against the live feed, 2026-09-21):

Delhi · Mumbai · Bengaluru · Chennai · Kolkata · Hyderabad · Ahmedabad · Pune · Jaipur · Lucknow · Kanpur · Patna · Bhopal · Nagpur · Surat · Indore · Visakhapatnam · Chandigarh · Agra · Varanasi · Amritsar · Jodhpur · Udaipur · Mysuru · Pondicherry · Ghaziabad · Noida · Faridabad · Gurugram · Meerut · Moradabad · Ludhiana · Jalandhar · Bhubaneswar · Guwahati · Raipur · Dehradun · Srinagar · Thiruvananthapuram · Vijayawada · Nashik · Aurangabad · Kolhapur · Solapur · Guntur

**8 cities honestly shown as NO_DATA** (no station in the CPCB feed):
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

## API Endpoints (16 total)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/cities` | All 45 covered cities, multi-station averaged AQI |
| GET | `/api/v1/city/{city}` | Single city — all pollutants, all stations |
| POST | `/api/v1/predict` | XGBoost AQI prediction + SHAP values |
| POST | `/api/v1/forecast` | 24h estimated daily pattern, not machine learning (all times in IST) |
| POST | `/api/v1/chat` | GPT-OSS 20B (openai/gpt-oss-20b) via Groq chatbot with live AQI context |
| GET | `/api/v1/cropburn/status` | Crop burning 4-signal detection |
| GET | `/api/v1/weather/{city}` | Weather + AQI correlation data |
| GET | `/api/v1/db/history` | Real hourly AQI from PostgreSQL |
| GET | `/api/v1/db/status` | Database row count |
| GET | `/api/v1/db/audit` | Full data quality audit report |
| POST | `/api/v1/alerts/subscribe` | Email alert subscription |
| POST | `/api/v1/health/impact` | Health impact calculator |
| GET | `/api/v1/compare` | Side-by-side city comparison |
| GET | `/api/v1/anomaly/detect` | Z-score anomaly detection |
| GET | `/api/v1/models/comparison` | ML model benchmark results |
| GET | `/health` | Backend health check |

---

## Pages (15 total)

| Route | Page |
|---|---|
| `/` | Live Map — India map, 45 cities, Threat Matrix |
| `/predict` | AQI Predictor — XGBoost dials + SHAP chart |
| `/health` | Health Impact Calculator |
| `/forecast` | 24h Estimated Daily Pattern |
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

---

## Database

| Item | Detail |
|---|---|
| Engine | PostgreSQL on Render (free tier) |
| Table | `aqi_readings` |
| Rows | 16,122 (as of May 30, 2026) |
| Coverage | May 13, 2026 → present |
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
│       ├── forecast.py         # /forecast (24h estimated daily pattern)
│       ├── chat.py             # /chat (GPT-OSS 20B via Groq)
│       ├── alerts.py           # /alerts/subscribe (Resend)
│       ├── db.py               # /db/history, /db/status, /db/audit
│       ├── cropburn.py         # /cropburn/status (NASA FIRMS)
│       ├── weather.py          # /weather/{city} (OpenWeatherMap)
│       ├── health.py           # /health/impact
│       ├── anomaly.py          # /anomaly/detect
│       └── models_routes.py    # /models/comparison
├── config/
│   └── settings.py             # 53 cities config (45 with CPCB coverage), coordinates, station lists
├── src/data/
│   ├── cpcb_client.py          # National CPCB pull, station grouping, filters, cache
│   └── india_aqi.py            # India CPCB National AQI: breakpoints, sub-indices, categories
├── frontend/                   # React 18 + Vite 5
│   └── src/
│       ├── components/         # Navbar, Map, Charts, Cards, Ticker, etc.
│       ├── pages/              # 14 page components
│       └── utils/api.js        # Centralized API calls
├── models/
│   └── xgb_model.pkl           # Trained XGBoost model (binary)
├── data/raw/
│   └── city_day.csv            # CPCB training data (not used at runtime)
├── requirements.txt
└── README.md
```

---

## Local Setup

### Prerequisites
- Python 3.11+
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

---

## Deployment

| Platform | Purpose |
|---|---|
| Vercel | React + Vite frontend, auto-deploy from GitHub main |
| Render (Web Service) | FastAPI backend + APScheduler hourly cron |
| Render (PostgreSQL) | Live database — 16,000+ hourly readings |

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
