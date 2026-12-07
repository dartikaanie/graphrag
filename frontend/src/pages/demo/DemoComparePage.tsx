import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useDemoCompare, useDemoQuestions, useQuestionRecords } from '@/api/demo'
import { AnswerText, Card, Chip, ErrorBox, LabelBadge, SafeHtml, Spinner } from '@/components/demo/ui'
import { CONDITION_ORDER, cx, fmtNum } from '@/lib/demoFormat'
import type { CompareColumn, QuestionRecordRef } from '@/types/demo'

function refLabel(r: { condition: string; source: string; demo_run_id: string | null }) {
  return r.source === 'official' ? `${r.condition} · official` : `${r.condition} · demo ${r.demo_run_id}`
}

function recordLink(c: CompareColumn, qid: number) {
  return `/demo/record/${encodeURIComponent(c.condition)}/${qid}?source=${c.source}${c.demo_run_id ? `&run=${c.demo_run_id}` : ''}`
}

function DiffChips({ c }: { c: CompareColumn }) {
  if (!c.diff) return <Chip tone="blue">baseline</Chip>
  const d = c.diff
  return (
    <div className="flex flex-wrap gap-1">
      <Chip tone={d.same_label ? 'green' : 'amber'}>{d.same_label ? 'label sama' : 'label berbeda'}</Chip>
      {d.ctx_identical_order ? (
        <Chip tone="green">konteks identik</Chip>
      ) : (
        <Chip tone="amber" title="dibanding konteks baseline (answer_id + teks)">
          konteks: {d.ctx_shared} sama · {d.ctx_new} baru · {d.ctx_dropped} hilang
        </Chip>
      )}
      {d.same_answer && <Chip tone="green">jawaban identik</Chip>}
      {d.latency_delta_sec !== null && (
        <Chip>latensi {d.latency_delta_sec >= 0 ? '+' : ''}{fmtNum(d.latency_delta_sec, 2, ' s')}</Chip>
      )}
    </div>
  )
}

function Column({ c, qid, onBaseline, onRemove }: { c: CompareColumn; qid: number; onBaseline: () => void; onRemove: () => void }) {
  const items = c.context_groups.flatMap((g) => g.items.map((it) => ({ ...it, group: g.label })))
  return (
    <div className={cx('flex min-w-[18rem] flex-col rounded-lg border bg-surface', c.diff ? 'border-border' : 'border-primary')}>
      <div className="space-y-2 border-b border-border p-3">
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="font-semibold text-text-primary">{c.condition}</div>
            <div className="text-[11px] text-text-muted">{c.source === 'official' ? 'run official' : `run demo ${c.demo_run_id}`}</div>
          </div>
          <LabelBadge label={c.halluc_panel.panel_label} />
        </div>
        <DiffChips c={c} />
        <div className="flex flex-wrap gap-x-2 text-[10px] text-text-muted">
          {Object.entries(c.halluc_judges).map(([j, l]) => (
            <span key={j}>{j}: {l}{c.faithfulness[j] != null ? ` (f ${fmtNum(c.faithfulness[j], 2)})` : ''}</span>
          ))}
          {Object.keys(c.halluc_judges).length === 0 && <span>belum dievaluasi</span>}
        </div>
        <div className="flex gap-2 text-[11px]">
          {c.diff && <button type="button" onClick={onBaseline} className="text-primary hover:underline">jadikan baseline</button>}
          <button type="button" onClick={onRemove} className="text-text-muted hover:text-red-600">hapus</button>
        </div>
      </div>

      <div className="border-b border-border p-3">
        <div className="mb-1 text-[11px] uppercase tracking-wide text-text-muted">Konteks ({items.length})</div>
        {items.length === 0 && <div className="text-xs text-text-muted">tanpa konteks</div>}
        <ol className="space-y-1">
          {items.map((it, i) => (
            <li key={`${it.answer_id}-${i}`} className="flex items-center gap-1.5 text-[11px]">
              <span className="w-4 text-right text-text-muted">{it.rank}</span>
              <span
                className={cx(
                  'rounded px-1 font-mono',
                  !c.diff ? 'bg-bg' : c.ctx_in_baseline[i] ? 'bg-green-50 text-green-700' : 'bg-amber-50 text-amber-700',
                )}
                title={c.diff ? (c.ctx_in_baseline[i] ? 'juga ada di baseline' : 'tidak ada di baseline') : undefined}
              >
                SO-{it.question_id}/A{it.answer_id}
              </span>
              <span className="truncate text-text-muted">{it.group}</span>
              {it.final_score != null && <span className="ml-auto tabular-nums text-text-muted">{fmtNum(it.final_score, 3)}</span>}
            </li>
          ))}
        </ol>
      </div>

      <div className="flex flex-wrap gap-1 border-b border-border p-3">
        {c.condition !== 'A' && <Chip tone={c.citations.has_valid_citation ? 'green' : 'slate'}>sitasi valid: {c.citations.has_valid_citation ? 'ya' : 'tidak'}</Chip>}
        {c.ansrel_panel.panel_label && <Chip>ansrel {c.ansrel_panel.panel_label}</Chip>}
        {c.ctxrel_mean !== null && <Chip>ctxrel {fmtNum(c.ctxrel_mean, 2)}</Chip>}
        <Chip>total {fmtNum(c.metrics.total_latency_sec, 2, ' s')}</Chip>
      </div>

      <div className="max-h-[28rem] flex-1 overflow-auto p-3">
        <AnswerText text={c.answer} validIds={c.citations.valid_cited_source_ids} />
      </div>
      <Link to={recordLink(c, qid)} className="border-t border-border p-2 text-center text-xs text-primary hover:bg-bg">
        Detail mekanisme →
      </Link>
    </div>
  )
}

export function DemoComparePage() {
  const [params, setParams] = useSearchParams()
  const qid = params.get('q') ? Number(params.get('q')) : null
  const refs = (params.get('refs') || '').split(',').filter(Boolean)
  const [search, setSearch] = useState('')
  const questions = useDemoQuestions(search)
  const available = useQuestionRecords(qid)
  const { data, isLoading, isFetching, error } = useDemoCompare(qid, refs)

  // what is shown: the explicit selection, else the server default (the five official records)
  const shown = refs.length ? refs : (data?.columns.map((c) => c.ref) ?? [])
  const setRefs = (next: string[]) => {
    const p = new URLSearchParams(params)
    if (next.length) p.set('refs', next.join(','))
    else p.delete('refs')
    setParams(p)
  }
  const toggle = (ref: string) => setRefs(shown.includes(ref) ? shown.filter((r) => r !== ref) : [...shown, ref])
  const makeBaseline = (ref: string) => setRefs([ref, ...shown.filter((r) => r !== ref)])

  const byCondition = CONDITION_ORDER.map((k) => ({ k, rows: (available.data ?? []).filter((r) => r.condition === k) }))

  return (
    <div className="space-y-5">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Bandingkan run</h1>
        <p className="text-sm text-text-secondary">
          Pilih satu record sebagai <b>baseline</b>, lalu bandingkan dengan record lain untuk pertanyaan yang sama: kondisi lain, run official, atau
          run demo lain. Konteks hijau = juga dipakai baseline, kuning = berbeda.
        </p>
      </header>

      <Card title="Pertanyaan">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Cari judul / tag / ID..."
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
          <div className="mt-2">
            <div className="font-medium text-text-primary">
              <code className="mr-2 text-xs text-text-muted">{data.question_id}</code>
              {data.question.title}
            </div>
            <div className="max-h-40 overflow-auto"><SafeHtml html={data.question.body_html} /></div>
          </div>
        )}
        {!qid && <p className="text-sm text-text-muted">Cari dan pilih pertanyaan.</p>}
      </Card>

      {qid && (
        <Card
          title="Record yang dibandingkan"
          right={<span className="text-xs text-text-muted">baseline: {data ? refLabel(data.columns[0]) : '—'}</span>}
        >
          <div className="grid gap-3 md:grid-cols-5">
            {byCondition.map(({ k, rows }) => (
              <div key={k}>
                <div className="mb-1 text-xs font-semibold text-text-primary">{k}</div>
                {rows.length === 0 && <div className="text-[11px] text-text-muted">—</div>}
                {rows.map((r: QuestionRecordRef) => (
                  <label key={r.ref} className="flex items-center gap-1.5 py-0.5 text-xs">
                    <input type="checkbox" checked={shown.includes(r.ref)} onChange={() => toggle(r.ref)} />
                    <span className={cx(shown[0] === r.ref && 'font-semibold text-primary')}>
                      {r.source === 'official' ? 'official' : `demo ${r.demo_run_id}`}
                    </span>
                    {r.source === 'demo' && <span className="text-[10px] text-text-muted">{r.finished_at?.slice(5, 16).replace('T', ' ')}</span>}
                  </label>
                ))}
              </div>
            ))}
          </div>
          <div className="mt-2 text-[11px] text-text-muted">
            Record pertama yang dipilih menjadi baseline; gunakan “jadikan baseline” di kolom untuk menggantinya. Run demo baru untuk pertanyaan ini
            dibuat dari menu <Link to={`/demo/run?q=${qid}`} className="text-primary hover:underline">Jalankan</Link>.
          </div>
        </Card>
      )}

      {isLoading && <Spinner label="Memuat..." />}
      {error && <ErrorBox error={error} />}

      {data && qid && (
        <div className={cx('flex gap-3 overflow-x-auto pb-2', isFetching && 'opacity-60')}>
          {data.columns.map((c) => (
            <Column key={c.ref} c={c} qid={qid} onBaseline={() => makeBaseline(c.ref)} onRemove={() => toggle(c.ref)} />
          ))}
        </div>
      )}
    </div>
  )
}
