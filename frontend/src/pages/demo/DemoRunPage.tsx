import { useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useDemoConditions, useDemoJob, useDemoQuestions, useStartDemoRun } from '@/api/demo'
import { Card, ErrorBox, Spinner } from '@/components/demo/ui'
import { CONDITION_ORDER, cx } from '@/lib/demoFormat'
import { CONDITION_INFO, paramFields, type ParamField } from '@/lib/demoParams'
import type { ConditionKey } from '@/types/demo'

const STATUS_TEXT: Record<string, string> = {
  pending: 'Menunggu...',
  queued: 'Antre (menunggu run lain selesai)...',
  running: 'Berjalan: retrieval dan generasi jawaban...',
  completed: 'Selesai',
  failed: 'Gagal',
  cancelled: 'Dibatalkan',
}

type Mode = 'test' | 'custom'

function Field({ f }: { f: ParamField }) {
  return (
    <div>
      <label className="mb-0.5 block text-xs font-medium text-text-secondary">{f.label}</label>
      <div className="rounded-md border border-border bg-bg px-2.5 py-1.5 text-sm text-text-primary">{f.value}</div>
      {f.help && <p className="mt-0.5 text-[11px] leading-snug text-text-muted">{f.help}</p>}
    </div>
  )
}

function Params({ fields }: { fields: ParamField[] }) {
  const groups = useMemo(() => {
    const m = new Map<string, ParamField[]>()
    fields.forEach((f) => m.set(f.group, [...(m.get(f.group) ?? []), f]))
    return [...m.entries()]
  }, [fields])
  return (
    <div className="space-y-4">
      {groups.map(([g, fs]) => (
        <div key={g}>
          <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-text-muted">{g}</div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {fs.map((f) => (
              <Field key={f.label} f={f} />
            ))}
          </div>
        </div>
      ))}
      <p className="text-[11px] text-text-muted">Parameter dikunci sama dengan run tesis (tidak bisa diubah) agar hasil demo sebanding dengan hasil resmi.</p>
    </div>
  )
}

export function DemoRunPage() {
  const [params] = useSearchParams()
  const [condition, setCondition] = useState<ConditionKey>((params.get('condition') as ConditionKey) || 'C-Acc+Vote')
  const [mode, setMode] = useState<Mode>('test')
  const [search, setSearch] = useState('')
  const [questionId, setQuestionId] = useState<number | null>(params.get('q') ? Number(params.get('q')) : null)
  const [custom, setCustom] = useState({ title: '', body: '', tags: '' })
  const [confirming, setConfirming] = useState(false)
  const [job, setJob] = useState<{ id: string; qid: number; condition: ConditionKey; custom: boolean } | null>(null)

  const conds = useDemoConditions()
  const questions = useDemoQuestions(search)
  const start = useStartDemoRun()
  const jobQ = useDemoJob(job?.id ?? null)

  const preset = conds.data?.find((c) => c.key === condition)
  const info = CONDITION_INFO[condition]
  const selectedQ = questions.data?.find((q) => q.question_id === questionId)
  const busy = !!jobQ.data && !['completed', 'failed', 'cancelled'].includes(jobQ.data.status)
  const ready = mode === 'test' ? !!questionId : custom.title.trim().length >= 10

  const launch = async () => {
    setConfirming(false)
    const r = await start.mutateAsync(
      mode === 'test' ? { condition, question_id: questionId! } : { condition, custom: { ...custom, title: custom.title.trim() } },
    )
    setJob({ id: r.job_id, qid: r.question_id, condition, custom: mode === 'custom' })
  }

  const recordUrl = job ? `/demo/record/${encodeURIComponent(job.condition)}/${job.qid}?source=demo&run=${job.id}` : ''

  return (
    <div className="mx-auto max-w-6xl space-y-5">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Jalankan satu pertanyaan</h1>
        <p className="text-sm text-text-secondary">Pilih kondisi eksperimen, pilih atau tulis pertanyaan, lalu lihat bagaimana sistem menjawabnya.</p>
      </header>

      <Card title="1. Kondisi eksperimen">
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {CONDITION_ORDER.map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => setCondition(k)}
              className={cx(
                'rounded-lg border p-3 text-left transition',
                condition === k ? 'border-primary bg-primary-soft ring-1 ring-primary' : 'border-border hover:border-border-strong hover:bg-bg',
              )}
            >
              <div className="flex items-baseline justify-between gap-2">
                <span className={cx('font-semibold', condition === k ? 'text-primary' : 'text-text-primary')}>{k}</span>
                <span className="text-[10px] uppercase tracking-wide text-text-muted">{CONDITION_INFO[k].role}</span>
              </div>
              <div className="mt-0.5 text-xs text-text-secondary">{CONDITION_INFO[k].title}</div>
            </button>
          ))}
        </div>

        <div className="mt-4 rounded-lg border border-border p-4">
          <div className="flex flex-wrap items-baseline gap-2">
            <h3 className="text-base font-semibold text-text-primary">{condition}: {info.title}</h3>
            <span className="rounded bg-bg px-1.5 py-0.5 text-[11px] text-text-secondary">{info.role}</span>
          </div>
          <p className="mt-1 text-sm leading-relaxed text-text-secondary">{info.description}</p>
          <div className="mt-3 flex flex-wrap items-center gap-1.5 text-xs">
            {info.steps.map((s, i) => (
              <span key={s} className="flex items-center gap-1.5">
                <span className="rounded-full border border-primary-border bg-primary-soft px-2 py-0.5 text-primary">{s}</span>
                {i < info.steps.length - 1 && <span className="text-text-muted">→</span>}
              </span>
            ))}
          </div>
          {preset && (
            <div className="mt-4 border-t border-border pt-4">
              <Params fields={paramFields(preset.config)} />
            </div>
          )}
        </div>
      </Card>

      <Card title="2. Pertanyaan">
        <div className="mb-3 inline-flex rounded-md border border-border bg-bg p-1">
          {([['test', 'Dari 384 soal uji'], ['custom', 'Tulis pertanyaan sendiri']] as [Mode, string][]).map(([m, label]) => (
            <button
              key={m}
              type="button"
              onClick={() => setMode(m)}
              className={cx('rounded px-3 py-1 text-sm', mode === m ? 'bg-surface font-medium text-primary shadow-sm' : 'text-text-secondary')}
            >
              {label}
            </button>
          ))}
        </div>

        {mode === 'test' ? (
          <>
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Cari judul, tag (mis. python, uwp) atau ID pertanyaan..."
              className="mb-2 w-full rounded-md border border-border px-3 py-2 text-sm focus:border-primary focus:outline-none"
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
                  <code className="shrink-0 pt-0.5 text-xs text-text-muted">{q.question_id}</code>
                  <span className="flex-1 text-text-primary">{q.title}</span>
                  <span className="shrink-0 text-xs text-text-muted">{q.tags}</span>
                </button>
              ))}
            </div>
            <p className="mt-2 text-[11px] text-text-muted">Soal uji punya accepted answer sebagai acuan, jadi bisa dievaluasi lengkap (termasuk halusinasi) dan dibandingkan dengan run resmi.</p>
          </>
        ) : (
          <div className="space-y-3">
            <div>
              <label className="mb-1 block text-xs font-medium text-text-secondary">Judul pertanyaan *</label>
              <input
                value={custom.title}
                onChange={(e) => setCustom({ ...custom, title: e.target.value })}
                placeholder="Mis. How do I merge two pandas DataFrames on their index?"
                className="w-full rounded-md border border-border px-3 py-2 text-sm focus:border-primary focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-text-secondary">Detail pertanyaan</label>
              <textarea
                value={custom.body}
                onChange={(e) => setCustom({ ...custom, body: e.target.value })}
                rows={5}
                placeholder="Jelaskan masalahnya, kode yang dicoba, atau pesan error (opsional)."
                className="w-full rounded-md border border-border px-3 py-2 text-sm focus:border-primary focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-text-secondary">Tag</label>
              <input
                value={custom.tags}
                onChange={(e) => setCustom({ ...custom, tags: e.target.value })}
                placeholder="Mis. python, pandas"
                className="w-full rounded-md border border-border px-3 py-2 text-sm focus:border-primary focus:outline-none"
              />
            </div>
            <p className="rounded-md bg-amber-50 px-3 py-2 text-[12px] text-amber-800">
              Pertanyaan sendiri tidak punya accepted answer sebagai acuan. Judge halusinasi (berbasis acuan) tidak bisa dijalankan; evaluasi yang tersedia:
              answer relevance dan context relevance. Pertanyaan sebaiknya berbahasa Inggris, sesuai korpus Stack Overflow.
            </p>
          </div>
        )}
      </Card>

      <Card title="3. Jalankan">
        {!ready ? (
          <p className="text-sm text-text-muted">{mode === 'test' ? 'Pilih pertanyaan terlebih dahulu.' : 'Tulis judul pertanyaan (minimal 10 karakter).'}</p>
        ) : (
          <div className="space-y-3">
            <p className="text-sm">
              <b>{condition}</b> untuk {mode === 'test' ? <>soal <code>{questionId}</code>{selectedQ && <>: “{selectedQ.title}”</>}</> : <>“{custom.title.trim()}”</>}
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
                <p>Ini memanggil <b>gpt-4o-mini satu kali</b> (± 2.000 token, perkiraan &lt; $0.001). Lanjutkan?</p>
                <div className="mt-2 flex gap-2">
                  <button type="button" onClick={launch} className="rounded-md bg-primary px-3 py-1.5 text-white hover:bg-primary-hover">Ya, jalankan</button>
                  <button type="button" onClick={() => setConfirming(false)} className="rounded-md border border-border bg-surface px-3 py-1.5">Batal</button>
                </div>
              </div>
            )}
            {start.error && <ErrorBox error={start.error} />}
            {jobQ.data && job && (
              <div className="rounded-md border border-border p-3 text-sm">
                <div className="flex items-center gap-2">
                  {busy ? <Spinner label={STATUS_TEXT[jobQ.data.status]} /> : <b>{STATUS_TEXT[jobQ.data.status]}</b>}
                  <span className="text-xs text-text-muted">run {jobQ.data.run_id}</span>
                </div>
                {jobQ.data.status === 'completed' && (
                  <div className="mt-2 flex flex-wrap items-center gap-3">
                    {jobQ.data.summary?.duration_sec != null && <span className="text-text-secondary">durasi {String(jobQ.data.summary.duration_sec)} s</span>}
                    <Link to={recordUrl} className="rounded-md bg-primary px-3 py-1.5 font-medium text-white hover:bg-primary-hover">Lihat detail record →</Link>
                    <Link
                      to={`/demo/compare?q=${job.qid}&refs=${encodeURIComponent(
                        job.custom ? `${job.condition}|demo|${job.id}` : `${job.condition}|demo|${job.id},${job.condition}|official|`,
                      )}`}
                      className="text-primary hover:underline"
                    >
                      bandingkan dengan run lain
                    </Link>
                  </div>
                )}
                {jobQ.data.error && <div className="mt-2"><ErrorBox error={jobQ.data.error} /></div>}
              </div>
            )}
          </div>
        )}
      </Card>
    </div>
  )
}
