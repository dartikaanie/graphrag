import { useState } from 'react'
import { CONDITION_COLOR } from '@/lib/demoFormat'

export interface Bar {
  key: string
  value: number | null
  detail?: string
}

/**
 * Horizontal bars, one per condition, one measure. Value labels sit beside every bar (the palette's contrast WARN
 * requires visible labels); hover shows a tooltip with the detail line.
 */
export function BarChart({
  bars,
  max,
  format,
  better,
  height = 22,
}: {
  bars: Bar[]
  max?: number
  format: (v: number) => string
  better?: 'lower' | 'higher'
  height?: number
}) {
  const [hover, setHover] = useState<string | null>(null)
  const vals = bars.map((b) => b.value).filter((v): v is number => v !== null)
  const top = max ?? (vals.length ? Math.max(...vals) * 1.1 : 1)
  const best = vals.length ? (better === 'lower' ? Math.min(...vals) : better === 'higher' ? Math.max(...vals) : null) : null
  const labelW = 86
  const valueW = 64
  const W = 420
  const plotW = W - labelW - valueW
  const gap = 8
  const H = bars.length * (height + gap)

  return (
    <div className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img">
        {/* recessive baseline */}
        <line x1={labelW} x2={labelW} y1={0} y2={H - gap} stroke="var(--color-border-strong)" strokeWidth={1} />
        {bars.map((b, i) => {
          const y = i * (height + gap)
          const w = b.value === null ? 0 : Math.max(2, (b.value / top) * plotW)
          const isBest = best !== null && b.value === best && vals.length > 1
          const dim = hover !== null && hover !== b.key
          return (
            <g
              key={b.key}
              onMouseEnter={() => setHover(b.key)}
              onMouseLeave={() => setHover(null)}
              style={{ opacity: dim ? 0.45 : 1, transition: 'opacity 120ms' }}
            >
              {/* hit target larger than the mark */}
              <rect x={0} y={y - gap / 2} width={W} height={height + gap} fill="transparent" />
              <text x={labelW - 8} y={y + height / 2} dominantBaseline="middle" textAnchor="end" fontSize={12} fill="var(--color-text-primary)">
                {b.key}
              </text>
              {b.value !== null && (
                // square at the baseline, 4px rounded data end
                <path
                  d={`M${labelW},${y} h${Math.max(0, w - 4)} a4,4 0 0 1 4,4 v${height - 8} a4,4 0 0 1 -4,4 h${-Math.max(0, w - 4)} z`}
                  fill={CONDITION_COLOR[b.key] ?? '#94a3b8'}
                />
              )}
              <text
                x={labelW + w + 6}
                y={y + height / 2}
                dominantBaseline="middle"
                fontSize={12}
                fontWeight={isBest ? 600 : 400}
                fill="var(--color-text-primary)"
              >
                {b.value === null ? 'n/a' : format(b.value)}
                {isBest ? ' ★' : ''}
              </text>
            </g>
          )
        })}
      </svg>
      {hover && (
        <div className="pointer-events-none absolute right-0 top-0 rounded-md border border-border bg-surface px-2.5 py-1.5 text-xs shadow-md">
          {(() => {
            const b = bars.find((x) => x.key === hover)!
            return (
              <>
                <div className="flex items-center gap-1.5 font-medium text-text-primary">
                  <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[b.key] }} />
                  {b.key}
                </div>
                <div className="tabular-nums text-text-primary">{b.value === null ? 'n/a' : format(b.value)}</div>
                {b.detail && <div className="text-text-secondary">{b.detail}</div>}
              </>
            )
          })()}
        </div>
      )}
    </div>
  )
}

export function ConditionLegend() {
  return (
    <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-text-secondary">
      {Object.entries(CONDITION_COLOR).map(([k, c]) => (
        <span key={k} className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: c }} />
          {k}
        </span>
      ))}
      <span className="text-text-muted">★ = nilai terbaik</span>
    </div>
  )
}
