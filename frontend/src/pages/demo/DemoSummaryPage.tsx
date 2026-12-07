import { Link } from 'react-router-dom'
import { useDemoConditions } from '@/api/demo'
import { Card, ErrorBox, Spinner, Stat } from '@/components/demo/ui'
import { fmtNum, fmtPct } from '@/lib/demoFormat'

const MECHANISM: Record<string, string> = {
  A: 'Pertanyaan langsung ke LLM.',
  'B-vec': 'Top-5 jawaban KG terdekat (FAISS) → prompt grounded.',
  'B-Acc': 'Pool 10 FAISS → rerank (1−α)·sim + α·accepted → top-5.',
  'C-Acc': 'Anchor → traversal graf 1/2-hop + semantic expansion → skor (1−α)·sim + α·trust (accepted biner) → top-5.',
  'C-Acc+Vote': 'Seperti C-Acc, trust = 0.7·accepted + 0.3·log-vote.',
}

export function DemoSummaryPage() {
  const { data, isLoading, error } = useDemoConditions()
  const best = data ? Math.min(...data.map((c) => c.summary.hr_pct ?? Infinity)) : null

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-text-primary">Ringkasan kondisi</h1>
          <p className="text-sm text-text-secondary">
            Run official n = 384, panel 3 judge (panel-v2, judge-v2.3). HR = H / (N − A − U), FR = (H + A) / (N − U).
          </p>
        </div>
        <div className="flex gap-2">
          <Link to="/demo/run" className="rounded-md bg-primary px-3 py-1.5 text-sm font-medium text-white hover:bg-primary-hover">
            Jalankan satu pertanyaan
          </Link>
          <Link to="/demo/compare" className="rounded-md border border-border bg-surface px-3 py-1.5 text-sm hover:bg-bg">
            Bandingkan kondisi
          </Link>
        </div>
      </header>

      {isLoading && <Spinner label="Memuat ringkasan..." />}
      {error && <ErrorBox error={error} />}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {data?.map((c) => {
          const s = c.summary
          const isBest = s.hr_pct !== null && s.hr_pct === best
          return (
            <Link
              key={c.key}
              to={`/demo/records?condition=${encodeURIComponent(c.key)}`}
              className={`group rounded-lg border bg-surface p-4 transition hover:border-primary ${isBest ? 'border-primary' : 'border-border'}`}
            >
              <div className="flex items-baseline justify-between">
                <div className="text-base font-semibold text-text-primary">{c.label}</div>
                <code className="text-[10px] text-text-muted">{c.config_hash}</code>
              </div>
              <p className="mt-1 min-h-[3rem] text-xs text-text-secondary">{MECHANISM[c.key]}</p>
              <div className="mt-3 border-t border-border pt-3">
                <Stat label="Hallucination rate (HR)" value={fmtPct(s.hr_pct)} hint={`H ${s.H} / (N ${s.n} − A ${s.A} − U ${s.U})`} strong />
              </div>
              <div className="mt-3 grid grid-cols-2 gap-3">
                <Stat label="FR (ABSTAIN = gagal)" value={fmtPct(s.fr_pct)} />
                <Stat label="ABSTAIN" value={fmtPct(s.abstain_pct)} />
                <Stat label="Sitasi valid" value={fmtPct(s.citation_valid_pct)} />
                <Stat label="Latensi total" value={fmtNum(s.mean_total_latency_sec, 2, ' s')} hint={s.mean_retrieval_latency_sec != null ? `retrieval ${fmtNum(s.mean_retrieval_latency_sec, 2, ' s')}` : undefined} />
              </div>
              <div className="mt-3 text-xs text-primary opacity-0 transition group-hover:opacity-100">Lihat 384 record →</div>
            </Link>
          )
        })}
      </div>

      <Card title="Cara membaca">
        <ul className="list-disc space-y-1 pl-5 text-sm text-text-secondary">
          <li><b>H</b>: label panel HALUSINASI_PENUH atau HALUSINASI_SEBAGIAN. <b>A</b>: ABSTAIN (model menyatakan konteks tidak cukup). <b>U</b>: panel tidak sepakat.</li>
          <li>Label panel = mayoritas 2 dari 3 judge (Llama-3.3-70B, DeepSeek-V3.2, Qwen3-235B).</li>
          <li>Klik kartu untuk melihat setiap record: pertanyaan, konteks per tahap beserta bobotnya, prompt, jawaban, dan hasil evaluasi.</li>
        </ul>
      </Card>
    </div>
  )
}
