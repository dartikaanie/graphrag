import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { useConsistencyItem, useDemoJob, useDemoJudges, useEvalPlan, useStartEvaluation } from '@/api/demo'
import type { DemoRecord, EvalMetric, EvalPlan, JudgeView } from '@/types/demo'
import { Collapsible, ErrorBox, LabelBadge, Spinner } from './ui'
import { cx, fmtNum, fmtUsd } from '@/lib/demoFormat'

const METRIC_TEXT: Record<EvalMetric, string> = {
  halluc: 'Halusinasi (metrik utama)',
  ansrel: 'Answer relevance',
  ctxrel: 'Context relevance',
}

function JudgeCard({ j }: { j: JudgeView }) {
  return (
    <div className="rounded-md border border-border p-3">
      <div className="flex items-center justify-between gap-2">
        <div className="text-sm font-medium text-text-primary">{j.judge_id}</div>
        <LabelBadge label={j.label} />
      </div>
      <div className="mt-0.5 truncate text-[11px] text-text-muted">{j.judge_model}</div>
      {(j.faithfulness !== null || j.citation_support !== null) && (
        <div className="mt-2 flex gap-4 text-xs">
          {j.faithfulness !== null && <span>faithfulness <b className="tabular-nums">{fmtNum(j.faithfulness, 2)}</b></span>}
          {j.citation_support !== null && <span>citation support <b className="tabular-nums">{fmtNum(j.citation_support, 2)}</b></span>}
          {j.completeness && <span>completeness <b>{j.completeness}</b></span>}
        </div>
      )}
      {j.reasoning && <p className="mt-2 text-xs leading-relaxed text-text-secondary">{j.reasoning}</p>}
      {j.claims && j.claims.length > 0 && (
        <div className="mt-2">
          <Collapsible title={<span className="text-xs">Klaim yang dinilai ({j.claims.length})</span>}>
            <ul className="space-y-1.5 text-xs">
              {j.claims.map((c, i) => (
                <li key={i} className="flex gap-2">
                  <span
                    className={cx(
                      'shrink-0 rounded px-1 font-mono text-[10px]',
                      c.verdict === 'SUPPORTED' ? 'bg-green-50 text-green-700' : c.verdict === 'CONTRADICTED' || c.verdict === 'UNSUPPORTED' ? 'bg-red-50 text-red-700' : 'bg-slate-100 text-slate-700',
                    )}
                  >
                    {c.verdict}
                    {c.severity ? ` · ${c.severity}` : ''}
                  </span>
                  <span className="text-text-secondary">{c.claim}</span>
                </li>
              ))}
            </ul>
          </Collapsible>
        </div>
      )}
      {j.raw_response && (
        <div className="mt-2">
          <Collapsible title={<span className="text-xs">Respons mentah judge</span>}>
            <pre className="max-h-64 overflow-auto whitespace-pre-wrap text-[11px] text-text-secondary">{j.raw_response}</pre>
          </Collapsible>
        </div>
      )}
    </div>
  )
}

function Results({ record }: { record: DemoRecord }) {
  const ev = record.evaluation
  const h = ev.halluc
  const judges = Object.values(h.judges)
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-4 rounded-md bg-bg p-3">
        {h.panel.n_judges > 0 && (
          <>
            <div>
              <div className="text-[11px] uppercase tracking-wide text-text-muted">Label halusinasi (panel)</div>
              <LabelBadge label={h.panel.panel_label} size="lg" />
            </div>
            <div className="text-xs text-text-secondary">
              {h.panel.n_judges} judge · {h.panel.rule}
              {!h.panel.is_thesis_panel && <div className="mt-0.5 text-amber-700">Bukan konfigurasi panel tesis (3 judge).</div>}
            </div>
          </>
        )}
        {ev.ansrel.panel.panel_label && (
          <div>
            <div className="text-[11px] uppercase tracking-wide text-text-muted">Answer relevance</div>
            <LabelBadge label={ev.ansrel.panel.panel_label} />
            <span className="ml-1 text-xs tabular-nums text-text-secondary">skor {fmtNum(ev.ansrel.panel.score ?? null, 1)}</span>
          </div>
        )}
        {ev.ctxrel.n_scored > 0 && (
          <div>
            <div className="text-[11px] uppercase tracking-wide text-text-muted">Context relevance</div>
            <span className="text-sm tabular-nums">
              rata-rata <b>{fmtNum(ev.ctxrel.mean_score, 2)}</b> ({ev.ctxrel.n_scored}/{ev.ctxrel.n_items} item)
            </span>
          </div>
        )}
      </div>
      {judges.length > 0 && (
        <div className="grid gap-3 lg:grid-cols-3">
          {judges.map((j) => (
            <JudgeCard key={j.judge_id} j={j} />
          ))}
        </div>
      )}
      {Object.keys(ev.ansrel.judges).length > 0 && (
        <div className="flex flex-wrap gap-3 text-xs">
          <span className="text-text-muted">Answer relevance per judge:</span>
          {Object.values(ev.ansrel.judges).map((j) => (
            <span key={j.judge_id} className="flex items-center gap-1">{j.judge_id} <LabelBadge label={j.label} /></span>
          ))}
        </div>
      )}
    </div>
  )
}

function ConsistencyBlock({ record }: { record: DemoRecord }) {
  const q = useConsistencyItem(record.condition, record.question.id, record.source === 'official')
  if (!q.data || q.data.rows.length < 2) return null
  const judges = ['llama', 'deepseek', 'qwen3-235b']
  return (
    <div className="rounded-md border border-border p-3">
      <div className="mb-2 flex flex-wrap items-center gap-2">
        <span className="text-sm font-medium text-text-primary">Konsistensi 3 penilaian</span>
        <span className={cx('rounded px-1.5 py-0.5 text-[11px] font-medium', q.data.stable ? 'bg-green-50 text-green-700' : 'bg-amber-50 text-amber-700')}>
          {q.data.stable ? 'label panel stabil di 3 penilaian' : 'label panel berubah antar penilaian'}
        </span>
      </div>
      <table className="w-full text-xs">
        <thead className="text-left text-text-muted">
          <tr>
            <th className="py-1">Penilaian</th>
            {judges.map((j) => <th key={j} className="py-1">{j}</th>)}
            <th className="py-1">Panel</th>
          </tr>
        </thead>
        <tbody>
          {q.data.rows.map((r) => (
            <tr key={r.penilaian} className="border-t border-border">
              <td className="py-1.5">ke-{r.penilaian}{r.penilaian === 1 ? ' (resmi)' : ''}</td>
              {judges.map((j) => <td key={j} className="py-1.5"><LabelBadge label={r.judges[j] ?? null} /></td>)}
              <td className="py-1.5"><LabelBadge label={r.panel} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function EvaluationPanel({ record }: { record: DemoRecord }) {
  const qc = useQueryClient()
  const judgesQ = useDemoJudges()
  const [sel, setSel] = useState<string[]>(['llama', 'deepseek', 'qwen3-235b'])
  const custom = !!record.custom_question
  const [metrics, setMetrics] = useState<EvalMetric[]>(custom ? (record.condition === 'A' ? ['ansrel'] : ['ansrel', 'ctxrel']) : ['halluc'])
  const [plan, setPlan] = useState<EvalPlan | null>(null)
  const [jobId, setJobId] = useState<string | null>(null)
  const planM = useEvalPlan()
  const startM = useStartEvaluation()
  const job = useDemoJob(jobId)

  const evaluated =
    Object.keys(record.evaluation.halluc.judges).length > 0 ||
    Object.keys(record.evaluation.ansrel.judges).length > 0 ||
    record.evaluation.ctxrel.n_scored > 0
  const canEvaluate = record.source === 'demo'
  const running = !!job.data && !['completed', 'failed', 'cancelled'].includes(job.data.status)

  useEffect(() => {
    if (job.data?.status === 'completed') {
      qc.invalidateQueries({ queryKey: ['demo', 'record'] })
    }
  }, [job.data?.status, qc])

  const body = { condition: record.condition, question_id: record.question.id, demo_run_id: record.demo_run_id, judges: sel, metrics }

  const toggle = <T,>(list: T[], v: T) => (list.includes(v) ? list.filter((x) => x !== v) : [...list, v])

  return (
    <div className="space-y-4">
      {evaluated ? <Results record={record} /> : <p className="text-sm text-text-muted">Record ini belum dievaluasi.</p>}
      {record.source === 'official' && <ConsistencyBlock record={record} />}

      {canEvaluate ? (
        <div className="rounded-md border border-border p-3">
          <div className="mb-2 text-sm font-medium text-text-primary">{evaluated ? 'Tambah judge / metrik' : 'Evaluasi record ini'}</div>
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <div className="mb-1 text-xs text-text-muted">Judge (pilih 1–3)</div>
              {judgesQ.data?.map((j) => {
                const done = j.judge_id in record.evaluation.halluc.judges
                return (
                  <label key={j.judge_id} className="flex items-center gap-2 py-0.5 text-sm">
                    <input type="checkbox" checked={sel.includes(j.judge_id)} onChange={() => { setSel((s) => toggle(s, j.judge_id)); setPlan(null) }} />
                    <span>{j.judge_id}</span>
                    <span className="truncate text-xs text-text-muted">{j.model}</span>
                    {done && <span className="text-[10px] text-green-700">sudah ada</span>}
                  </label>
                )
              })}
              <div className="mt-1 text-[11px] text-text-muted">1 judge: label judge · 2 judge: sepakat → label, berbeda → tidak sepakat · 3 judge: 2-dari-3 (panel tesis)</div>
            </div>
            <div>
              <div className="mb-1 text-xs text-text-muted">Metrik</div>
              {(['halluc', 'ansrel', 'ctxrel'] as EvalMetric[]).map((m) => (
                <label
                  key={m}
                  className={cx('flex items-center gap-2 py-0.5 text-sm', ((m === 'ctxrel' && record.condition === 'A') || (m === 'halluc' && custom)) && 'opacity-40')}
                  title={m === 'halluc' && custom ? 'butuh accepted answer sebagai acuan' : undefined}
                >
                  <input
                    type="checkbox"
                    disabled={m === 'halluc' || (m === 'ctxrel' && record.condition === 'A')}
                    checked={metrics.includes(m)}
                    onChange={() => { setMetrics((s) => toggle(s, m)); setPlan(null) }}
                  />
                  {METRIC_TEXT[m]}
                  {m === 'halluc' && custom && <span className="text-[10px] text-text-muted">(tidak tersedia: tanpa acuan)</span>}
                </label>
              ))}
            </div>
          </div>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={!sel.length || !metrics.length || planM.isPending || running}
              onClick={async () => setPlan(await planM.mutateAsync(body))}
              className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-hover disabled:opacity-50"
            >
              Evaluasi
            </button>
            {planM.isPending && <Spinner label="Menghitung estimasi biaya..." />}
          </div>
          {planM.error && <div className="mt-2"><ErrorBox error={planM.error} /></div>}
          {plan && !running && (
            <div className="mt-3 rounded-md border border-amber-200 bg-amber-50 p-3 text-sm">
              {plan.total_calls === 0 ? (
                <p>Semua pilihan sudah punya hasil; tidak ada panggilan baru.</p>
              ) : (
                <>
                  <p>
                    <b>{plan.total_calls} panggilan judge</b>, estimasi <b>{fmtUsd(plan.total_usd)}</b>
                  </p>
                  <ul className="mt-1 text-xs text-text-secondary">
                    {Object.entries(plan.metrics).map(([m, v]) => (
                      <li key={m}>
                        {METRIC_TEXT[m as EvalMetric]}: {v?.calls} panggilan ({v?.cached} dari cache) · {fmtUsd(v?.usd)}
                        {v?.note ? ` · ${v.note}` : ''}
                      </li>
                    ))}
                  </ul>
                  <p className="mt-1 text-[11px] text-text-muted">{plan.note}</p>
                  <div className="mt-2 flex gap-2">
                    <button
                      type="button"
                      onClick={async () => {
                        const confirm = plan.total_usd
                        setPlan(null)
                        const r = await startM.mutateAsync({ ...body, confirm_usd: confirm })
                        setJobId(r.job_id)
                      }}
                      className="rounded-md bg-primary px-3 py-1.5 text-white hover:bg-primary-hover"
                    >
                      Ya, jalankan evaluasi
                    </button>
                    <button type="button" onClick={() => setPlan(null)} className="rounded-md border border-border bg-surface px-3 py-1.5">
                      Batal
                    </button>
                  </div>
                </>
              )}
            </div>
          )}
          {startM.error && <div className="mt-2"><ErrorBox error={startM.error} /></div>}
          {running && <div className="mt-3"><Spinner label="Judge sedang menilai..." /></div>}
          {job.data?.status === 'failed' && <div className="mt-2"><ErrorBox error={job.data.error} /></div>}
        </div>
      ) : (
        !evaluated && <p className="text-xs text-text-muted">Record official dinilai oleh run panel resmi.</p>
      )}
    </div>
  )
}
