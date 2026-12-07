import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useDemoCompare, useDemoQuestions } from '@/api/demo'
import { AnswerText, Card, Chip, ErrorBox, LabelBadge, SafeHtml, Spinner } from '@/components/demo/ui'
import { fmtNum } from '@/lib/demoFormat'

export function DemoComparePage() {
  const [params, setParams] = useSearchParams()
  const qid = params.get('q') ? Number(params.get('q')) : null
  const [search, setSearch] = useState('')
  const questions = useDemoQuestions(search)
  const { data, isLoading, error } = useDemoCompare(qid)

  return (
    <div className="space-y-5">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Bandingkan kondisi</h1>
        <p className="text-sm text-text-secondary">Satu pertanyaan, lima kondisi official, berdampingan.</p>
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
            <div className="font-medium text-text-primary">{data.question.title}</div>
            <div className="max-h-48 overflow-auto"><SafeHtml html={data.question.body_html} /></div>
          </div>
        )}
      </Card>

      {isLoading && <Spinner label="Memuat..." />}
      {error && <ErrorBox error={error} />}

      {data && (
        <div className="grid gap-3 xl:grid-cols-5">
          {data.conditions.map((c) => (
            <div key={c.condition} className="flex flex-col rounded-lg border border-border bg-surface">
              <div className="border-b border-border p-3">
                <div className="flex items-center justify-between">
                  <span className="font-semibold">{c.condition}</span>
                  <LabelBadge label={c.halluc_panel.panel_label} />
                </div>
                <div className="mt-1 flex flex-wrap gap-1 text-[10px] text-text-muted">
                  {Object.entries(c.halluc_judges).map(([j, l]) => (
                    <span key={j}>{j}: {l}</span>
                  ))}
                </div>
              </div>
              <div className="flex flex-wrap gap-1 border-b border-border p-3">
                {c.context_groups.length === 0 && <span className="text-xs text-text-muted">tanpa konteks</span>}
                {c.context_groups.map((g) => (
                  <Chip key={g.stage}>{g.label}: {g.items.length}</Chip>
                ))}
                {c.ansrel_panel.panel_label && <Chip>ansrel {c.ansrel_panel.panel_label}</Chip>}
                {c.ctxrel_mean !== null && <Chip>ctxrel {fmtNum(c.ctxrel_mean, 2)}</Chip>}
                <Chip>{fmtNum(c.metrics.total_latency_sec, 1, ' s')}</Chip>
              </div>
              <div className="max-h-[28rem] flex-1 overflow-auto p-3">
                <AnswerText text={c.answer} validIds={c.citations.valid_cited_source_ids} />
              </div>
              <Link
                to={`/demo/record/${encodeURIComponent(c.condition)}/${data.question_id}?source=official`}
                className="border-t border-border p-2 text-center text-xs text-primary hover:bg-bg"
              >
                Detail mekanisme →
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
