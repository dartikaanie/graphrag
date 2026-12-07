// Formatting helpers of the demo pages

export const CONDITION_ORDER = ['A', 'B-vec', 'B-Acc', 'C-Acc', 'C-Acc+Vote'] as const

export function cx(...c: (string | false | null | undefined)[]) {
  return c.filter(Boolean).join(' ')
}

export function fmtNum(v: number | null | undefined, digits = 2, suffix = '') {
  return v === null || v === undefined || Number.isNaN(v) ? '—' : `${v.toFixed(digits)}${suffix}`
}

export function fmtPct(v: number | null | undefined) {
  return v === null || v === undefined ? '—' : `${v.toFixed(1)}%`
}

export function fmtUsd(v: number | null | undefined) {
  return v === null || v === undefined ? '—' : `$${v < 0.01 ? v.toFixed(5) : v.toFixed(4)}`
}

// Categorical slots 1-5 of the dataviz reference palette, validated (light): fixed per condition, never by rank.
export const CONDITION_COLOR: Record<string, string> = {
  A: '#257de0',
  'B-vec': '#f47230',
  'B-Acc': '#00b894',
  'C-Acc': '#f2a600',
  'C-Acc+Vote': '#ee7fac',
}
