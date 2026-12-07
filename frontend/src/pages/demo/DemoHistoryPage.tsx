import { useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { apiGet } from '@/api/client'
import { ErrorBox, LabelBadge, Spinner } from '@/components/demo/ui'
import { CONDITION_COLOR, CONDITION_ORDER, cx, fmtNum } from '@/lib/demoFormat'
import type { RecordRow } from '@/types/demo'

export function DemoHistoryPage() {
  const navigate = useNavigate()
  const { data, isLoading, error } = useQuery({ queryKey: ['demo', 'history'], queryFn: () => apiGet<RecordRow[]>('/api/demo/history') })
  const [cond, setCond] = useState('')
  const [filter, setFilter] = useState('')
  const [picked, setPicked] = useState<string[]>([])

  const rows = useMemo(() => {
    const f = filter.toLowerCase()
    return (data ?? []).filter((r) => (!cond || r.condition === cond) && (!f || r.title?.toLowerCase().includes(f) || String(r.question_id).includes(f)))
  }, [data, cond, filter])

  const refOf = (r: RecordRow) => `${r.condition}|demo|${r.demo_run_id}`
  const pickedRows = (data ?? []).filter((r) => picked.includes(refOf(r)))
  const sameQuestion = pickedRows.length > 0 && pickedRows.every((r) => r.question_id === pickedRows[0].question_id)

  return (
    <div className="space-y-4">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">History</h1>
        <p className="text-sm text-text-secondary">Semua run yang pernah dijalankan dari menu Jalankan, terbaru di atas. Centang beberapa run dengan pertanyaan yang sama untuk dibandingkan.</p>
      </header>

      <div className="flex flex-wrap items-center gap-3">
        <select value={cond} onChange={(e) => setCond(e.target.value)} className="rounded-md border border-border px-2 py-1.5 text-sm">
          <option value="">Semua kondisi</option>
          {CONDITION_ORDER.map((k) => <option key={k} value={k}>{k}</option>)}
        </select>
        <input value={filter} onChange={(e) => setFilter(e.target.value)} placeholder="Cari judul / ID pertanyaan" className="w-64 rounded-md border border-border px-3 py-1.5 text-sm focus:border-primary focus:outline-none" />
        <span className="text-xs text-text-muted">{rows.length} run</span>
        <button
          type="button"
          disabled={picked.length < 1 || !sameQuestion}
          title={!sameQuestion && picked.length ? 'run yang dipilih harus untuk pertanyaan yang sama' : undefined}
          onClick={() => navigate(`/demo/compare?q=${pickedRows[0].question_id}&refs=${encodeURIComponent(picked.join(','))}`)}
          className="ml-auto rounded-md bg-primary px-3 py-1.5 text-sm font-medium text-white hover:bg-primary-hover disabled:opacity-40"
        >
          Bandingkan ({picked.length})
        </button>
      </div>
      {picked.length > 0 && !sameQuestion && <p className="text-xs text-amber-700">Run yang dipilih berasal dari pertanyaan berbeda; perbandingan hanya untuk satu pertanyaan.</p>}

      {isLoading && <Spinner label="Memuat history..." />}
      {error && <ErrorBox error={error} />}
      {data && data.length === 0 && (
        <div className="rounded-md border border-dashed border-border p-6 text-center text-sm text-text-muted">
          Belum ada run. <Link to="/demo/run" className="text-primary hover:underline">Jalankan satu pertanyaan →</Link>
        </div>
      )}

      {rows.length > 0 && (
        <div className="overflow-hidden rounded-lg border border-border bg-surface">
          <table className="w-full text-sm">
            <thead className="bg-bg text-left text-xs uppercase tracking-wide text-text-muted">
              <tr>
                <th className="w-8 px-3 py-2" />
                <th className="px-3 py-2">Waktu</th>
                <th className="px-3 py-2">Run ID</th>
                <th className="px-3 py-2">Kondisi</th>
                <th className="px-3 py-2">Pertanyaan</th>
                <th className="px-3 py-2">Label halusinasi</th>
                <th className="px-3 py-2">Sitasi valid</th>
                <th className="px-3 py-2 text-right">Latensi</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => {
                const ref = refOf(r)
                const to = `/demo/record/${encodeURIComponent(r.condition)}/${r.question_id}?source=demo&run=${r.demo_run_id}`
                return (
                  <tr key={ref} className={cx('border-t border-border hover:bg-bg', picked.includes(ref) && 'bg-primary-soft')}>
                    <td className="px-3 py-2">
                      <input type="checkbox" checked={picked.includes(ref)} onChange={() => setPicked((p) => (p.includes(ref) ? p.filter((x) => x !== ref) : [...p, ref]))} />
                    </td>
                    <td className="whitespace-nowrap px-3 py-2 text-xs text-text-muted">{r.finished_at?.slice(0, 19).replace('T', ' ')}</td>
                    <td className="px-3 py-2"><Link to={to} className="font-mono text-xs text-primary hover:underline">{r.demo_run_id}</Link></td>
                    <td className="px-3 py-2">
                      <span className="flex items-center gap-1.5 whitespace-nowrap">
                        <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[r.condition] }} />
                        {r.condition}
                      </span>
                    </td>
                    <td className="px-3 py-2">
                      <Link to={to} className="text-text-primary hover:text-primary">{r.title}</Link>
                      <div className="text-xs text-text-muted">
                        {r.custom_question ? <span className="text-amber-700">pertanyaan sendiri</span> : <>soal uji {r.question_id}</>}
                      </div>
                    </td>
                    <td className="px-3 py-2">{r.custom_question && !r.panel_label ? <span className="text-xs text-text-muted">tanpa acuan</span> : <LabelBadge label={r.panel_label} />}</td>
                    <td className="px-3 py-2">{r.condition === 'A' ? '—' : r.has_valid_citation ? 'ya' : 'tidak'}</td>
                    <td className="px-3 py-2 text-right tabular-nums">{fmtNum(r.total_latency_sec, 2, ' s')}</td>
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
