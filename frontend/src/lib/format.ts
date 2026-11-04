/** "12.3s" for short runs, "2m 05s" once a run crosses a minute -- shared
 * between MetricSummaryCards and HistoryComparePage so "usage time" reads
 * consistently everywhere it's compared. */
export function fmtDuration(seconds: number | null | undefined): string {
  if (seconds == null) return '—'
  if (seconds < 60) return `${seconds.toFixed(1)}s`
  const minutes = Math.floor(seconds / 60)
  const rest = Math.round(seconds % 60)
  return `${minutes}m ${String(rest).padStart(2, '0')}s`
}

/** Runs from the C-v2 pipeline (retrieval v5) -- shown with a "(v2)" tag so they
 * are never mistaken for the older C runs that share the same run_label. */
export function isCV2(condition: string, cRetrievalVersion: string | null | undefined): boolean {
  return condition === 'C' && cRetrievalVersion === 'v5'
}

/** Main C cells (Amendment 20): C-Acc = binary answer weight (accepted = 1, else 0; formerly "C-noTrust"),
 * C-Acc+Vote = 0.7 * accepted + 0.3 * norm_log(upvote score). */
export function isCAcc(condition: string, binaryTrust: boolean | null | undefined, voteTrust?: boolean | null): boolean {
  return condition === 'C' && (!!binaryTrust || !!voteTrust)
}

export function v2Suffix(
  condition: string,
  cRetrievalVersion: string | null | undefined,
  binaryTrust?: boolean | null,
  voteTrust?: boolean | null,
): string {
  if (condition === 'C' && voteTrust) return ' (Acc+Vote)'
  if (isCAcc(condition, binaryTrust)) return ' (Acc)'
  return isCV2(condition, cRetrievalVersion) ? ' (v2)' : ''
}

/** "88.6% (273/308)" / "n/a" (condition A) / "—" (panel missing or incomplete). */
export function fmtNf2ExclAbstain(x: { status: string; valid?: number; denominator?: number; pct?: number | null } | undefined): string {
  if (!x) return '—'
  if (x.status === 'n/a') return 'n/a'
  if (x.status !== 'ok' || x.pct == null) return '—'
  return `${x.pct.toFixed(1)}% (${x.valid}/${x.denominator})`
}
