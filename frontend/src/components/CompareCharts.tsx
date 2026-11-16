import {
  boxStats, chartConditions, hallCounts, labelShare, pctOf, severityShares, wilson, type BoxStats, type ChartCondition,
} from '@/lib/compareCharts'
import { labelFromConfig, type CommonCells } from '@/lib/commonDenominator'
import { PanelEvaluationSection } from '@/components/PanelEvaluationSection'
import type { PanelEvaluation, PanelMetricRun } from '@/api/hooks'
import type { RunState } from '@/types/run'

type Values = Record<string, number | null | undefined>
const W = 360, H = 230, M = { t: 22, r: 10, b: 38, l: 40 }
const PW = W - M.l - M.r, PH = H - M.t - M.b

interface Series {
  name: string
  values: Values
  /** fixed colour (stacked parts); default = condition colour */
  color?: string
  light?: boolean
  /** 95% interval per condition, same unit as values; drawn as an error bar */
  ci?: Record<string, [number, number] | null | undefined>
}

function niceMax(v: number): number {
  const p = 10 ** Math.floor(Math.log10(v || 1)), f = v / p
  return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p
}

function Frame({ title, hint, children }: { title: string; hint: string; children: React.ReactNode }) {
  return (
    <div className="border border-border rounded-lg bg-surface px-3 py-3">
      <h3 className="text-sm font-medium text-text-primary">{title}</h3>
      <p className="text-xs text-text-muted mb-1">{hint}</p>
      {children}
    </div>
  )
}

const NoData = () => <div className="text-xs text-text-muted py-8 text-center">No data for the selected conditions.</div>

function Axis({ conds, max, fmt, x }: { conds: ChartCondition[]; max: number; fmt: (v: number) => string; x: (i: number) => number }) {
  return (
    <>
      {[0, 0.5, 1].map((f) => (
        <g key={f}>
          <line x1={M.l} x2={W - M.r} y1={M.t + PH * (1 - f)} y2={M.t + PH * (1 - f)} stroke="var(--color-border)" />
          <text x={M.l - 4} y={M.t + PH * (1 - f) + 3} textAnchor="end" fontSize="9" fill="var(--color-text-secondary)">{fmt(max * f)}</text>
        </g>
      ))}
      {conds.map((c, i) => (
        <text key={c.id} x={x(i)} y={H - M.b + 14} textAnchor="middle" fontSize="10" fill="var(--color-text-primary)">{c.name}</text>
      ))}
    </>
  )
}

/** Grouped bars (several series) or stacked bars. A condition with no value in any series is left out, never drawn as 0. */
function BarChart({ title, hint, conds, series, stacked, noTotal, fmt, max }: {
  title: string; hint: string; conds: ChartCondition[]; series: Series[]; stacked?: boolean; noTotal?: boolean
  fmt: (v: number) => string; max?: number
}) {
  const shown = conds.filter((c) => series.some((s) => s.values[c.id] != null))
  if (shown.length === 0) return <Frame title={title} hint={hint}><NoData /></Frame>
  const tot = (id: string) => series.reduce((s, x) => s + (x.values[id] ?? 0), 0)
  const peak = Math.max(...shown.map((c) => (stacked ? tot(c.id) : Math.max(...series.map((s) => s.ci?.[c.id]?.[1] ?? s.values[c.id] ?? 0)))))
  const top = max ?? niceMax(peak * 1.1)
  const y = (v: number) => M.t + PH * (1 - v / top)
  const slot = PW / shown.length, x = (i: number) => M.l + slot * (i + 0.5)
  const bw = stacked ? slot * 0.5 : (slot * 0.7) / series.length
  return (
    <Frame title={title} hint={hint}>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label={title}>
        <Axis conds={shown} max={top} fmt={fmt} x={x} />
        {shown.map((c, i) => {
          let acc = 0
          return series.map((s, j) => {
            const v = s.values[c.id]
            if (v == null) return null
            const x0 = stacked ? x(i) - bw / 2 : x(i) - (bw * series.length) / 2 + bw * j
            const y0 = stacked ? y(acc + v) : y(v)
            const h = stacked ? y(acc) - y(acc + v) : y(0) - y(v)
            acc += v
            const color = s.color ?? c.color, mid = x0 + (bw - 1) / 2, ci = s.ci?.[c.id]
            return (
              <g key={`${c.id}|${s.name}`}>
                <rect x={x0} y={y0} width={bw - 1} height={Math.max(h, 0)} fill={color} fillOpacity={s.light ? 0.35 : 1} stroke={s.light ? color : 'none'}>
                  <title>{`${c.name} — ${s.name}: ${fmt(v)}${ci ? ` (95% CI ${fmt(ci[0])} – ${fmt(ci[1])})` : ''}`}</title>
                </rect>
                {ci && (
                  <g stroke="var(--color-text-primary)" strokeWidth="1">
                    <line x1={mid} x2={mid} y1={y(ci[0])} y2={y(ci[1])} />
                    <line x1={mid - 3} x2={mid + 3} y1={y(ci[0])} y2={y(ci[0])} />
                    <line x1={mid - 3} x2={mid + 3} y1={y(ci[1])} y2={y(ci[1])} />
                  </g>
                )}
                {!stacked && <text x={mid} y={(ci ? y(ci[1]) : y0) - 3} textAnchor="middle" fontSize="9" fill="var(--color-text-primary)">{fmt(v)}</text>}
                {stacked && h > 12 && <text x={mid} y={y0 + h / 2 + 3} textAnchor="middle" fontSize="9" fill="#fff">{fmt(v)}</text>}
              </g>
            )
          })
        })}
        {stacked && !noTotal && shown.map((c, i) => (
          <text key={c.id} x={x(i)} y={y(tot(c.id)) - 3} textAnchor="middle" fontSize="9" fontWeight="600" fill="var(--color-text-primary)">{fmt(tot(c.id))}</text>
        ))}
      </svg>
      {series.length > 1 && (
        <div className="flex flex-wrap gap-3 text-xs text-text-secondary">
          {series.map((s) => (
            <span key={s.name} className="inline-flex items-center gap-1">
              <span className="inline-block w-3 h-3 rounded-sm border" style={{ background: s.color ?? 'var(--color-text-muted)', opacity: s.light ? 0.4 : 1, borderColor: s.color ?? 'var(--color-text-muted)' }} />
              {s.name}
            </span>
          ))}
        </div>
      )}
    </Frame>
  )
}

function BoxChart({ title, hint, conds, stats }: { title: string; hint: string; conds: ChartCondition[]; stats: Record<string, BoxStats | null> }) {
  const shown = conds.filter((c) => stats[c.id])
  if (shown.length === 0) return <Frame title={title} hint={hint}><NoData /></Frame>
  const lo = Math.min(0, ...shown.map((c) => stats[c.id]!.min)), hi = Math.max(1, ...shown.map((c) => stats[c.id]!.max))
  const y = (v: number) => M.t + PH * (1 - (v - lo) / (hi - lo))
  const slot = PW / shown.length, x = (i: number) => M.l + slot * (i + 0.5), bw = Math.min(slot * 0.5, 46)
  return (
    <Frame title={title} hint={hint}>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label={title}>
        <Axis conds={shown} max={hi - lo} fmt={(v) => (v + lo).toFixed(2)} x={x} />
        {shown.map((c, i) => {
          const s = stats[c.id]!, cx = x(i)
          return (
            <g key={c.id}>
              <title>{`${c.name} (n=${s.n}) — mean ${s.mean.toFixed(3)}, median ${s.median.toFixed(3)}, Q1 ${s.q1.toFixed(3)}, Q3 ${s.q3.toFixed(3)}, min ${s.min.toFixed(3)}, max ${s.max.toFixed(3)}`}</title>
              <line x1={cx} x2={cx} y1={y(s.whiskerLow)} y2={y(s.whiskerHigh)} stroke={c.color} />
              <rect x={cx - bw / 2} y={y(s.q3)} width={bw} height={Math.max(y(s.q1) - y(s.q3), 1)} fill={c.color} fillOpacity={0.3} stroke={c.color} />
              <line x1={cx - bw / 2} x2={cx + bw / 2} y1={y(s.median)} y2={y(s.median)} stroke={c.color} strokeWidth="2" />
              {s.outliers.map((o, k) => <circle key={k} cx={cx} cy={y(o)} r="1.8" fill={c.color} fillOpacity={0.6} />)}
              <path d={`M${cx} ${y(s.mean) - 4} l4 4 l-4 4 l-4 -4 z`} fill="#fff" stroke="var(--color-text-primary)" strokeWidth="1.2" />
              <text x={cx} y={M.t - 8} textAnchor="middle" fontSize="9" fill="var(--color-text-primary)">{`mean ${s.mean.toFixed(3)}`}</text>
            </g>
          )
        })}
      </svg>
      <div className="text-xs text-text-secondary">◇ mean · bar = median · box = Q1–Q3 · whiskers = 1.5 × IQR · dots = outliers</div>
    </Frame>
  )
}

const pct1 = (v: number) => `${v.toFixed(1)}%`
const score2 = (v: number) => v.toFixed(2)
const GOOD = '#16a34a', MID = '#f59e0b', BAD = '#dc2626', NEUTRAL = '#94a3b8'

interface Ctx {
  conds: ChartCondition[]
  runById: Record<string, RunState>
  panel: PanelEvaluation | undefined
  common: CommonCells
  /** the metric's panel result for a run (null = no data) */
  p: (metric: string, id: string) => PanelMetricRun['panel']
  pick: (f: (id: string) => number | null | undefined) => Values
  /** 95% intervals (in %) for k/n rates */
  ci: (f: (id: string) => { k: number; n: number } | null) => Series['ci']
  share: (metric: string, labels: { key: string; color: string }[]) => Series[]
}

function makeCtx(runs: RunState[], panel: PanelEvaluation | undefined, common: CommonCells): Ctx {
  const conds = chartConditions(runs.map((r) => ({ id: r.run_id, key: labelFromConfig(r.condition, r.params.binary_trust, r.params.vote_trust) ?? r.condition })))
  const p: Ctx['p'] = (metric, id) => panel?.metrics.find((m) => m.metric === metric)?.runs[id]?.panel ?? null
  const pick: Ctx['pick'] = (f) => Object.fromEntries(conds.map((c) => [c.id, f(c.id)]))
  return {
    conds, panel, common, p, pick,
    runById: Object.fromEntries(runs.map((r) => [r.run_id, r])),
    ci: (f) => Object.fromEntries(conds.map((c) => {
      const kn = f(c.id), w = kn ? wilson(kn.k, kn.n) : null
      return [c.id, w ? [w[0] * 100, w[1] * 100] as [number, number] : null]
    })),
    share: (metric, labels) => labels.map((l) => ({ name: l.key, color: l.color, values: pick((id) => labelShare(p(metric, id)?.label_distribution, l.key)) })),
  }
}

function Table({ head, rows }: { head: string[]; rows: { c: ChartCondition; cells: (string | null)[] }[] }) {
  return (
    <div className="overflow-x-auto border border-border rounded-lg mt-3">
      <table className="w-full text-xs" data-testid="chart-values">
        <thead>
          <tr className="bg-bg border-b border-border-strong text-text-secondary">
            {['Condition', ...head].map((h) => <th key={h} className="text-left font-medium px-3 py-2 whitespace-nowrap">{h}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.c.id} className="border-b border-border last:border-b-0">
              <td className="px-3 py-2 font-medium whitespace-nowrap" style={{ color: r.c.color }}>{r.c.name}</td>
              {r.cells.map((t, i) => <td key={i} className="px-3 py-2 whitespace-nowrap">{t ?? '—'}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const f = (v: number | null | undefined, fmt: (x: number) => string) => (v == null ? null : fmt(v))
const Grid = ({ children }: { children: React.ReactNode }) => <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">{children}</div>
const FOOT = 'Error bars are 95% Wilson intervals (questions treated as independent). A condition without data for a metric is left out of the chart.'

function HallucinationCharts({ x }: { x: Ctx }) {
  const { conds, common, p, pick, ci } = x
  const hall = (id: string) => pctOf(p('hallucination', id)?.hall_rate_excl_abstain)
  const counts = (id: string) => hallCounts(p('hallucination', id)?.label_distribution)
  const sev = (id: string) => severityShares(p('hallucination', id)?.label_distribution)
  const sCount = (id: string) => (common.enabled && common.byRun[id] ? { k: common.byRun[id].hallucinated, n: common.byRun[id].n } : null)
  const abst = (id: string) => pctOf(p('hallucination', id)?.abstention_rate)
  return (
    <>
      <Grid>
        <BarChart title="Hallucination rate" hint="Lower is better. Among non-ABSTAIN questions; the lighter bar is the rate on the common denominator S (needs all four conditions selected)."
          conds={conds} fmt={pct1}
          series={[{ name: 'Own denominator (excl. ABSTAIN)', values: pick(hall), ci: ci(counts) },
            ...(common.enabled ? [{ name: `Common denominator S (|S| = ${common.nS})`, values: pick((id) => pctOf(common.byRun[id]?.rate)), light: true, ci: ci(sCount) }] : [])]} />
        <BarChart title="Severity of hallucinations" hint="Lower is better. SEBAGIAN (partial) + PENUH (full), % of non-ABSTAIN questions." conds={conds} fmt={pct1} stacked
          series={[{ name: 'HALUSINASI_SEBAGIAN', values: pick((id) => sev(id)?.partial), color: MID }, { name: 'HALUSINASI_PENUH', values: pick((id) => sev(id)?.full), color: BAD }]} />
        <BarChart title="Label distribution" hint="Share of all questions per panel label (100% stacked). More FAKTUAL is better." conds={conds} fmt={pct1} stacked noTotal max={100}
          series={x.share('hallucination', [{ key: 'FAKTUAL', color: GOOD }, { key: 'HALUSINASI_SEBAGIAN', color: MID }, { key: 'HALUSINASI_PENUH', color: BAD }, { key: 'ABSTAIN', color: NEUTRAL }])} />
        <BarChart title="ABSTAIN rate" hint="Lower is better (fewer refusals); read it next to the hallucination rate." conds={conds} fmt={pct1} series={[{ name: 'ABSTAIN', values: pick(abst) }]} />
      </Grid>
      <Table head={['Halluc. (own)', '95% CI', 'Halluc. (S)', 'SEBAGIAN', 'PENUH', 'ABSTAIN']}
        rows={conds.map((c) => {
          const w = ci(counts)?.[c.id]
          return { c, cells: [f(hall(c.id), pct1), w ? `${pct1(w[0])} – ${pct1(w[1])}` : null, f(pctOf(common.byRun[c.id]?.rate), pct1), f(sev(c.id)?.partial, pct1), f(sev(c.id)?.full, pct1), f(abst(c.id), pct1)] }
        })} />
      <p className="text-xs text-text-muted mt-2">{FOOT}</p>
    </>
  )
}

function FaithfulnessCharts({ x }: { x: Ctx }) {
  const { conds, runById, p, pick, ci } = x
  const nf2 = (id: string) => (runById[id]?.nf2_excl_abstain?.status === 'ok' ? runById[id].nf2_excl_abstain?.pct ?? null : null)
  const nf2Counts = (id: string) => { const n = runById[id]?.nf2_excl_abstain; return n?.status === 'ok' && n.denominator ? { k: n.valid ?? 0, n: n.denominator } : null }
  const fm = (id: string) => pctOf(p('faithfulness', id)?.faithfulness_micro)
  const cm = (id: string) => pctOf(p('faithfulness', id)?.citation_micro)
  return (
    <>
      <Grid>
        <BarChart title="Faithfulness (micro)" hint="Higher is better. Share of claims supported by the retrieved context; ABSTAIN answers excluded." conds={conds} fmt={pct1} max={100} series={[{ name: 'Faithfulness micro', values: pick(fm) }]} />
        <BarChart title="Citation support (micro)" hint="Higher is better. Share of citations that support the claim they are attached to." conds={conds} fmt={pct1} max={100} series={[{ name: 'Citation support micro', values: pick(cm) }]} />
        <BarChart title="NF2 — valid citation (non-ABSTAIN)" hint="Higher is better. % of non-ABSTAIN answers with at least one valid citation." conds={conds} fmt={pct1} max={100} series={[{ name: 'NF2', values: pick(nf2), ci: ci(nf2Counts) }]} />
        <BarChart title="Faithfulness: micro vs macro" hint="Higher is better. Micro pools all claims; macro averages each answer's own ratio." conds={conds} fmt={pct1} max={100}
          series={[{ name: 'Micro', values: pick(fm) }, { name: 'Macro', values: pick((id) => pctOf(p('faithfulness', id)?.faithfulness_macro)), light: true }]} />
      </Grid>
      <Table head={['Faithfulness micro', 'Faithfulness macro', 'Citation micro', 'Citation macro', 'Claims rated', 'NF2']}
        rows={conds.map((c) => {
          const pp = p('faithfulness', c.id)
          return { c, cells: [f(fm(c.id), pct1), f(pctOf(pp?.faithfulness_macro), pct1), f(cm(c.id), pct1), f(pctOf(pp?.citation_macro), pct1), pp?.claims_rated != null ? String(pp.claims_rated) : null, f(nf2(c.id), pct1)] }
        })} />
      <p className="text-xs text-text-muted mt-2">{FOOT} Faithfulness A is not applicable (no retrieved context).</p>
    </>
  )
}

function AnswerRelevanceCharts({ x }: { x: Ctx }) {
  const { conds, runById, p, pick } = x
  const cosine = Object.fromEntries(conds.map((c) => [c.id, boxStats((runById[c.id]?.results ?? []).map((r) => r.similarity))]))
  const mean = (id: string) => p('ansrel', id)?.mean_score
  const L = [{ key: 'MENJAWAB', color: GOOD }, { key: 'MENJAWAB_SEBAGIAN', color: MID }, { key: 'TIDAK_MENJAWAB', color: BAD }]
  return (
    <>
      <Grid>
        <BarChart title="Answer relevance" hint="Higher is better. Mean panel score (MENJAWAB = 1, SEBAGIAN = 0.5, TIDAK = 0)." conds={conds} fmt={score2} max={1} series={[{ name: 'Mean score', values: pick(mean) }]} />
        <BarChart title="Label distribution" hint="Share of questions per label (100% stacked). More MENJAWAB is better." conds={conds} fmt={pct1} stacked noTotal max={100} series={x.share('ansrel', L)} />
        <BoxChart title="Cosine similarity" hint="Higher is better. Per-question similarity to the reference answer." conds={conds} stats={cosine} />
      </Grid>
      <Table head={['Mean score', 'MENJAWAB', 'SEBAGIAN', 'TIDAK', 'Cosine (mean)']}
        rows={conds.map((c) => {
          const d = p('ansrel', c.id)?.label_distribution
          return { c, cells: [f(mean(c.id), (v) => v.toFixed(3)), ...L.map((l) => f(labelShare(d, l.key), pct1)), f(cosine[c.id]?.mean, (v) => v.toFixed(3))] }
        })} />
    </>
  )
}

function ContextRelevanceCharts({ x }: { x: Ctx }) {
  // Condition A retrieves no context, so it never appears here.
  const { conds: all, p, pick } = x
  const conds = all.filter((c) => x.runById[c.id]?.condition !== 'A')
  const mean = (id: string) => p('ctxrel', id)?.mean_score
  const L = [{ key: 'RELEVANT', color: GOOD }, { key: 'PARTIAL', color: MID }, { key: 'IRRELEVANT', color: BAD }]
  return (
    <>
      <Grid>
        <BarChart title="Context relevance" hint="Higher is better. Mean score of retrieved items (RELEVANT = 1, PARTIAL = 0.5, IRRELEVANT = 0)." conds={conds} fmt={score2} max={1} series={[{ name: 'Mean score', values: pick(mean) }]} />
        <BarChart title="Label distribution" hint="Share of retrieved items per label (100% stacked). More RELEVANT is better." conds={conds} fmt={pct1} stacked noTotal max={100} series={x.share('ctxrel', L)} />
        <BarChart title="Questions with ≥ 1 RELEVANT item" hint="Higher is better. % of questions where retrieval found at least one relevant item." conds={conds} fmt={pct1} max={100}
          series={[{ name: '≥ 1 RELEVANT', values: pick((id) => p('ctxrel', id)?.pct_questions_with_relevant) }]} />
        <BarChart title="Rank 1 vs ranks 2+" hint="Higher is better. Mean score of the top-ranked item vs the rest; a gap means ranking puts better items first." conds={conds} fmt={score2} max={1}
          series={[{ name: 'Rank 1', values: pick((id) => p('ctxrel', id)?.mean_score_rank1) }, { name: 'Ranks 2+', values: pick((id) => p('ctxrel', id)?.mean_score_rank2plus), light: true }]} />
      </Grid>
      <Table head={['Mean score', 'RELEVANT', 'PARTIAL', 'IRRELEVANT', '≥ 1 RELEVANT', 'Rank 1', 'Ranks 2+']}
        rows={conds.map((c) => {
          const pp = p('ctxrel', c.id)
          return { c, cells: [f(mean(c.id), (v) => v.toFixed(3)), ...L.map((l) => f(labelShare(pp?.label_distribution, l.key), pct1)), f(pp?.pct_questions_with_relevant, pct1), f(pp?.mean_score_rank1, (v) => v.toFixed(3)), f(pp?.mean_score_rank2plus, (v) => v.toFixed(3))] }
        })} />
    </>
  )
}

const PANELS = {
  hallucination: HallucinationCharts,
  faithfulness: FaithfulnessCharts,
  ansrel: AnswerRelevanceCharts,
  ctxrel: ContextRelevanceCharts,
} as const
export type MetricKey = keyof typeof PANELS

/** Charts of the selected conditions for one evaluation metric, then that metric's detailed panel tables.
 * `before` / `after` let the page add metric-specific extras around them. */
export function CompareMetricPanel({ metric, runs, panel, common, mode, runNames, before, after }: {
  metric: MetricKey
  runs: RunState[]
  panel: PanelEvaluation | undefined
  common: CommonCells
  mode: 'own' | 'common'
  runNames: Record<string, string>
  before?: React.ReactNode
  after?: React.ReactNode
}) {
  const Charts = PANELS[metric]
  return (
    <div data-testid="compare-charts">
      <p className="text-xs text-text-muted mb-3">
        Panel = majority vote of the judges (median on the ordinal scale if all three differ). Charts show the runs selected above; the tables below them give the per-judge detail.
      </p>
      {before}
      <Charts x={makeCtx(runs, panel, common)} />
      <div className="mt-6">
        <PanelEvaluationSection runIds={runs.map((r) => r.run_id)} runNames={runNames} common={common} mode={mode} only={metric} />
      </div>
      {after}
    </div>
  )
}
