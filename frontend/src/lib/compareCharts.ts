// Pure data helpers for the Compare page charts (no React, no imports, so `node --test` can run compareCharts.test.ts).
// Everything is built from data the page already loads: RunState, the panel evaluation and the common-denominator cells.

/** Fixed condition order and colour, used by every chart so a condition looks the same everywhere. */
export const CONDITION_ORDER = ['A', 'B', 'C', 'C-Acc', 'C-Acc+Vote', 'D'] as const
const CONDITION_COLORS: Record<string, string> = {
  A: '#64748b', B: '#d97706', C: '#0ea5e9', 'C-Acc': '#2563eb', 'C-Acc+Vote': '#7c3aed', D: '#16a34a',
}

export interface ChartCondition {
  id: string
  /** Chart label: A, B, C, C-Acc, C-Acc+Vote or D. */
  name: string
  color: string
}

/** Selected runs in the fixed condition order (not selection order). `key` is the run's condition label. */
export function chartConditions(runs: { id: string; key: string }[]): ChartCondition[] {
  const rank = (k: string) => { const i = (CONDITION_ORDER as readonly string[]).indexOf(k); return i < 0 ? CONDITION_ORDER.length : i }
  return [...runs]
    .sort((a, b) => rank(a.key) - rank(b.key))
    .map((r) => ({ id: r.id, name: r.key, color: CONDITION_COLORS[r.key] ?? '#94a3b8' }))
}

const num = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null)

/** Hallucinated share split by severity, as % of the run's non-ABSTAIN questions (so the stack equals the own-denominator rate). */
export function severityShares(dist: Record<string, number> | undefined): { partial: number; full: number } | null {
  if (!dist) return null
  const total = Object.values(dist).reduce((s, c) => s + c, 0)
  const denom = total - (dist.ABSTAIN ?? 0)
  if (denom <= 0) return null
  return { partial: (100 * (dist.HALUSINASI_SEBAGIAN ?? 0)) / denom, full: (100 * (dist.HALUSINASI_PENUH ?? 0)) / denom }
}

export const pctOf = (rate: number | null | undefined): number | null => { const v = num(rate); return v == null ? null : v * 100 }

export interface BoxStats {
  n: number
  min: number; q1: number; median: number; q3: number; max: number
  mean: number
  /** Whiskers reach the furthest value within 1.5 IQR of the box; the rest are outliers. */
  whiskerLow: number; whiskerHigh: number; outliers: number[]
}

function quantile(sorted: number[], p: number): number {
  const pos = (sorted.length - 1) * p
  const lo = Math.floor(pos)
  return sorted[lo] + (sorted[Math.min(lo + 1, sorted.length - 1)] - sorted[lo]) * (pos - lo)
}

export function boxStats(values: unknown[]): BoxStats | null {
  const v = values.map(num).filter((x): x is number => x != null).sort((a, b) => a - b)
  if (v.length === 0) return null
  const q1 = quantile(v, 0.25), q3 = quantile(v, 0.75), iqr = q3 - q1
  const inside = v.filter((x) => x >= q1 - 1.5 * iqr && x <= q3 + 1.5 * iqr)
  return {
    n: v.length, min: v[0], q1, median: quantile(v, 0.5), q3, max: v[v.length - 1],
    mean: v.reduce((s, x) => s + x, 0) / v.length,
    whiskerLow: inside[0], whiskerHigh: inside[inside.length - 1],
    outliers: v.filter((x) => x < q1 - 1.5 * iqr || x > q3 + 1.5 * iqr),
  }
}

/** Wilson 95% interval for k successes out of n, in the same unit as the inputs' ratio (0–1). Null when n = 0. */
export function wilson(k: number, n: number): [number, number] | null {
  if (!(n > 0)) return null
  const z = 1.96, p = k / n, d = 1 + (z * z) / n
  const c = (p + (z * z) / (2 * n)) / d, h = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / d
  return [Math.max(0, c - h), Math.min(1, c + h)]
}

/** Hallucinated (SEBAGIAN + PENUH) count and non-ABSTAIN denominator from a panel label distribution. */
export function hallCounts(dist: Record<string, number> | undefined): { k: number; n: number } | null {
  if (!dist) return null
  const total = Object.values(dist).reduce((s, c) => s + c, 0)
  return { k: (dist.HALUSINASI_SEBAGIAN ?? 0) + (dist.HALUSINASI_PENUH ?? 0), n: total - (dist.ABSTAIN ?? 0) }
}

/** Each label's share of the whole distribution, in %. Null when the distribution is empty. */
export function labelShare(dist: Record<string, number> | undefined, label: string): number | null {
  if (!dist) return null
  const total = Object.values(dist).reduce((s, c) => s + c, 0)
  return total > 0 ? (100 * (dist[label] ?? 0)) / total : null
}
