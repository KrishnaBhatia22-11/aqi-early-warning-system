import { useState, useEffect } from "react";
import ReadingsChart from "../components/ReadingsChart";
import { fetchLast24h, dayTimeIST, READINGS_NOTE, METHOD_NOTE } from "../utils/readings";
import { aqiCategory } from "../utils/aqiCategory";

const CITIES = [
  "Delhi", "Mumbai", "Bengaluru", "Chennai", "Kolkata", "Hyderabad",
  "Ahmedabad", "Pune", "Jaipur", "Lucknow", "Kanpur", "Patna",
  "Bhopal", "Nagpur", "Surat", "Indore", "Visakhapatnam", "Chandigarh",
  "Coimbatore", "Kochi", "Agra", "Varanasi", "Amritsar", "Jodhpur",
  "Udaipur", "Mysuru", "Pondicherry", "Ghaziabad", "Noida", "Faridabad",
  "Gurugram", "Meerut", "Moradabad", "Ludhiana", "Jalandhar",
  "Bhubaneswar", "Guwahati", "Ranchi", "Raipur", "Dehradun", "Shimla",
  "Jammu", "Srinagar", "Thiruvananthapuram", "Madurai", "Vijayawada",
  "Nashik", "Aurangabad", "Kolhapur", "Solapur", "Warangal", "Guntur",
  "Tiruchirappalli",
];

export default function Last24hPage({ cities }) {
  const [city, setCity]         = useState("Delhi");
  const [readings, setReadings] = useState(null);
  const [error, setError]       = useState(null);

  useEffect(() => {
    let cancelled = false;
    setReadings(null);
    setError(null);
    fetchLast24h(city)
      .then(r => { if (!cancelled) setReadings(r); })
      .catch(e => { if (!cancelled) setError(e.message); });
    return () => { cancelled = true; };
  }, [city]);

  const has    = readings?.length > 0;
  const latest = has ? readings[readings.length - 1] : null;
  const high   = has ? readings.reduce((a, b) => (b.aqi > a.aqi ? b : a)) : null;
  const low    = has ? readings.reduce((a, b) => (b.aqi < a.aqi ? b : a)) : null;

  const downloadCSV = () => {
    const rows = [
      "Time (IST),AQI,Category,PM2.5 (ug/m3),PM10 (ug/m3)",
      ...readings.map(r => [dayTimeIST(r.t).replace(",", ""), r.aqi, aqiCategory(r.aqi).name, r.pm25 ?? "", r.pm10 ?? ""].join(",")),
    ];
    const url = URL.createObjectURL(new Blob([rows.join("\n")], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `aqi-last-24-hours-${city}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="forecast-page">
      <div className="forecast-hero">
        <div className="mono forecast-eyebrow">STORED CPCB READINGS · INDIA TIME</div>
        <h1 className="display forecast-title">Last 24 Hours</h1>
        <p className="forecast-sub">
          {READINGS_NOTE} CPCB&apos;s AQI is itself built on a 24-hour average, so it moves slowly.
        </p>
      </div>

      <div className="forecast-city-bar glass-strong">
        <span className="mono" style={{ color: "var(--orange)", fontSize: 11, letterSpacing: "0.15em", flexShrink: 0 }}>
          SELECT CITY
        </span>
        <div className="forecast-city-pills">
          {CITIES.map(c => {
            const live = cities?.find(x => x.name === c);
            const cat  = live?.aqi ? aqiCategory(live.aqi) : null;
            return (
              <button
                key={c}
                className={`city-pill ${city === c ? "active" : ""}`}
                style={city === c && cat ? { borderColor: cat.color, color: cat.color } : {}}
                onClick={() => setCity(c)}
              >
                {c}
                {cat && <span className="mono" style={{ marginLeft: 4, color: cat.color, fontSize: 9 }}>{live.aqi}</span>}
              </button>
            );
          })}
        </div>
      </div>

      <div className="forecast-chart-wrap">
        <div className="fc-wrap glass-strong">
          <div className="fc-city-name">{city}</div>
          {error ? <p className="fc-note">{error}. Please try again in a minute.</p>
            : !readings ? <p className="fc-note">Loading readings…</p>
            : !has ? <p className="fc-note">No readings were stored for {city} in the last 24 hours, so there is nothing to show.</p>
            : (
              <>
                <p className="fc-note">{readings.length} readings. Where the line breaks, no reading was stored.</p>
                <ReadingsChart series={[{ name: city, color: "#FF6B00", readings }]} />
                <div className="fc-stats" style={{ marginTop: 20 }}>
                  {[["LATEST", latest], ["HIGHEST", high], ["LOWEST", low]].map(([label, r]) => (
                    <div className="fc-stat" key={label}>
                      <span className="fc-stat-dot" style={{ background: aqiCategory(r.aqi).color }} />
                      <div>
                        <div className="mono fc-stat-label">{label}</div>
                        <div className="fc-stat-val">{r.aqi}</div>
                        <div className="mono fc-stat-sub">{aqiCategory(r.aqi).name.toUpperCase()} · {dayTimeIST(r.t)} IST</div>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
          <p className="fc-note">{METHOD_NOTE}</p>
        </div>
      </div>

      {has && (
        <div className="forecast-table-wrap glass-strong">
          <div className="panel-header" style={{ marginBottom: 16, gap: 12 }}>
            <span className="mono panel-title">READINGS · {city.toUpperCase()}</span>
            <button className="btn-ghost" style={{ fontSize: 10, padding: "5px 12px" }} onClick={downloadCSV}>
              ↓ DOWNLOAD CSV
            </button>
          </div>
          <div className="forecast-table-scroll">
            <table className="forecast-table">
              <thead>
                <tr>{["TIME (IST)", "AQI", "CATEGORY", "PM2.5", "PM10"].map(h => <th className="mono" key={h}>{h}</th>)}</tr>
              </thead>
              <tbody>
                {[...readings].reverse().map((r, i) => {
                  const cat = aqiCategory(r.aqi);
                  return (
                    <tr key={r.t} className={i % 2 === 0 ? "row-even" : ""}>
                      <td className="mono">{dayTimeIST(r.t)}</td>
                      <td className="mono" style={{ fontWeight: 700 }}>{r.aqi}</td>
                      <td><span className={`badge ${cat.klass}`} style={{ fontSize: 10 }}>{cat.name}</span></td>
                      <td className="mono">{r.pm25 ?? "—"}</td>
                      <td className="mono">{r.pm10 ?? "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
