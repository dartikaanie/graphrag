import { Link, useParams, useSearchParams } from 'react-router-dom'
import { useDemoRecord } from '@/api/demo'
import { ContextSection } from '@/components/demo/ContextSection'
import { EvaluationPanel } from '@/components/demo/EvaluationPanel'
import { AnswerText, Card, Chip, Collapsible, ErrorBox, SafeHtml, Spinner, Stat } from '@/components/demo/ui'
import type { Source } from '@/types/demo'
import { CONDITION_ORDER, fmtNum } from '@/lib/demoFormat'

const ROLE_TEXT: Record<string, string> = { system: 'System', user: 'User', assistant: 'Assistant' }

export function DemoRecordPage() {
  const { condition = '', questionId = '' } = useParams()
  const [params] = useSearchParams()
  const source = (params.get('source') as Source) || 'official'
  const run = params.get('run') || undefined
  const { data: r, isLoading, error } = useDemoRecord(condition, Number(questionId), source, run)

  if (isLoading) return <Spinner label="Memuat record..." />
  if (error) return <ErrorBox error={error} />
  if (!r) return null

  const m = r.metrics
  const selfRef = `${r.condition}|${source}|${source === 'demo' ? (r.demo_run_id ?? '') : ''}`
  const officialRefs = r.custom_question ? [] : CONDITION_ORDER.map((k) => `${k}|official|`).filter((x) => x !== selfRef)
  const compareLink = `/demo/compare?q=${questionId}&refs=${encodeURIComponent([selfRef, ...officialRefs].join(','))}`
  const otherSource = source === 'official' || r.custom_question ? null : `/demo/record/${encodeURIComponent(condition)}/${questionId}?source=official`

  return (
    <div className="space-y-5">
      <header className="space-y-2">
        <div className="text-xs text-text-muted">
          <Link to="/demo/results" className="hover:underline">Hasil</Link> /{' '}
          <Link to={`/demo/records?condition=${encodeURIComponent(condition)}&source=${source}`} className="hover:underline">{condition}</Link> / {questionId}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-semibold text-text-primary">{r.condition_label}</h1>
          <Chip tone={source === 'official' ? 'blue' : 'amber'}>{source === 'official' ? 'run official' : `run demo ${r.demo_run_id}`}</Chip>
          {r.custom_question && <Chip tone="amber">pertanyaan sendiri</Chip>}
          {otherSource && <Link to={otherSource} className="text-sm text-primary hover:underline">lihat record official soal ini</Link>}
          <Link to={compareLink} className="text-sm text-primary hover:underline">bandingkan run ini dengan yang lain</Link>
        </div>
        <p className="text-sm text-text-secondary">{r.description}</p>
      </header>

      <Card title="1. Pertanyaan" right={<span className="text-xs text-text-muted">{r.question.tags} · {r.question.n_tokens} token</span>}>
        <div className="mb-2 text-base font-medium text-text-primary">{r.question.title}</div>
        <SafeHtml html={r.question.body_html} />
        {r.custom_question ? (
          <p className="mt-3 text-xs text-text-muted">Pertanyaan ditulis pengguna: tidak ada accepted answer sebagai acuan.</p>
        ) : (
          <div className="mt-3">
            <Collapsible title="Accepted answer (ground truth, hanya untuk judge, tidak diberikan ke LLM)">
              <SafeHtml html={r.question.ground_truth_html} />
            </Collapsible>
          </div>
        )}
      </Card>

      <Card title="2. Konteks retrieval">
        <ContextSection record={r} />
      </Card>

      <Card title="3. Prompt ke LLM" right={<span className="text-xs text-text-muted">{r.prompt_messages.length} pesan · {m.prompt_tokens ?? '—'} token</span>}>
        <div className="space-y-2">
          {r.prompt_messages.map((msg, i) => (
            <Collapsible
              key={i}
              defaultOpen={i === r.prompt_messages.length - 1}
              title={<span>{ROLE_TEXT[msg.role] ?? msg.role} <span className="text-xs font-normal text-text-muted">({msg.content.length} karakter)</span></span>}
            >
              <pre className="max-h-96 overflow-auto whitespace-pre-wrap text-xs text-text-secondary">{msg.content}</pre>
            </Collapsible>
          ))}
        </div>
      </Card>

      <Card title="4. Jawaban LLM" right={<span className="text-xs text-text-muted">{m.response_model} · finish {m.finish_reason}</span>}>
        <AnswerText text={r.answer} validIds={r.citations.valid_cited_source_ids} />
        {r.condition !== 'A' && (
          <div className="mt-3 flex flex-wrap gap-2 text-xs">
            <Chip tone={r.citations.has_valid_citation ? 'green' : 'slate'}>sitasi valid: {r.citations.has_valid_citation ? 'ya' : 'tidak'}</Chip>
            <Chip>dikutip: {(r.citations.cited_source_ids ?? []).join(', ') || '—'}</Chip>
            <Chip>valid: {(r.citations.valid_cited_source_ids ?? []).join(', ') || '—'}</Chip>
          </div>
        )}
      </Card>

      <Card title="5. Evaluasi">
        <EvaluationPanel record={r} />
      </Card>

      <Card title="6. Metrik pendukung">
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4 xl:grid-cols-7">
          <Stat label="Latensi retrieval" value={fmtNum(m.retrieval_latency_sec, 2, ' s')} />
          <Stat label="Latensi generasi" value={fmtNum(m.generation_latency_sec, 2, ' s')} />
          <Stat label="Latensi total" value={fmtNum(m.total_latency_sec, 2, ' s')} />
          <Stat label="Token prompt" value={m.prompt_tokens ?? '—'} />
          <Stat label="Token jawaban" value={m.completion_tokens ?? '—'} />
          <Stat label="Cosine vs ground truth" value={fmtNum(m.cosine_similarity, 3)} />
          <Stat label="Waktu jawab" value={<span className="text-xs">{m.answered_at?.slice(0, 19).replace('T', ' ') ?? '—'}</span>} />
        </div>
        <div className="mt-3">
          <Collapsible title="Konfigurasi run">
            <pre className="overflow-auto text-xs text-text-secondary">{JSON.stringify(r.config, null, 2)}</pre>
            <div className="mt-1 text-[11px] text-text-muted">file: {r.file}</div>
          </Collapsible>
        </div>
      </Card>
    </div>
  )
}
