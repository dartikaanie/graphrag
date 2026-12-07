import { useState, type ReactNode } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useDemoCompare, useDemoQuestions, useQuestionRecords } from '@/api/demo'
import { Card, ErrorBox, LabelBadge, Spinner } from '@/components/demo/ui'
import { CONDITION_COLOR, CONDITION_ORDER, cx, fmtNum } from '@/lib/demoFormat'
import type { CompareColumn, QuestionRecordRef } from '@/types/demo'

const JUDGES = ['llama', 'deepseek', 'qwen3-235b'] as const

interface Row {
  label: string
  hint?: string
  value?: (c: CompareColumn) => number | null | undefined   // drives "best" highlighting
  better?: 'higher' | 'lower'
  show: (c: CompareColumn) => ReactNode
}

const pctOf = (n: number, d: number) => (d ? (n / d) * 100 : null)

const EVAL_ROWS: Row[] = [
  { label: 'Label halusinasi (panel)', hint: 'mayoritas judge; 1 judge = label judge', show: (c) => <LabelBadge label={c.halluc_panel.panel_label} /> },
  { label: 'Jumlah judge', show: (c) => (c.halluc_panel.n_judges ? `${c.halluc_panel.n_judges}${c.halluc_panel.is_thesis_panel ? ' (panel tesis)' : ''}` : '—') },
  ...JUDGES.map<Row>((j) => ({ label: `Label ${j}`, show: (c) => (c.halluc_judges[j] ? <LabelBadge label={c.halluc_judges[j]} /> : '—') })),
  ...JUDGES.map<Row>((j) => ({
    label: `Faithfulness ${j}`, hint: 'proporsi klaim jawaban yang didukung konteks', better: 'higher',
    value: (c) => c.faithfulness[j], show: (c) => fmtNum(c.faithfulness[j], 2),
  })),
  ...JUDGES.map<Row>((j) => ({
    label: `Citation support ${j}`, hint: 'proporsi klaim bersitasi yang didukung sumbernya', better: 'higher',
    value: (c) => c.citation_support[j], show: (c) => fmtNum(c.citation_support[j], 2),
  })),
  { label: 'Answer relevance (panel)', show: (c) => (c.ansrel_panel.panel_label ? <LabelBadge label={c.ansrel_panel.panel_label} /> : '—') },
  { label: 'Answer relevance (skor)', better: 'higher', value: (c) => c.ansrel_panel.score, show: (c) => fmtNum(c.ansrel_panel.score ?? null, 2) },
  { label: 'Context relevance (rata-rata)', better: 'higher', value: (c) => c.ctxrel_mean, show: (c) => fmtNum(c.ctxrel_mean, 3) },
  {
    label: 'Konteks RELEVANT', better: 'higher', value: (c) => (c.ctxrel_n_scored ? pctOf(c.ctxrel_labels.RELEVANT, c.ctxrel_n_scored) : null),
    show: (c) => (c.ctxrel_n_scored ? `${c.ctxrel_labels.RELEVANT}/${c.ctxrel_n_scored} (PARTIAL ${c.ctxrel_labels.PARTIAL}, IRRELEVANT ${c.ctxrel_labels.IRRELEVANT})` : '—'),
  },
]

const METRIC_ROWS: Row[] = [
  { label: 'Sitasi valid', show: (c) => (c.condition === 'A' ? '—' : c.citations.has_valid_citation ? 'ya' : 'tidak') },
  { label: 'Sumber dikutip (valid / semua)', show: (c) => (c.condition === 'A' ? '—' : `${(c.citations.valid_cited_source_ids ?? []).length} / ${(c.citations.cited_source_ids ?? []).length}`) },
  { label: 'Item konteks', show: (c) => c.n_context_items },
  {
    label: 'Konteks vs baseline', hint: 'item sama · baru · hilang',
    show: (c) => (!c.diff ? 'baseline' : c.diff.ctx_identical_order ? 'identik' : `${c.diff.ctx_shared} · ${c.diff.ctx_new} · ${c.diff.ctx_dropped}`),
  },
  { label: 'Cosine vs ground truth', better: 'higher', value: (c) => c.metrics.cosine_similarity, show: (c) => fmtNum(c.metrics.cosine_similarity, 3) },
  { label: 'Latensi retrieval', better: 'lower', value: (c) => c.metrics.retrieval_latency_sec, show: (c) => fmtNum(c.metrics.retrieval_latency_sec, 2, ' s') },
  { label: 'Latensi generasi', better: 'lower', value: (c) => c.metrics.generation_latency_sec, show: (c) => fmtNum(c.metrics.generation_latency_sec, 2, ' s') },
  { label: 'Latensi total', better: 'lower', value: (c) => c.metrics.total_latency_sec, show: (c) => fmtNum(c.metrics.total_latency_sec, 2, ' s') },
  { label: 'Token prompt', value: (c) => c.metrics.prompt_tokens, show: (c) => c.metrics.prompt_tokens ?? '—' },
  { label: 'Token jawaban', value: (c) => c.metrics.completion_tokens, show: (c) => c.metrics.completion_tokens ?? '—' },
  { label: 'Model / finish', show: (c) => `${c.metrics.response_model ?? '—'} · ${c.metrics.finish_reason ?? '—'}` },
  { label: 'Waktu jawab', show: (c) => c.metrics.answered_at?.slice(0, 19).replace('T', ' ') ?? '—' },
]

function MetricTable({ rows, cols, qid }: { rows: Row[]; cols: CompareColumn[]; qid: number }) {
  return (
    <div className="overflow-x-auto rounded-lg border border-border">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border-strong bg-bg">
            <th className="px-4 py-2.5 text-left font-medium text-text-secondary">Metrik</th>
            {cols.map((c) => (
              <th key={c.ref} className={cx('px-4 py-2.5 text-left font-medium', !c.diff ? 'text-primary' : 'text-text-secondary')}>
                <span className="flex items-center gap-1.5">
                  <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[c.condition] }} />
                  {c.condition}
                  {!c.diff && <span className="rounded bg-primary-soft px-1 text-[10px]">baseline</span>}
                </span>
                <Link
                  to={`/demo/record/${encodeURIComponent(c.condition)}/${qid}?source=${c.source}${c.demo_run_id ? `&run=${c.demo_run_id}` : ''}`}
                  className="text-xs font-normal text-text-muted hover:text-primary hover:underline"
                >
                  {c.source === 'official' ? 'run official' : `run ${c.demo_run_id}`}
                </Link>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const vals = row.value ? cols.map((c) => row.value!(c)) : []
            const nums = vals.filter((v): v is number => typeof v === 'number')
            const best = row.better && nums.length > 1 ? (row.better === 'higher' ? Math.max(...nums) : Math.min(...nums)) : null
            return (
              <tr key={row.label} className="border-b border-border last:border-b-0">
                <td className="px-4 py-2.5 text-text-secondary">
                  {row.label}
                  {row.hint && <div className="text-[11px] text-text-muted">{row.hint}</div>}
                </td>
                {cols.map((c, i) => (
                  <td key={c.ref} className={cx('px-4 py-2.5 tabular-nums', best !== null && vals[i] === best ? 'bg-success/10 font-semibold text-success' : 'text-text-primary')}>
                    {row.show(c)}
                  </td>
                ))}
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

const TABS = [['eval', 'Evaluasi'], ['metrics', 'Metrik']] as const

export function DemoComparePage() {
  const [params, setParams] = useSearchParams()
  const qid = params.get('q') ? Number(params.get('q')) : null
  const refs = (params.get('refs') || '').split(',').filter(Boolean)
  const [tab, setTab] = useState<(typeof TABS)[number][0]>('eval')
  const [search, setSearch] = useState('')
  const questions = useDemoQuestions(search)
  const available = useQuestionRecords(qid)
  const { data, isLoading, isFetching, error } = useDemoCompare(qid, refs)

  const shown = refs.length ? refs : (data?.columns.map((c) => c.ref) ?? [])
  const setRefs = (next: string[]) => {
    const p = new URLSearchParams(params)
    if (next.length) p.set('refs', next.join(','))
    else p.delete('refs')
    setParams(p)
  }
  const toggle = (ref: string) => setRefs(shown.includes(ref) ? shown.filter((r) => r !== ref) : [...shown, ref])
  const makeBaseline = (ref: string) => setRefs([ref, ...shown.filter((r) => r !== ref)])

  return (
    <div className="space-y-5">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Bandingkan run</h1>
        <p className="text-sm text-text-secondary">
          Hasil evaluasi dan metrik beberapa run untuk pertanyaan yang sama. Kolom pertama adalah baseline; nilai terbaik per baris disorot hijau.
        </p>
      </header>

      <Card title="Pertanyaan">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Cari judul / tag / ID soal uji..."
          className="mb-2 w-full rounded-md border border-border px-3 py-1.5 text-sm focus:border-primary focus:outline-none"
        />
        {search && (
          <div className="max-h-56 overflow-y-auto rounded-md border border-border">
            {questions.data?.slice(0, 100).map((q) => (
              <button
                key={q.question_id}
                type="button"
                onClick={() => { setParams({ q: String(q.question_id) }); setSearch('') }}
                className="flex w-full gap-3 border-b border-border px-3 py-1.5 text-left text-sm last:border-b-0 hover:bg-bg"
              >
                <code className="text-xs text-text-muted">{q.question_id}</code>
                <span>{q.title}</span>
              </button>
            ))}
          </div>
        )}
        {data?.question && (
          <div className="mt-1 text-sm font-medium text-text-primary">
            <code className="mr-2 text-xs text-text-muted">{data.question_id}</code>
            {data.question.title}
          </div>
        )}
        {!qid && <p className="text-sm text-text-muted">Cari dan pilih pertanyaan, atau pilih run dari menu History.</p>}
      </Card>

      {qid && (
        <Card title="Run yang dibandingkan">
          <div className="grid gap-3 md:grid-cols-5">
            {CONDITION_ORDER.map((k) => {
              const rows = (available.data ?? []).filter((r) => r.condition === k)
              return (
                <div key={k}>
                  <div className="mb-1 flex items-center gap-1.5 text-xs font-semibold text-text-primary">
                    <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[k] }} />
                    {k}
                  </div>
                  {rows.length === 0 && <div className="text-[11px] text-text-muted">—</div>}
                  {rows.map((r: QuestionRecordRef) => (
                    <div key={r.ref} className="flex items-center gap-1.5 py-0.5 text-xs">
                      <input type="checkbox" checked={shown.includes(r.ref)} onChange={() => toggle(r.ref)} />
                      <span className={cx(shown[0] === r.ref && 'font-semibold text-primary')}>{r.source === 'official' ? 'official' : `run ${r.demo_run_id}`}</span>
                      {shown.includes(r.ref) && shown[0] !== r.ref && (
                        <button type="button" onClick={() => makeBaseline(r.ref)} className="text-[10px] text-primary hover:underline">baseline</button>
                      )}
                    </div>
                  ))}
                </div>
              )
            })}
          </div>
        </Card>
      )}

      {isLoading && <Spinner label="Memuat..." />}
      {error && <ErrorBox error={error} />}

      {data && qid && (
        <div className={cx(isFetching && 'opacity-60')}>
          <div className="mb-3 flex gap-1 border-b border-border">
            {TABS.map(([k, label]) => (
              <button
                key={k}
                type="button"
                onClick={() => setTab(k)}
                className={cx('-mb-px border-b-2 px-3 py-2 text-sm', tab === k ? 'border-primary font-medium text-primary' : 'border-transparent text-text-secondary hover:text-text-primary')}
              >
                {label}
              </button>
            ))}
          </div>
          <MetricTable rows={tab === 'eval' ? EVAL_ROWS : METRIC_ROWS} cols={data.columns} qid={qid} />
        </div>
      )}
    </div>
  )
}
