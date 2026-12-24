import { useState } from "react";
import { aqiCategory } from "../utils/aqiCategory";

export default function EmergencyBanner({ cities, feed = null }) {
  const [open, setOpen] = useState(true);
  // Only a live feed can raise an emergency; stored readings are never presented as current.
  if (!cities || !open || feed?.mode !== "live" || !cities.length) return null;
  const avg = Math.round(cities.reduce((s, c) => s + c.aqi, 0) / cities.length);
  const veryPoor = cities.filter(c => c.aqi > 300).sort((a, b) => b.aqi - a.aqi).map(c => c.name).slice(0, 3);
  if (avg < 200 || veryPoor.length === 0) return null;

  return (
    <div className="emergency-banner">
      <span className="eb-icon">🚨</span>
      <b>AIR QUALITY ALERT</b>
      <span className="eb-cities">· {veryPoor.join(" · ")}: Very Poor or worse · Check your city now</span>
      <button className="eb-close" onClick={() => setOpen(false)}>DISMISS ✕</button>
    </div>
  );
}
