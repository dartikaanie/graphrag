import { useState } from 'react'
import { CONDITION_COLOR } from '@/lib/demoFormat'

export interface RangeRow {
  key: string
  values: (number | null)[]   // penilaian ke-1, ke-2, ke-3
  mean: number | null
}

// identity of the repeat = marker shape (color already encodes the condition)
function Marker({ i, x, y, color }: { i: number; x: number; y: number; color: string }) {
  const r = 5
  if (i === 0) return <circle cx={x} cy={y} r={r} fill={color} stroke="var(--color-surface)" strokeWidth={2} />
  if (i === 1) return <rect x={x - r} y={y - r} width={r * 2} height={r * 2} fill={color} stroke="var(--color-surface)" strokeWidth={2} />
  return <path d={`M${x},${y - r - 1} L${x + r + 1},${y + r} L${x - r - 1},${y + r} Z`} fill={color} stroke="var(--color-surface)" strokeWidth={2} />
}

export function RepeatLegend() {
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-text-secondary">
      {['Penilaian ke-1 (resmi)', 'Penilaian ke-2', 'Penilaian ke-3'].map((t, i) => (
        <span key={t} className="flex items-center gap-1.5">
          <svg width={14} height={14}><Marker i={i} x={7} y={7} color="var(--color-text-secondary)" /></svg>
          {t}
        </span>
      ))}
      <span className="flex items-center gap-1.5">
        <svg width={14} height={14}><line x1={7} x2={7} y1={1} y2={13} stroke="var(--color-text-primary)" strokeWidth={2} /></svg>
        Rata-rata 3 penilaian
      </span>
    </div>
  )
}

/** One row per condition: min-max range, the three repeats as markers, the mean as a tick. One axis (%). */
export function RangeChart({ rows, min = 0, max }: { rows: RangeRow[]; min?: number; max?: number }) {
  const [hover, setHover] = useState<string | null>(null)
  const all = rows.flatMap((r) => r.values).filter((v): v is number => v !== null)
  const top = max ?? (all.length ? Math.ceil(Math.max(...all) / 5) * 5 + 5 : 1)
  const labelW = 86
  const valueW = 70
  const W = 460
  const plotW = W - labelW - valueW
  const rowH = 30
  const axisH = 18
  const H = rows.length * rowH + axisH
  const x = (v: number) => labelW + ((v - min) / (top - min)) * plotW
  const ticks = Array.from({ length: 5 }, (_, i) => min + ((top - min) * i) / 4)

  return (
    <div className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img">
        {ticks.map((t) => (
          <g key={t}>
            <line x1={x(t)} x2={x(t)} y1={0} y2={rows.length * rowH} stroke="var(--color-border)" strokeWidth={1} />
            <text x={x(t)} y={rows.length * rowH + 13} textAnchor="middle" fontSize={10} fill="var(--color-text-muted)">{t.toFixed(0)}%</text>
          </g>
        ))}
        {rows.map((r, i) => {
          const y = i * rowH + rowH / 2
          const vals = r.values.filter((v): v is number => v !== null)
          const color = CONDITION_COLOR[r.key] ?? '#94a3b8'
          const dim = hover !== null && hover !== r.key
          return (
            <g key={r.key} onMouseEnter={() => setHover(r.key)} onMouseLeave={() => setHover(null)} style={{ opacity: dim ? 0.4 : 1 }}>
              <rect x={0} y={i * rowH} width={W} height={rowH} fill="transparent" />
              <text x={labelW - 8} y={y} dominantBaseline="middle" textAnchor="end" fontSize={12} fill="var(--color-text-primary)">{r.key}</text>
              {vals.length > 1 && (
                <line x1={x(Math.min(...vals))} x2={x(Math.max(...vals))} y1={y} y2={y} stroke={color} strokeOpacity={0.45} strokeWidth={6} strokeLinecap="round" />
              )}
              {r.values.map((v, j) => (v === null ? null : <Marker key={j} i={j} x={x(v)} y={y} color={color} />))}
              {r.mean !== null && <line x1={x(r.mean)} x2={x(r.mean)} y1={y - 9} y2={y + 9} stroke="var(--color-text-primary)" strokeWidth={2} />}
              <text x={W - valueW + 8} y={y} dominantBaseline="middle" fontSize={12} fill="var(--color-text-primary)">
                {r.mean === null ? 'n/a' : `x̄ ${r.mean.toFixed(1)}%`}
              </text>
            </g>
          )
        })}
      </svg>
      {hover && (() => {
        const r = rows.find((x) => x.key === hover)!
        return (
          <div className="pointer-events-none absolute right-0 top-0 rounded-md border border-border bg-surface px-2.5 py-1.5 text-xs shadow-md">
            <div className="flex items-center gap-1.5 font-medium text-text-primary">
              <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[r.key] }} />
              {r.key}
            </div>
            {r.values.map((v, i) => (
              <div key={i} className="tabular-nums text-text-secondary">Penilaian ke-{i + 1}: {v === null ? 'n/a' : `${v.toFixed(1)}%`}</div>
            ))}
            <div className="tabular-nums text-text-primary">Rata-rata: {r.mean === null ? 'n/a' : `${r.mean.toFixed(1)}%`}</div>
          </div>
        )
      })()}
    </div>
  )
}
