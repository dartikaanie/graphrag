import { useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useDemoRecords } from '@/api/demo'
import { ErrorBox, LabelBadge, Spinner } from '@/components/demo/ui'
import { CONDITION_ORDER, cx, fmtNum } from '@/lib/demoFormat'
import type { Source } from '@/types/demo'

export function DemoRecordsPage() {
  const [params, setParams] = useSearchParams()
  const condition = params.get('condition') || 'C-Acc+Vote'
  const source = (params.get('source') as Source) || 'official'
  const [filter, setFilter] = useState('')
  const [label, setLabel] = useState('')
  const [stage, setStage] = useState('')
  const { data, isLoading, error } = useDemoRecords(condition, source)

  const rows = useMemo(() => {
    const f = filter.toLowerCase()
    return (data ?? []).filter(
      (r) =>
        (!f || r.title?.toLowerCase().includes(f) || r.tags?.toLowerCase().includes(f) || String(r.question_id).includes(f)) &&
        (!label || (label === 'none' ? !r.panel_label : r.panel_label === label)) &&
        (!stage ||
          (stage === 'hop1only' ? (r.stages ?? []).length > 0 && (r.stages ?? []).every((s) => s === 'hop1') : (r.stages ?? []).includes(stage))),
    )
  }, [data, filter, label, stage])

  const set = (k: string, v: string) => {
    const p = new URLSearchParams(params)
    p.set(k, v)
    setParams(p)
  }

  return (
    <div className="space-y-4">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Record</h1>
        <p className="text-sm text-text-secondary">Klik baris untuk melihat detail mekanisme dan evaluasinya.</p>
      </header>

      <div className="flex flex-wrap items-center gap-3">
        <div className="flex gap-1 rounded-md border border-border bg-surface p-1">
          {CONDITION_ORDER.map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => set('condition', k)}
              className={cx('rounded px-2.5 py-1 text-sm', condition === k ? 'bg-primary-soft font-medium text-primary' : 'hover:bg-bg')}
            >
              {k}
            </button>
          ))}
        </div>
        <div className="flex gap-1 rounded-md border border-border bg-surface p-1">
          {(['official', 'demo'] as Source[]).map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => set('source', s)}
              className={cx('rounded px-2.5 py-1 text-sm', source === s ? 'bg-primary-soft font-medium text-primary' : 'hover:bg-bg')}
            >
              {s === 'official' ? 'Run official (n=384)' : 'Run demo'}
            </button>
          ))}
        </div>
        <input
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Cari judul / tag / ID"
          className="w-56 rounded-md border border-border px-3 py-1.5 text-sm focus:border-primary focus:outline-none"
        />
        <select value={label} onChange={(e) => setLabel(e.target.value)} className="rounded-md border border-border px-2 py-1.5 text-sm">
          <option value="">Semua label</option>
          <option value="FAKTUAL">FAKTUAL</option>
          <option value="HALUSINASI_SEBAGIAN">HALUSINASI SEBAGIAN</option>
          <option value="HALUSINASI_PENUH">HALUSINASI PENUH</option>
          <option value="ABSTAIN">ABSTAIN</option>
          <option value="UNRESOLVED">TIDAK SEPAKAT</option>
          <option value="none">Belum dievaluasi</option>
        </select>
        {condition.startsWith('C') && (
          <select value={stage} onChange={(e) => setStage(e.target.value)} className="rounded-md border border-border px-2 py-1.5 text-sm">
            <option value="">Semua konteks</option>
            <option value="hop2">Memakai 2-hop</option>
            <option value="expansion">Memakai semantic expansion</option>
            <option value="hop1only">Hanya 1-hop</option>
          </select>
        )}
        <span className="text-xs text-text-muted">{rows.length} record</span>
      </div>

      {isLoading && <Spinner label="Memuat record..." />}
      {error && <ErrorBox error={error} />}
      {data && data.length === 0 && (
        <div className="rounded-md border border-dashed border-border p-6 text-center text-sm text-text-muted">
          Belum ada record demo untuk {condition}. <Link to={`/demo/run?condition=${encodeURIComponent(condition)}`} className="text-primary hover:underline">Jalankan satu pertanyaan →</Link>
        </div>
      )}

      {rows.length > 0 && (
        <div className="overflow-hidden rounded-lg border border-border bg-surface">
          <table className="w-full text-sm">
            <thead className="bg-bg text-left text-xs uppercase tracking-wide text-text-muted">
              <tr>
                <th className="px-3 py-2">Question ID</th>
                <th className="px-3 py-2">Judul</th>
                <th className="px-3 py-2">Label halusinasi (panel)</th>
                <th className="px-3 py-2">Sitasi valid</th>
                <th className="px-3 py-2 text-right">Konteks</th>
                {condition.startsWith('C') && <th className="px-3 py-2">Tahap</th>}
                <th className="px-3 py-2 text-right">Latensi</th>
                {source === 'demo' && <th className="px-3 py-2">Waktu</th>}
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => {
                const to = `/demo/record/${encodeURIComponent(r.condition)}/${r.question_id}?source=${r.source}${r.demo_run_id ? `&run=${r.demo_run_id}` : ''}`
                return (
                  <tr key={`${r.question_id}-${r.demo_run_id ?? ''}`} className="border-t border-border hover:bg-bg">
                    <td className="px-3 py-2">
                      <Link to={to} className="font-mono text-primary hover:underline">{r.question_id}</Link>
                    </td>
                    <td className="px-3 py-2">
                      <Link to={to} className="text-text-primary hover:text-primary">{r.title}</Link>
                      {r.custom_question && <span className="ml-2 rounded bg-amber-50 px-1.5 py-0.5 text-[10px] text-amber-700">pertanyaan sendiri</span>}
                      <div className="text-xs text-text-muted">{r.tags}</div>
                    </td>
                    <td className="px-3 py-2">{r.custom_question && !r.panel_label ? <span className="text-xs text-text-muted">tanpa acuan</span> : <LabelBadge label={r.panel_label} />}</td>
                    <td className="px-3 py-2">{r.condition === 'A' ? '—' : r.has_valid_citation ? 'ya' : 'tidak'}</td>
                    <td className="px-3 py-2 text-right tabular-nums">{r.n_context_items}</td>
                    {condition.startsWith('C') && (
                      <td className="px-3 py-2">
                        <span className="flex flex-wrap gap-1">
                          {(r.stages ?? []).map((s) => (
                            <span key={s} className={`rounded px-1.5 py-0.5 text-[10px] ${s === 'hop2' ? 'bg-indigo-50 text-indigo-700' : s === 'expansion' ? 'bg-amber-50 text-amber-700' : 'bg-blue-50 text-blue-700'}`}>
                              {s === 'hop1' ? '1-hop' : s === 'hop2' ? '2-hop' : s === 'expansion' ? 'expansion' : s}
                            </span>
                          ))}
                        </span>
                      </td>
                    )}
                    <td className="px-3 py-2 text-right tabular-nums">{fmtNum(r.total_latency_sec, 2, ' s')}</td>
                    {source === 'demo' && <td className="px-3 py-2 text-xs text-text-muted">{r.finished_at?.slice(0, 19).replace('T', ' ')}</td>}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
