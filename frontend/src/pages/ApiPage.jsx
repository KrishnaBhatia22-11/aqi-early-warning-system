import { useState } from "react";
import { predictAQI, fetchCities, fetchHealth, fetchForecast } from "../utils/api";

const ENDPOINTS = [
  {
    method: "GET",
    path: "/health",
    desc: "Check if the API is online.",
    response: `{ "status": "ok", "timestamp": "2026-01-01T00:00:00+00:00" }`,
  },
  {
    method: "GET",
    path: "/api/v1/cities",
    desc: "Fetch AQI readings for the 45 Indian cities with CPCB station coverage. Other listed cities have a null AQI. If the live feed is down, the latest stored readings are returned, and data_mode says so.",
    response: `{
  "success": true,
  "data_mode": "live",
  "cities": [{ "city": "Delhi", "aqi": 287, "category": "Poor", "dominant_pollutant": "PM2.5", ... }, ...],
  ...
}`,
  },
  {
    method: "POST",
    path: "/api/v1/predict",
    desc: "Predict AQI given 9 pollutant readings, month, year and season (0 winter, 1 spring, 2 summer, 3 autumn). Returns AQI, category, and the top SHAP factors.",
    body: `{
  "PM2.5": 60.0,
  "PM10":  90.0,
  "NO":    12.0,
  "NO2":   40.0,
  "NOx":   52.0,
  "NH3":   18.0,
  "CO":    1.2,
  "SO2":   20.0,
  "O3":    45.0,
  "Month": 12,
  "Year":  2026,
  "Season_Code": 0
}`,
    response: `{
  "success": true,
  "predicted_aqi": 111.6,
  "aqi_category": "Moderate",
  "top_factors": [{ "feature": "PM2.5", "value": 60.0, "impact": -24.42, "direction": "decreases AQI" }, ...],
  ...
}`,
  },
  {
    method: "POST",
    path: "/api/v1/forecast",
    desc: "Estimated daily pattern for the next 24 hours: the current reading scaled by fixed hourly, weekday and monthly multipliers, plus small random noise. Not a machine learning forecast, and its accuracy has not been tested. \"upper\" and \"lower\" are an illustrative range. \"confidence\" is not measured: it is a fixed number that falls from 92 to 72 over the 24 hours, kept only so existing clients keep working. Times are in IST.",
    body: `{ "city": "Delhi" }`,
    response: `{
  "city": "Delhi",
  "generated_at": "2026-01-01T13:30:00+05:30",
  "forecast": [{ "hour": "13:00", "date_label": "01 Jan", "aqi": 187, "upper": 202, "lower": 172, "category": "Moderate", "confidence": 92 }, ...],
  ...
}`,
  },
];

const CODE_EXAMPLES = {
  python: `import requests

BASE = "https://aqi-api-y2qs.onrender.com"

# Predict AQI
response = requests.post(f"{BASE}/api/v1/predict", json={
    "PM2.5": 60.0, "PM10": 90.0, "NO": 12.0,
    "NO2": 40.0, "NOx": 52.0, "NH3": 18.0,
    "CO": 1.2, "SO2": 20.0, "O3": 45.0,
    "Month": 12, "Year": 2026, "Season_Code": 0
})
print(response.json())
# → { "success": true, "predicted_aqi": 111.6, "aqi_category": "Moderate", ... }`,

  javascript: `const BASE = "https://aqi-api-y2qs.onrender.com";

const res = await fetch(\`\${BASE}/api/v1/predict\`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "PM2.5": 60, "PM10": 90, "NO": 12,
    "NO2": 40, "NOx": 52, "NH3": 18,
    "CO": 1.2, "SO2": 20, "O3": 45,
    "Month": 12, "Year": 2026, "Season_Code": 0
  })
});
const data = await res.json();
console.log(data.predicted_aqi); // 111.6`,

  curl: `curl -X POST https://aqi-api-y2qs.onrender.com/api/v1/predict \\
  -H "Content-Type: application/json" \\
  -d '{
    "PM2.5": 60, "PM10": 90, "NO": 12,
    "NO2": 40, "NOx": 52, "NH3": 18,
    "CO": 1.2, "SO2": 20, "O3": 45,
    "Month": 12, "Year": 2026, "Season_Code": 0
  }'`,
};

export default function ApiPage() {
  const [lang, setLang] = useState("python");
  const [testResult, setTestResult] = useState(null);
  const [testLoading, setTestLoading] = useState(false);
  const [activeEndpoint, setActiveEndpoint] = useState(null);

  const runTest = async (ep) => {
    setTestLoading(true);
    setActiveEndpoint(ep.path);
    setTestResult(null);
    try {
      let result;
      if (ep.path === "/health") result = await fetchHealth();
      else if (ep.path === "/api/v1/cities") result = await fetchCities();
      else if (ep.path === "/api/v1/forecast") result = await fetchForecast("Delhi");
      else result = await predictAQI({ "PM2.5": 60, PM10: 90, NO: 12, NO2: 40, NOx: 52, NH3: 18, CO: 1.2, SO2: 20, O3: 45 });
      setTestResult({ ok: true, data: result });
    } catch (e) {
      setTestResult({ ok: false, error: e.message });
    } finally {
      setTestLoading(false);
    }
  };

  return (
    <div className="api-page">
      <div className="api-hero">
        <div className="mono api-eyebrow">PUBLIC REST API · OPEN ACCESS · NO KEY REQUIRED</div>
        <h1 className="display api-title">Developer API</h1>
        <p className="api-sub">
          Base URL: <code className="mono" style={{ color: "#FF6B00" }}>https://aqi-api-y2qs.onrender.com</code>
        </p>
        <div style={{ display: "flex", gap: 12, marginTop: 16 }}>
          <a href="https://aqi-api-y2qs.onrender.com/docs" target="_blank" rel="noreferrer" className="btn-primary">
            SWAGGER DOCS →
          </a>
          <a href="https://github.com/KrishnaBhatia22-11/aqi-early-warning-system" target="_blank" rel="noreferrer" className="btn-ghost">
            GITHUB REPO
          </a>
        </div>
      </div>

      <section className="api-endpoints">
        <div className="panel-header" style={{ marginBottom: 24 }}>
          <span className="mono panel-title">ENDPOINTS</span>
        </div>
        <div className="endpoint-list">
          {ENDPOINTS.map(ep => (
            <div key={ep.path} className="glass-strong endpoint-card">
              <div className="endpoint-header">
                <span className={`ep-method mono ep-${ep.method.toLowerCase()}`}>{ep.method}</span>
                <span className="mono ep-path">{ep.path}</span>
                <button
                  className="btn-ghost ep-try"
                  onClick={() => runTest(ep)}
                  disabled={testLoading && activeEndpoint === ep.path}
                >
                  {testLoading && activeEndpoint === ep.path ? "RUNNING…" : "TRY IT →"}
                </button>
              </div>
              <p className="ep-desc">{ep.desc}</p>
              {ep.body && (
                <div className="ep-code-block">
                  <div className="mono ep-code-label">REQUEST BODY</div>
                  <pre className="mono ep-code">{ep.body}</pre>
                </div>
              )}
              <div className="ep-code-block">
                <div className="mono ep-code-label">RESPONSE</div>
                <pre className="mono ep-code">{ep.response}</pre>
              </div>
              {activeEndpoint === ep.path && testResult && (
                <div className={`ep-result ${testResult.ok ? "ok" : "err"}`}>
                  <div className="mono ep-result-label">{testResult.ok ? "✓ LIVE RESPONSE" : "✗ ERROR"}</div>
                  <pre className="mono ep-code">
                    {testResult.ok
                      ? JSON.stringify(Array.isArray(testResult.data) ? testResult.data.slice(0, 3) : testResult.data, null, 2)
                      : testResult.error}
                  </pre>
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="api-code">
        <div className="panel-header" style={{ marginBottom: 24 }}>
          <span className="mono panel-title">CODE EXAMPLES</span>
        </div>
        <div className="glass-strong code-block-wrap">
          <div className="code-tabs">
            {Object.keys(CODE_EXAMPLES).map(l => (
              <button
                key={l}
                className={`code-tab mono ${lang === l ? "active" : ""}`}
                onClick={() => setLang(l)}
              >
                {l.toUpperCase()}
              </button>
            ))}
          </div>
          <pre className="mono code-example">{CODE_EXAMPLES[lang]}</pre>
        </div>
      </section>

      <section className="api-limits glass-strong">
        <div className="mono panel-title" style={{ marginBottom: 16 }}>RATE LIMITS & TERMS</div>
        <div className="api-limits-grid mono">
          <div className="limit-item"><span className="limit-key">RATE LIMIT</span><span className="limit-val">100 req/min (free)</span></div>
          <div className="limit-item"><span className="limit-key">AUTH</span><span className="limit-val">None required</span></div>
          <div className="limit-item"><span className="limit-key">CORS</span><span className="limit-val">Open (*)</span></div>
          <div className="limit-item"><span className="limit-key">FORMAT</span><span className="limit-val">JSON only</span></div>
          <div className="limit-item"><span className="limit-key">LICENSE</span><span className="limit-val">MIT</span></div>
          <div className="limit-item"><span className="limit-key">SLA</span><span className="limit-val">Best-effort (Render free tier)</span></div>
        </div>
      </section>
    </div>
  );
}
