import { useEffect, useRef, useState } from "react";
import { aqiCategory } from "../utils/aqiCategory";
import { segments, timeIST, dayTimeIST } from "../utils/readings";

const HOUR = 3600 * 1000;
const M = { t: 14, r: 14, b: 28, l: 40 };
const INK = "rgba(255,255,255,0.6)";

// Real readings of the last 24 hours. series: [{ name, color, readings: [{ t, aqi }] }]
export default function ReadingsChart({ series, height = 260 }) {
  const wrapRef = useRef(null);
  const [width, setWidth] = useState(600);
  const [hoverT, setHoverT] = useState(null);

  useEffect(() => {
    const measure = () => { if (wrapRef.current) setWidth(Math.max(240, wrapRef.current.clientWidth)); };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(wrapRef.current);
    return () => observer.disconnect();
  }, []);

  const all = series.flatMap(s => s.readings);
  if (!all.length) return <div ref={wrapRef} />;

  const end = Math.max(Date.now(), ...all.map(r => r.t));
  const start = end - 24 * HOUR;
  const values = all.map(r => r.aqi);
  const step = Math.max(...values) - Math.min(...values) > 150 ? 100 : 50;
  const lo = Math.max(0, Math.floor((Math.min(...values) - 10) / step) * step);
  const hi = Math.ceil((Math.max(...values) + 10) / step) * step;
  const x = t => M.l + ((t - start) / (end - start)) * (width - M.l - M.r);
  const y = v => M.t + (1 - (v - lo) / (hi - lo)) * (height - M.t - M.b);
  const yTicks = Array.from({ length: (hi - lo) / step + 1 }, (_, i) => lo + i * step);
  const xTicks = Array.from({ length: width < 480 ? 4 : 7 }, (_, i, a = width < 480 ? 3 : 6) => start + (i / a) * 24 * HOUR);

  const onMove = e => {
    const box = wrapRef.current.getBoundingClientRect();
    const t = start + ((e.clientX - box.left - M.l) / (width - M.l - M.r)) * 24 * HOUR;
    setHoverT(all.reduce((best, r) => (Math.abs(r.t - t) < Math.abs(best - t) ? r.t : best), all[0].t));
  };
  const shown = hoverT == null ? [] : series
    .map(s => ({ ...s, hit: s.readings.find(r => Math.abs(r.t - hoverT) < HOUR / 2) }))
    .filter(s => s.hit);

  return (
    <div ref={wrapRef} className="rc-wrap">
      {series.length > 1 && (
        <div className="rc-legend">
          {series.map(s => (
            <span key={s.name}><i style={{ background: s.color }} />{s.name}{s.readings.length ? "" : " (no readings)"}</span>
          ))}
        </div>
      )}
      <svg width={width} height={height} role="img" onPointerMove={onMove} onPointerDown={onMove} onPointerLeave={() => setHoverT(null)}
        aria-label={`AQI readings of the last 24 hours for ${series.map(s => s.name).join(" and ")}`}>
        {yTicks.map(v => (
          <g key={v}>
            <line x1={M.l} x2={width - M.r} y1={y(v)} y2={y(v)} stroke="rgba(255,255,255,0.08)" />
            <text x={M.l - 8} y={y(v) + 4} textAnchor="end" fontSize="11" fill={INK}>{v}</text>
          </g>
        ))}
        {xTicks.map((t, i) => (
          <text key={t} x={x(t)} y={height - 8} fontSize="11" fill={INK}
            textAnchor={i === 0 ? "start" : i === xTicks.length - 1 ? "end" : "middle"}>{timeIST(t)}</text>
        ))}
        {hoverT != null && <line x1={x(hoverT)} x2={x(hoverT)} y1={M.t} y2={height - M.b} stroke="rgba(255,255,255,0.25)" />}
        {series.map(s => (
          <g key={s.name}>
            {segments(s.readings).map(seg => (
              <polyline key={seg[0].t} points={seg.map(r => `${x(r.t)},${y(r.aqi)}`).join(" ")}
                fill="none" stroke={s.color} strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
            ))}
            {s.readings.map(r => (
              <circle key={r.t} cx={x(r.t)} cy={y(r.aqi)} r={r.t === hoverT ? 5 : 2.5} fill={s.color} />
            ))}
          </g>
        ))}
      </svg>
      {shown.length > 0 && (
        <div className="rc-tip" style={{ left: Math.min(Math.max(x(hoverT) - 80, 0), width - 170) }}>
          <div className="rc-tip-time">{dayTimeIST(shown[0].hit.t)} IST</div>
          {shown.map(s => (
            <div key={s.name}><i style={{ background: s.color }} />{series.length > 1 ? `${s.name}: ` : ""}<b>{s.hit.aqi}</b> {aqiCategory(s.hit.aqi).name}</div>
          ))}
        </div>
      )}
    </div>
  );
}
