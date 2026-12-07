import { useState, type MouseEvent } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useDeleteHistory, useHistory, usePanelEvaluation, usePanelHallucination } from '@/api/hooks'
import { Pagination } from '@/components/Pagination'
import { Badge } from '@/components/Badge'
import { fmtPanelRate } from '@/components/PanelEvaluationSection'
import { fmtDuration, fmtNf2ExclAbstain, isCAcc, isCV2 } from '@/lib/format'
import type { HistoryItem } from '@/types/history'

const PAGE_SIZE = 20

const STATUS_TONE: Record<string, 'success' | 'danger' | 'warning' | 'neutral'> = {
  success: 'success',
  failed: 'danger',
  no_results: 'danger',
  no_valid_records: 'danger',
  cancelled: 'warning',
  interrupted: 'warning',
}

function fmtTimestamp(iso: string): string {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

export function HistoryPage() {
  const [searchParams] = useSearchParams()
  const [page, setPage] = useState(1)
  // Pre-filter from ?condition=X (e.g. the "View in History" link after a
  // judge run completes) -- still overridable via the dropdown below.
  const [condition, setCondition] = useState<string | undefined>(searchParams.get('condition') ?? undefined)
  const [selected, setSelected] = useState<Set<string>>(new Set())
  // Default: every run ever made (superseded included, dev/diagnostic shown); "Run resmi" narrows to the official n=384 runs.
  const [officialOnly, setOfficialOnly] = useState(false)
  const [showArchive, setShowArchive] = useState(false)
  const [showDev, setShowDev] = useState(true)
  const navigate = useNavigate()
  const { data, isLoading, isError } = useHistory(condition, page, PAGE_SIZE, true, showArchive, showDev, officialOnly)
  const deleteHistory = useDeleteHistory()
  const { data: panelHall } = usePanelHallucination()
  const { data: panelEval } = usePanelEvaluation((data?.items ?? []).map((i) => i.history_id))
  const faithRuns = panelEval?.metrics.find((m) => m.metric === 'faithfulness')?.runs
  const faithOf = (id: string) => faithRuns?.[id]?.panel?.faithfulness_micro ?? null
  // Best value per column among the rows on this page (ties all highlighted; needs >=2 comparable rows).
  const metrics: Record<string, { get: (i: HistoryItem) => number | null | undefined; better: 'max' | 'min' }> = {
    sim: { get: (i) => i.cosine_similarity_mean, better: 'max' },
    nf2: { get: (i) => i.pct_with_valid_citation, better: 'max' },
    nf2x: { get: (i) => (i.nf2_excl_abstain?.status === 'ok' ? i.nf2_excl_abstain.pct : null), better: 'max' },
    hall: { get: (i) => panelHall?.runs?.[i.history_id]?.hall_rate_excl_abstain, better: 'min' },
    faith: { get: (i) => faithOf(i.history_id), better: 'max' },
    dur: { get: (i) => (i.status === 'success' ? i.duration_sec : null), better: 'min' },
  }
  const bestOf = (key: string): number | null => {
    const m = metrics[key]
    const vals = (data?.items ?? []).map(m.get).filter((v): v is number => v != null)
    if (vals.length < 2) return null
    return m.better === 'max' ? Math.max(...vals) : Math.min(...vals)
  }
  const best = Object.fromEntries(Object.keys(metrics).map((k) => [k, bestOf(k)]))
  const isBest = (key: string, item: HistoryItem) => {
    const v = metrics[key].get(item)
    return v != null && best[key] != null && v === best[key]
  }
  const bestCls = (key: string, item: HistoryItem) => (isBest(key, item) ? 'bg-success/10 font-semibold text-success' : '')
  const star = (key: string, item: HistoryItem) => (isBest(key, item) ? ' ★' : '')

  const handleDelete = (e: MouseEvent, id: string) => {
    e.stopPropagation()
    if (!window.confirm('Delete this run from History? This removes the run_history.jsonl entry only -- the underlying results file on disk is kept.')) return
    setSelected((prev) => {
      const next = new Set(prev)
      next.delete(id)
      return next
    })
    deleteHistory.mutate(id)
  }

  const toggle = (id: string) => {
    setSelected((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-lg font-semibold text-text-primary">History</h1>
        {selected.size >= 2 && (
          <button
            onClick={() => navigate(`/history/compare?ids=${Array.from(selected).join(',')}`)}
            className="px-3 py-1.5 text-sm bg-primary text-white rounded-md hover:bg-primary-hover"
          >
            Compare ({selected.size})
          </button>
        )}
      </div>

      <div className="flex items-center gap-3 mb-4">
        <select
          className="px-2.5 py-1.5 text-sm border border-border-strong rounded-md bg-surface text-text-primary"
          value={condition ?? ''}
          onChange={(e) => {
            setCondition(e.target.value || undefined)
            setPage(1)
          }}
        >
          <option value="">All conditions</option>
          <option value="A">A</option>
          <option value="B">B</option>
          <option value="C">C</option>
          <option value="D">D</option>
        </select>
        <span className="text-xs text-text-muted">Select 2 or more runs to compare (any conditions/mix, no limit).</span>
        <label className="flex items-center gap-1.5 text-xs text-text-secondary ml-auto">
          <input
            type="checkbox"
            checked={officialOnly}
            onChange={(e) => { setOfficialOnly(e.target.checked); setPage(1) }}
          />
          <span title="Hanya lima run resmi n=384: A, B-vec, B-Acc, C-Acc, C-Acc+Vote">Run resmi</span>
        </label>
        <label className="flex items-center gap-1.5 text-xs text-text-secondary">
          <input
            type="checkbox"
            checked={showArchive}
            onChange={(e) => { setShowArchive(e.target.checked); setPage(1) }}
          />
          Show archive
        </label>
        <label className="flex items-center gap-1.5 text-xs text-text-secondary">
          <input
            type="checkbox"
            checked={showDev}
            onChange={(e) => { setShowDev(e.target.checked); setPage(1) }}
          />
          Show dev/diagnostic runs
        </label>
      </div>

      {isError && <div className="text-sm text-danger mb-4">Failed to load history.</div>}

      <div className="overflow-x-auto border border-border rounded-lg">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-bg border-b border-border-strong">
              <th className="w-8 px-3 py-2.5" />
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">Timestamp</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">Condition</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">N</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">Model</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">Avg Similarity</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">NF2%</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5" title="Valid-citation answers / (N − ABSTAIN by 3-judge panel)">NF2 excl. ABSTAIN</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5" title="3-judge panel, excl. ABSTAIN. Lowest on this page is highlighted.">Halluc.%</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5" title="3-judge panel, claim-level (micro). Highest on this page is highlighted.">Faithful.%</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">Duration</th>
              <th className="text-left font-medium text-text-secondary px-3 py-2.5">Status</th>
              <th className="w-8 px-3 py-2.5" />
            </tr>
          </thead>
          <tbody>
            {!isLoading && data?.items.length === 0 && (
              <tr>
                <td colSpan={12} className="px-3 py-8 text-center text-text-muted">
                  {showArchive ? 'No runs yet.' : 'No official runs yet. Pre-official runs are in the archive (toggle above).'}
                </td>
              </tr>
            )}
            {data?.items.map((item: HistoryItem) => (
              <tr key={item.history_id} className="border-b border-border last:border-b-0 hover:bg-bg">
                <td className="px-3 py-2.5">
                  <input type="checkbox" checked={selected.has(item.history_id)} onChange={() => toggle(item.history_id)} />
                </td>
                <td className="px-3 py-2.5 cursor-pointer" onClick={() => navigate(`/history/${item.history_id}`)}>
                  {fmtTimestamp(item.run_started_at)}
                </td>
                <td className="px-3 py-2.5 cursor-pointer" onClick={() => navigate(`/history/${item.history_id}`)}>
                  {item.condition}
                  {isCAcc(item.condition, item.binary_trust, item.vote_trust) && (
                    <span
                      className="ml-1 px-1.5 py-0.5 text-xs rounded bg-white border border-warning/40 text-warning"
                      title="Main C cell (Amendment 20): C-Acc = accepted 1 else 0; C-Acc+Vote = 0.7*accepted + 0.3*log-normalised upvotes. No author reputation."
                    >
                      {item.variant ?? 'C-Acc'}
                    </span>
                  )}
                  {item.condition === 'B' && item.variant && (
                    <span
                      className="ml-1 px-1.5 py-0.5 text-xs rounded bg-white border border-border-strong text-text-secondary"
                      title="B-vec = FAISS top-5; B-Acc = pool 10 reranked with accepted (1/0); B-Acc+Vote = reranked with 0.7*accepted + 0.3*vote (exploratory)"
                    >
                      {item.variant}
                    </span>
                  )}
                  {!isCAcc(item.condition, item.binary_trust, item.vote_trust) && isCV2(item.condition, item.c_retrieval_version) && (
                    <span className="ml-1 px-1.5 py-0.5 text-xs rounded bg-primary-soft border border-primary-border text-primary">{item.reference_label ?? '(v2)'}</span>
                  )}
                  {item.is_dev && (
                    <span className="ml-2 px-1.5 py-0.5 text-xs rounded bg-white border border-warning/40 text-warning">dev</span>
                  )}
                  {item.archived && (
                    <span className="ml-2 px-1.5 py-0.5 text-xs rounded bg-white border border-border-strong text-text-muted">archived</span>
                  )}
                </td>
                <td className="px-3 py-2.5 cursor-pointer" onClick={() => navigate(`/history/${item.history_id}`)}>
                  {item.n_processed}/{item.n_sample_target}
                </td>
                <td className="px-3 py-2.5 cursor-pointer" onClick={() => navigate(`/history/${item.history_id}`)}>
                  {item.provider}/{item.model}
                </td>
                <td className={`px-3 py-2.5 cursor-pointer ${bestCls('sim', item)}`} onClick={() => navigate(`/history/${item.history_id}`)}>
                  {item.cosine_similarity_mean != null ? item.cosine_similarity_mean.toFixed(4) : '—'}{star('sim', item)}
                </td>
                <td className={`px-3 py-2.5 cursor-pointer ${bestCls('nf2', item)}`} onClick={() => navigate(`/history/${item.history_id}`)}>
                  {item.pct_with_valid_citation != null ? `${item.pct_with_valid_citation.toFixed(1)}%` : '—'}{star('nf2', item)}
                </td>
                <td className={`px-3 py-2.5 cursor-pointer whitespace-nowrap ${bestCls('nf2x', item)}`} onClick={() => navigate(`/history/${item.history_id}`)}>
                  {fmtNf2ExclAbstain(item.nf2_excl_abstain)}{star('nf2x', item)}
                </td>
                <td className={`px-3 py-2.5 cursor-pointer ${bestCls('hall', item)}`} onClick={() => navigate(`/history/${item.history_id}`)}>
                  {fmtPanelRate(panelHall?.runs?.[item.history_id]?.hall_rate_excl_abstain)}{star('hall', item)}
                </td>
                <td
                  className={`px-3 py-2.5 cursor-pointer ${bestCls('faith', item)}`}
                  onClick={() => navigate(`/history/${item.history_id}`)}
                >
                  {fmtPanelRate(faithOf(item.history_id))}{star('faith', item)}
                </td>
                <td className={`px-3 py-2.5 cursor-pointer ${bestCls('dur', item)}`} onClick={() => navigate(`/history/${item.history_id}`)}>
                  {fmtDuration(item.duration_sec)}{star('dur', item)}
                </td>
                <td className="px-3 py-2.5 cursor-pointer" onClick={() => navigate(`/history/${item.history_id}`)}>
                  <Badge tone={STATUS_TONE[item.status] ?? 'neutral'}>{item.status}</Badge>
                </td>
                <td className="px-3 py-2.5">
                  {!item.archived && <button
                    onClick={(e) => handleDelete(e, item.history_id)}
                    disabled={deleteHistory.isPending}
                    title="Delete this run from History"
                    className="text-text-muted hover:text-danger disabled:opacity-50"
                  >
                    ✕
                  </button>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {data && data.meta.total_pages > 1 && (
        <Pagination page={page} totalPages={data.meta.total_pages} onChange={setPage} />
      )}
    </div>
  )
}
