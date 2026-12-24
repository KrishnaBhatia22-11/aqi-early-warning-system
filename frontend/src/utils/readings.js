// Stored hourly readings, shown in India time wherever the visitor is.
import { fetchDbHistory } from "./api";

export const READINGS_NOTE =
  "Real CPCB readings, saved about once an hour. This is not a forecast.";

// Shown at every history chart.
export const METHOD_NOTE =
  "The way city values are calculated changed on 24 December 2026: they are now the average of all valid stations. A jump on that day can come from this change, not from the air.";

const HOUR = 3600 * 1000;

export async function fetchLast24h(city) {
  const data = await fetchDbHistory(city, 1);
  if (data?.status === "error") throw new Error("Stored readings are unavailable right now");
  return (data?.readings ?? [])
    .filter(r => Number.isFinite(r.aqi))
    .map(r => ({ ...r, t: new Date(r.timestamp).getTime() }))
    .filter(r => r.t >= Date.now() - 24 * HOUR);
}

const inIndia = options => t => new Date(t).toLocaleString("en-GB", { timeZone: "Asia/Kolkata", ...options });
export const timeIST = inIndia({ hour: "2-digit", minute: "2-digit" });
export const dayTimeIST = inIndia({ day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });

// Split where readings are missing, so a line is never drawn across a gap.
export function segments(readings) {
  const out = [];
  readings.forEach((r, i) => {
    if (i === 0 || r.t - readings[i - 1].t > 1.75 * HOUR) out.push([]);
    out[out.length - 1].push(r);
  });
  return out;
}
