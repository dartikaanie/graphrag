import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useDemoConditions, useDemoJob, useDemoQuestions, useStartDemoRun } from '@/api/demo'
import { Card, Chip, ErrorBox, Spinner } from '@/components/demo/ui'
import { CONDITION_ORDER, cx } from '@/lib/demoFormat'
import type { ConditionKey } from '@/types/demo'

const STATUS_TEXT: Record<string, string> = {
  pending: 'Menunggu...',
  queued: 'Antre (menunggu run lain selesai)...',
  running: 'Berjalan: retrieval + generasi LLM...',
  completed: 'Selesai',
  failed: 'Gagal',
  cancelled: 'Dibatalkan',
}

export function DemoRunPage() {
  const [params] = useSearchParams()
  const [condition, setCondition] = useState<ConditionKey>((params.get('condition') as ConditionKey) || 'C-Acc+Vote')
  const [search, setSearch] = useState('')
  const [questionId, setQuestionId] = useState<number | null>(params.get('q') ? Number(params.get('q')) : null)
  const [confirming, setConfirming] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)

  const conds = useDemoConditions()
  const questions = useDemoQuestions(search)
  const start = useStartDemoRun()
  const job = useDemoJob(jobId)

  const preset = conds.data?.find((c) => c.key === condition)
  const selectedQ = questions.data?.find((q) => q.question_id === questionId)
  const busy = !!job.data && !['completed', 'failed', 'cancelled'].includes(job.data.status)

  const launch = async () => {
    if (!questionId) return
    setConfirming(false)
    const r = await start.mutateAsync({ condition, question_id: questionId })
    setJobId(r.job_id)
  }

  return (
    <div className="space-y-5">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Jalankan satu pertanyaan</h1>
        <p className="text-sm text-text-secondary">
          Memakai konfigurasi beku run tesis (config_hash sama dengan run official). Hanya 384 pertanyaan uji yang bisa dipilih.
        </p>
      </header>

      <Card title="1. Pilih kondisi">
        <div className="flex flex-wrap gap-2">
          {CONDITION_ORDER.map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => setCondition(k)}
              className={cx(
                'rounded-md border px-3 py-1.5 text-sm',
                condition === k ? 'border-primary bg-primary-soft font-medium text-primary' : 'border-border hover:bg-bg',
              )}
            >
              {k}
            </button>
          ))}
        </div>
        {preset && (
          <div className="mt-3 space-y-2">
            <p className="text-sm text-text-secondary">{preset.description}</p>
            <div className="flex flex-wrap gap-1.5">
              <Chip tone="blue">config_hash {preset.config_hash}</Chip>
              {Object.entries(preset.config)
                .filter(([k]) => !['provider', 'condition', 'provenance_version', 'n_sample', 'seed', 'oversample_pool'].includes(k))
                .map(([k, v]) => (
                  <Chip key={k}>
                    {k}: {typeof v === 'object' ? JSON.stringify(v) : String(v)}
                  </Chip>
                ))}
            </div>
          </div>
        )}
      </Card>

      <Card title="2. Pilih pertanyaan" right={<span className="text-xs text-text-muted">{questions.data?.length ?? 0} pertanyaan</span>}>
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Cari judul, tag (mis. python, uwp) atau ID..."
          className="mb-3 w-full rounded-md border border-border px-3 py-1.5 text-sm focus:border-primary focus:outline-none"
        />
        <div className="max-h-72 overflow-y-auto rounded-md border border-border">
          {questions.data?.slice(0, 200).map((q) => (
            <button
              key={q.question_id}
              type="button"
              onClick={() => setQuestionId(q.question_id)}
              className={cx(
                'flex w-full items-start gap-3 border-b border-border px-3 py-2 text-left text-sm last:border-b-0',
                questionId === q.question_id ? 'bg-primary-soft' : 'hover:bg-bg',
              )}
            >
              <code className="shrink-0 text-xs text-text-muted">{q.question_id}</code>
              <span className="flex-1 text-text-primary">{q.title}</span>
              <span className="shrink-0 text-xs text-text-muted">{q.tags}</span>
            </button>
          ))}
        </div>
      </Card>

      <Card title="3. Jalankan">
        {!questionId ? (
          <p className="text-sm text-text-muted">Pilih pertanyaan terlebih dahulu.</p>
        ) : (
          <div className="space-y-3">
            <p className="text-sm">
              <b>{condition}</b> untuk pertanyaan <code>{questionId}</code>
              {selectedQ && <>: “{selectedQ.title}”</>}
            </p>
            {!confirming ? (
              <button
                type="button"
                disabled={busy || start.isPending}
                onClick={() => setConfirming(true)}
                className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-hover disabled:opacity-50"
              >
                Jalankan
              </button>
            ) : (
              <div className="rounded-md border border-amber-200 bg-amber-50 p-3 text-sm">
                <p>
                  Ini memanggil <b>gpt-4o-mini satu kali</b> (± 2.000 token prompt, perkiraan &lt; $0.001). Lanjutkan?
                </p>
                <div className="mt-2 flex gap-2">
                  <button type="button" onClick={launch} className="rounded-md bg-primary px-3 py-1.5 text-white hover:bg-primary-hover">
                    Ya, jalankan
                  </button>
                  <button type="button" onClick={() => setConfirming(false)} className="rounded-md border border-border bg-surface px-3 py-1.5">
                    Batal
                  </button>
                </div>
              </div>
            )}
            {start.error && <ErrorBox error={start.error} />}
            {job.data && (
              <div className="rounded-md border border-border p-3 text-sm">
                <div className="flex items-center gap-2">
                  {busy ? <Spinner label={STATUS_TEXT[job.data.status]} /> : <b>{STATUS_TEXT[job.data.status]}</b>}
                  <span className="text-xs text-text-muted">job {job.data.run_id}</span>
                </div>
                {job.data.status === 'completed' && (
                  <div className="mt-2 flex flex-wrap items-center gap-3">
                    {job.data.summary?.duration_sec != null && (
                      <span className="text-text-secondary">durasi {String(job.data.summary.duration_sec)} s</span>
                    )}
                    <Link
                      to={`/demo/record/${encodeURIComponent(condition)}/${questionId}?source=demo&run=${job.data.run_id}`}
                      className="rounded-md bg-primary px-3 py-1.5 font-medium text-white hover:bg-primary-hover"
                    >
                      Lihat detail record →
                    </Link>
                    <Link
                      to={`/demo/record/${encodeURIComponent(condition)}/${questionId}?source=official`}
                      className="text-primary hover:underline"
                    >
                      bandingkan dengan record official
                    </Link>
                    <Link
                      to={`/demo/compare?q=${questionId}&refs=${encodeURIComponent(`${condition}|demo|${job.data.run_id},${condition}|official|`)}`}
                      className="text-primary hover:underline"
                    >
                      bandingkan dengan run lain
                    </Link>
                  </div>
                )}
                {job.data.error && <div className="mt-2"><ErrorBox error={job.data.error} /></div>}
              </div>
            )}
          </div>
        )}
      </Card>
    </div>
  )
}
