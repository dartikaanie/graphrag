// Logic of the "Denominator" toggle on the Compare page. Kept free of React and of imports so it can be tested with
// `node --test` (see commonDenominator.test.ts). Counts and rates only.

export const COMMON_LABELS = ['A', 'B', 'C-Acc', 'C-Acc+Vote'] as const
export type CommonLabel = (typeof COMMON_LABELS)[number]
export type DenominatorMode = 'own' | 'common'

export const COMMON_TOOLTIP = 'S = questions not ABSTAIN in B, C-Acc and C-Acc+Vote. Descriptive only.'

export interface CommonTable {
  n: number
  FAKTUAL: number
  HALUSINASI_SEBAGIAN: number
  HALUSINASI_PENUH: number
  ABSTAIN: number
  other: number
  hallucinated: number
  rate_common_denominator: number | null
}

export interface PreviousRate {
  n: number
  abstain: number
  hallucinated: number
  denominator: number
  rate_excluding_own_abstain: number | null
}

export interface CommonStratum {
  n: number
  changed_label: number
  unchanged_label: number
  transitions: Record<string, number>
}

export interface CommonDenominatorData {
  available: boolean
  reason?: string
  source?: 'saved' | 'recomputed'
  stale_reason?: string | null
  note: string
  runs: Record<CommonLabel, { run_id: string | null; run_file: string }>
  n_test_questions: number
  n_S: number
  S: number[]
  excluded_questions: { question_id: number; abstain_in: string[]; unresolved_in: string[] }[]
  abstain_counts: Record<string, number>
  abstain_overlap: Record<string, number>
  S_panel: Record<CommonLabel, CommonTable>
  S_per_judge: Record<string, Record<CommonLabel, CommonTable>>
  previous_rate_full_set: Record<CommonLabel, PreviousRate>
  c_acc_vs_c_acc_vote_on_S: {
    n_questions_in_both: number
    mean_top5_overlap: number | null
    identical_context_as_set: number
    all: CommonStratum
    identical_context: CommonStratum
    different_context: CommonStratum
  }
}

export interface CommonAvailability {
  enabled: boolean
  reason: string | null
  /** history id -> condition label, for the selected runs that belong to the four conditions. */
  labelByRunId: Record<string, CommonLabel>
}

/** "Common (S)" needs all four conditions among the selected runs; otherwise it is disabled with a short reason. */
export function commonAvailability(
  selectedIds: string[],
  runs: Partial<Record<CommonLabel, { run_id: string | null }>> | undefined,
): CommonAvailability {
  if (!runs) return { enabled: false, reason: 'The common-denominator data is not loaded.', labelByRunId: {} }
  const labelByRunId: Record<string, CommonLabel> = {}
  for (const label of COMMON_LABELS) {
    const id = runs[label]?.run_id
    if (id && selectedIds.includes(id)) labelByRunId[id] = label
  }
  const present = new Set(Object.values(labelByRunId))
  const missing = COMMON_LABELS.filter((l) => !present.has(l))
  if (missing.length === 0) return { enabled: true, reason: null, labelByRunId }
  return {
    enabled: false,
    reason: `Common (S) needs all four runs selected (A, B, C-Acc, C-Acc+Vote). Missing: ${missing.join(', ')}.`,
    labelByRunId,
  }
}

/** The four conditions in the order the selected runs appear on the page. */
export function orderedLabels(selectedIds: string[], labelByRunId: Record<string, CommonLabel>): CommonLabel[] {
  return selectedIds.map((id) => labelByRunId[id]).filter((l): l is CommonLabel => !!l)
}

export function fmtRate(x: number | null | undefined): string {
  return x == null ? '—' : `${(100 * x).toFixed(2)}%`
}

/** The mode actually shown: "common" falls back to "own" whenever it is not available. */
export function effectiveMode(mode: DenominatorMode, availability: CommonAvailability): DenominatorMode {
  return mode === 'common' && availability.enabled ? 'common' : 'own'
}

/** The condition of a run from its own config (condition letter + binary_trust / vote_trust), never from a display label.
 * Only the four conditions of this analysis map to a label; D and the C-v2 reference return null. */
export function labelFromConfig(
  condition: string,
  binaryTrust?: boolean | null,
  voteTrust?: boolean | null,
): CommonLabel | null {
  if (condition === 'A') return 'A'
  if (condition === 'B') return 'B'
  if (condition === 'C') {
    if (voteTrust && !binaryTrust) return 'C-Acc+Vote'
    if (binaryTrust && !voteTrust) return 'C-Acc'
  }
  return null
}

export const COMMON_NEEDS_ALL = 'n/a (needs all four runs)'

export interface CommonCell {
  hallucinated: number
  n: number
  rate: number | null
}

export interface CommonCells {
  enabled: boolean
  nS: number | null
  byRun: Record<string, CommonCell>
  /** Runs with the lowest rate on S (only with at least two runs). */
  lowest: Set<string>
}

/** Rate on S for the selected runs. Enabled only when A, B, C-Acc and C-Acc+Vote are all selected, matched by run config,
 * and each is the very run the analysis was computed from; otherwise every cell is "n/a". */
export function commonCells(
  selected: { id: string; label: CommonLabel | null }[],
  data: Pick<CommonDenominatorData, 'available' | 'runs' | 'n_S' | 'S_panel'> | undefined,
): CommonCells {
  const none: CommonCells = { enabled: false, nS: data?.available ? data.n_S : null, byRun: {}, lowest: new Set() }
  if (!data?.available) return none
  const byRun: Record<string, CommonCell> = {}
  for (const label of COMMON_LABELS) {
    const sel = selected.find((s) => s.label === label)
    if (!sel || data.runs[label]?.run_id !== sel.id) return none
    const t = data.S_panel[label]
    byRun[sel.id] = { hallucinated: t.hallucinated, n: t.n, rate: t.rate_common_denominator }
  }
  const rates = selected.filter((s) => byRun[s.id]?.rate != null).map((s) => [s.id, byRun[s.id].rate as number] as const)
  const lowest = rates.length < 2 ? new Set<string>() : new Set(rates.filter(([, v]) => v === Math.min(...rates.map((r) => r[1]))).map(([id]) => id))
  return { enabled: true, nS: data.n_S, byRun, lowest }
}

/** Hallucinated (SEBAGIAN + PENUH) and ABSTAIN counts from a panel label distribution. */
export function hallucinatedAndAbstain(dist: Record<string, number> | undefined): { hallucinated: number; abstain: number } {
  return {
    hallucinated: (dist?.HALUSINASI_SEBAGIAN ?? 0) + (dist?.HALUSINASI_PENUH ?? 0),
    abstain: dist?.ABSTAIN ?? 0,
  }
}

export function fmtOnS(cell: CommonCell | undefined): string {
  return cell ? `${fmtRate(cell.rate)} (${cell.hallucinated}/${cell.n})` : COMMON_NEEDS_ALL
}
