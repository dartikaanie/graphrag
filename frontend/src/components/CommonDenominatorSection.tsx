import { Link } from 'react-router-dom'
import { InfoTooltip } from '@/components/InfoTooltip'
import {
  COMMON_TOOLTIP,
  fmtRate,
  type CommonDenominatorData,
  type CommonLabel,
  type CommonTable,
} from '@/lib/commonDenominator'

const TH = 'text-left font-medium text-text-secondary px-3 py-2'
const TD = 'px-3 py-2'

function CountsTable({ labels, tables }: { labels: CommonLabel[]; tables: Record<CommonLabel, CommonTable> }) {
  const rows: [string, (t: CommonTable) => string | number][] = [
    ['FAKTUAL', (t) => t.FAKTUAL],
    ['HALUSINASI_SEBAGIAN', (t) => t.HALUSINASI_SEBAGIAN],
    ['HALUSINASI_PENUH', (t) => t.HALUSINASI_PENUH],
    ['ABSTAIN', (t) => t.ABSTAIN],
    ['hallucinated (SEBAGIAN + PENUH)', (t) => t.hallucinated],
    ['rate = hallucinated / |S|', (t) => fmtRate(t.rate_common_denominator)],
  ]
  return (
    <div className="overflow-x-auto border border-border rounded-lg">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-bg border-b border-border-strong">
            <th className={TH}>Panel label on S</th>
            {labels.map((l) => <th key={l} className={TH}>{l}{l === 'A' ? ' (reference)' : ''}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map(([name, f]) => (
            <tr key={name} className="border-b border-border last:border-b-0">
              <td className={`${TD} text-text-secondary`}>{name}</td>
              {labels.map((l) => (
                <td key={l} className={`${TD} text-text-primary ${name.startsWith('rate') ? 'font-semibold' : ''}`}>{f(tables[l])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

/** Shown in "Common (S)" mode on the Compare page: the hallucination analysis recalculated on S. Counts and rates only. */
export function CommonDenominatorSection({
  data, labels,
}: { data: CommonDenominatorData; labels: CommonLabel[] }) {
  const overlap = data.abstain_overlap
  const regions = Object.entries(overlap).filter(([k]) => k !== 'union')
  const maxRegion = Math.max(1, ...regions.map(([, v]) => v))
  const excluded = data.excluded_questions
  const linkRun = data.runs['C-Acc+Vote']?.run_id
  const qLink = (q: number) => (linkRun
    ? <Link key={q} to={`/history/${linkRun}/q/${q}`} className="hover:text-primary hover:underline">{q}</Link>
    : <span key={q}>{q}</span>)
  const cmp = data.c_acc_vs_c_acc_vote_on_S

  return (
    <div className="mt-6" data-testid="common-denominator-section">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1 mb-1">
        <div className="text-3xl font-semibold text-text-primary" data-testid="common-n-s">|S| = {data.n_S}</div>
        <div className="text-sm text-text-secondary">of {data.n_test_questions} test questions</div>
        <InfoTooltip text={COMMON_TOOLTIP} />
      </div>
      <p className="text-xs text-text-muted mb-1">{COMMON_TOOLTIP}</p>
      <p className="text-xs text-text-muted mb-4">
        Source: {data.source === 'saved' ? 'saved report (up to date)' : `recomputed on request (${data.stale_reason})`}.
      </p>

      <h2 className="text-sm font-medium text-text-secondary mb-2">Hallucination on S (same denominator for every condition)</h2>
      <CountsTable labels={labels} tables={data.S_panel} />

      <h2 className="text-sm font-medium text-text-secondary mt-6 mb-2">Previous rate and common rate</h2>
      <div className="overflow-x-auto border border-border rounded-lg">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-bg border-b border-border-strong">
              <th className={TH}>Condition</th>
              <th className={TH}>Previous: hallucinated / (n − own ABSTAIN)</th>
              <th className={TH}>Previous rate</th>
              <th className={TH}>Common rate (S)</th>
              <th className={TH}>ABSTAIN (of {data.n_test_questions})</th>
            </tr>
          </thead>
          <tbody>
            {labels.map((l) => {
              const p = data.previous_rate_full_set[l]
              const t = data.S_panel[l]
              return (
                <tr key={l} className="border-b border-border last:border-b-0">
                  <td className={`${TD} font-medium text-text-primary`}>{l}</td>
                  <td className={TD}>{p.hallucinated} / {p.denominator}</td>
                  <td className={TD}>{fmtRate(p.rate_excluding_own_abstain)}</td>
                  <td className={`${TD} font-semibold`}>{t.hallucinated} / {t.n} = {fmtRate(t.rate_common_denominator)}</td>
                  <td className={TD}>{p.abstain}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      <h2 className="text-sm font-medium text-text-secondary mt-6 mb-2">
        ABSTAIN overlap of B, C-Acc and C-Acc+Vote (questions excluded from S: {overlap.union})
      </h2>
      <div className="overflow-x-auto border border-border rounded-lg">
        <table className="w-full text-sm">
          <tbody>
            {regions.map(([k, v]) => (
              <tr key={k} className="border-b border-border last:border-b-0">
                <td className={`${TD} text-text-secondary whitespace-nowrap`}>{k.replace(/_/g, ' ')}</td>
                <td className={`${TD} w-16 text-text-primary`}>{v}</td>
                <td className={`${TD} w-full`}>
                  <div className="h-2 bg-text-secondary/60 rounded-sm" style={{ width: `${(100 * v) / maxRegion}%` }} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <details className="mt-6 border border-border rounded-lg">
        <summary className="px-3 py-2 text-sm font-medium text-text-secondary cursor-pointer">Per judge on S (each judge's own labels)</summary>
        <div className="px-3 pb-3 space-y-4">
          {Object.entries(data.S_per_judge).map(([judge, tables]) => (
            <div key={judge}>
              <div className="text-sm font-medium text-text-primary mb-1">{judge}</div>
              <CountsTable labels={labels} tables={tables} />
            </div>
          ))}
        </div>
      </details>

      <details className="mt-4 border border-border rounded-lg">
        <summary className="px-3 py-2 text-sm font-medium text-text-secondary cursor-pointer">C-Acc → C-Acc+Vote on S: changed panel labels</summary>
        <div className="px-3 pb-3 text-sm">
          <p className="text-xs text-text-muted mb-2">
            Mean top-5 overlap {cmp.mean_top5_overlap}; identical as a set: {cmp.identical_context_as_set} of {cmp.n_questions_in_both}.
          </p>
          <table className="text-sm">
            <thead>
              <tr><th className={TH}>Questions</th><th className={TH}>n</th><th className={TH}>Label changed</th><th className={TH}>Unchanged</th></tr>
            </thead>
            <tbody>
              {(['all', 'identical_context', 'different_context'] as const).map((k) => (
                <tr key={k} className="border-t border-border">
                  <td className={TD}>{k.replace(/_/g, ' ')}</td><td className={TD}>{cmp[k].n}</td>
                  <td className={TD}>{cmp[k].changed_label}</td><td className={TD}>{cmp[k].unchanged_label}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>

      <details className="mt-4 border border-border rounded-lg">
        <summary className="px-3 py-2 text-sm font-medium text-text-secondary cursor-pointer">Question ids in S ({data.n_S})</summary>
        <p className="px-3 pb-3 text-xs text-text-secondary leading-6 break-words">
          {data.S.map((q, i) => <span key={q}>{i > 0 && ', '}{qLink(q)}</span>)}
        </p>
      </details>

      <details className="mt-4 border border-border rounded-lg">
        <summary className="px-3 py-2 text-sm font-medium text-text-secondary cursor-pointer">Excluded question ids ({excluded.length}) and the condition(s) that abstained</summary>
        <table className="mx-3 mb-3 text-xs">
          <thead><tr><th className={TH}>Question</th><th className={TH}>ABSTAIN in</th></tr></thead>
          <tbody>
            {excluded.map((e) => (
              <tr key={e.question_id} className="border-t border-border">
                <td className={TD}>{qLink(e.question_id)}</td>
                <td className={TD}>{e.abstain_in.length > 0 ? e.abstain_in.join(', ') : `no resolved label (${e.unresolved_in.join(', ')})`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  )
}
