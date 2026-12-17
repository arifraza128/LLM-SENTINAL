import React from 'react';
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

/**
 * Editorial grouped bar chart matching BizLink ("New customers"):
 * - Solid #1F1F1F bars (Findings) paired with 45-degree diagonal hatched bars (Passed)
 * - Rounded top corners, zero gridlines, clean minimalist axes
 */
export function HatchedBarChart({ data }) {
  const safeData =
    data && data.length > 0
      ? data
      : [
          { label: 'Inj', findings: 0, passed: 0 },
          { label: 'Leak', findings: 0, passed: 0 },
          { label: 'Data', findings: 0, passed: 0 },
          { label: 'Jail', findings: 0, passed: 0 },
          { label: 'Out', findings: 0, passed: 0 },
          { label: 'RAG', findings: 0, passed: 0 },
        ];

  return (
    <div className="h-[116px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={safeData} barGap={3} barCategoryGap="24%" margin={{ top: 6, right: 4, left: -28, bottom: 0 }}>
          <defs>
            <pattern
              id="sentinelHatch"
              width="6"
              height="6"
              patternUnits="userSpaceOnUse"
              patternTransform="rotate(45)"
            >
              <line x1="0" y1="0" x2="0" y2="6" stroke="#C4C4BC" strokeWidth="1.5" />
            </pattern>
          </defs>
          <XAxis
            dataKey="label"
            axisLine={false}
            tickLine={false}
            tick={{ fill: '#6E6E6E', fontSize: 11 }}
          />
          <YAxis
            allowDecimals={false}
            axisLine={false}
            tickLine={false}
            tick={{ fill: '#6E6E6E', fontSize: 10 }}
          />
          <Tooltip
            cursor={{ fill: 'rgba(31,31,31,0.04)' }}
            contentStyle={{
              backgroundColor: '#1F1F1F',
              border: 'none',
              borderRadius: '8px',
              color: '#FFFFFF',
              fontSize: '11px',
              padding: '6px 10px',
            }}
            itemStyle={{ color: '#FFFFFF' }}
            labelStyle={{ color: '#B5B5B5', marginBottom: '2px' }}
          />
          <Bar
            dataKey="passed"
            name="Passed"
            fill="url(#sentinelHatch)"
            stroke="#C4C4BC"
            strokeWidth={0.6}
            radius={[4, 4, 0, 0]}
            maxBarSize={14}
          />
          <Bar
            dataKey="findings"
            name="Findings"
            fill="#1F1F1F"
            radius={[4, 4, 0, 0]}
            maxBarSize={14}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * 180-degree Semicircular Radial Tick Gauge matching BizLink ("68% Successful deals"):
 * - 45 radiating thin tick marks arranged in a semicircle
 * - Filled portion in #1F1F1F, unfilled portion in #DCDCD6
 */
export function RadialTickGauge({ percentage = 0, label = 'Security pass rate' }) {
  const clamped = Math.max(0, Math.min(100, Math.round(percentage)));
  const totalTicks = 45;
  const filledTicks = Math.round((clamped / 100) * totalTicks);

  const cx = 110;
  const cy = 104;
  const rInner = 70;
  const rOuter = 86;

  const ticks = Array.from({ length: totalTicks }, (_, i) => {
    // Sweep from 180 deg (left) to 0 deg (right)
    const angleDeg = 180 - (i / (totalTicks - 1)) * 180;
    const rad = (angleDeg * Math.PI) / 180;
    const x1 = cx + rInner * Math.cos(rad);
    const y1 = cy - rInner * Math.sin(rad);
    const x2 = cx + rOuter * Math.cos(rad);
    const y2 = cy - rOuter * Math.sin(rad);
    const isFilled = i < filledTicks;
    return { x1, y1, x2, y2, isFilled, key: i };
  });

  return (
    <div className="flex flex-col items-center justify-center h-[126px]">
      <svg viewBox="0 0 220 118" className="w-[210px] h-[112px] overflow-visible">
        {ticks.map((t) => (
          <line
            key={t.key}
            x1={t.x1}
            y1={t.y1}
            x2={t.x2}
            y2={t.y2}
            stroke={t.isFilled ? '#1F1F1F' : '#DCDCD6'}
            strokeWidth={1.6}
            strokeLinecap="round"
          />
        ))}
        <text
          x={cx}
          y={cy - 18}
          textAnchor="middle"
          className="fill-[#1F1F1F] tabular-nums"
          style={{ fontSize: '28px', fontWeight: 500, letterSpacing: '-0.02em' }}
        >
          {clamped}%
        </text>
        <text
          x={cx}
          y={cy + 2}
          textAnchor="middle"
          className="fill-[#6E6E6E]"
          style={{ fontSize: '11.5px', fontWeight: 400 }}
        >
          {label}
        </text>
      </svg>
    </div>
  );
}
