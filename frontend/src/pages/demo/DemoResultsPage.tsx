import type { ReactNode } from 'react'
import { useConsistency, useDemoConditions } from '@/api/demo'
import { RangeChart, RepeatLegend } from '@/components/demo/RangeChart'
import { BarChart, ConditionLegend } from '@/components/demo/BarChart'
import { Card, ErrorBox, Spinner } from '@/components/demo/ui'
import { CONDITION_COLOR, fmtNum, fmtPct } from '@/lib/demoFormat'
import { CONDITION_INFO } from '@/lib/demoParams'
import type { ConditionSummary, DemoCondition } from '@/types/demo'

type Getter = (s: ConditionSummary) => number | null | undefined

function ChartCard({ title, sub, children }: { title: string; sub: string; children: ReactNode }) {
  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <div className="text-sm font-semibold text-text-primary">{title}</div>
      <div className="mb-3 text-[11px] text-text-muted">{sub}</div>
      {children}
    </div>
  )
}

const GLOSSARY: [string, string][] = [
  ['HR', 'Hallucination rate (metrik utama) = H / (N − A − U). Proporsi jawaban berhalusinasi di antara jawaban yang tidak abstain. Makin rendah makin baik.'],
  ['FR', 'Failure rate = (H + A) / (N − U). ABSTAIN dihitung sebagai kegagalan menjawab. Makin rendah makin baik.'],
  ['N', 'Jumlah pertanyaan uji (384).'],
  ['H', 'Jawaban berlabel panel HALUSINASI_PENUH atau HALUSINASI_SEBAGIAN.'],
  ['A / ABSTAIN', 'Model menyatakan konteks tidak cukup untuk menjawab (hanya mungkin pada kondisi dengan retrieval).'],
  ['U', 'Unresolved: panel judge tidak mencapai keputusan (0 pada semua run resmi).'],
  ['Panel', 'Tiga judge LLM (Llama-3.3-70B, DeepSeek-V3.2, Qwen3-235B, prompt judge-v2.3); label akhir = mayoritas 2 dari 3.'],
  ['Ansrel', 'Answer relevance: seberapa jawaban menjawab pertanyaan. Skor panel MENJAWAB = 1, SEBAGIAN = 0,5, TIDAK = 0; dirata-rata per jawaban.'],
  ['Ctxrel', 'Context relevance: relevansi setiap item konteks yang diambil. RELEVANT = 1, PARTIAL = 0,5, IRRELEVANT = 0; dirata-rata per item.'],
  ['≥1 relevan', 'Persentase pertanyaan yang minimal satu item konteksnya berlabel RELEVANT.'],
  ['Sitasi valid', 'Jawaban yang mengutip minimal satu sumber [SO-id] yang benar-benar ada di konteks.'],
  ['Latensi', 'Rata-rata detik per pertanyaan. Retrieval = sampai konteks siap; total = sampai jawaban LLM selesai.'],
  ['Token prompt', 'Rata-rata token input ke gpt-4o-mini (pertanyaan + konteks + instruksi).'],
  ['Penilaian ke-1/2/3', 'Panel judge yang sama dijalankan tiga kali pada jawaban yang sama. Ke-1 = hasil resmi; ke-2 dan ke-3 = pengulangan untuk mengukur konsistensi.'],
  ['Rata-rata 3 penilaian', 'Rata-rata aritmetika HR penilaian ke-1, ke-2 dan ke-3.'],
  ['κ Fleiss', 'Kesepakatan label per item antar tiga penilaian (4 kelas: FAKTUAL, SEBAGIAN, PENUH, ABSTAIN), dikoreksi untuk kebetulan.'],
  ['α', 'Bobot trust pada skor peringkat (1 − α)·similarity + α·trust; 0,25 untuk B-Acc dan C.'],
]

export function DemoResultsPage() {
  const { data, isLoading, error } = useDemoConditions()
  const cons = useConsistency()
  const consOf = (key: string, unit = 'panel') => cons.data?.conditions.find((c) => c.key === key)?.units[unit]

  const bars = (get: Getter, detail?: (c: DemoCondition) => string) =>
    (data ?? []).map((c) => ({ key: c.key, value: get(c.summary) ?? null, detail: detail?.(c) }))

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Hasil eksperimen uji</h1>
        <p className="text-sm text-text-secondary">
          Run resmi n = 384 pertanyaan uji per kondisi, dinilai panel 3 judge. Penilaian diulang tiga kali pada jawaban yang sama: grafik utama memakai
          penilaian ke-1 (resmi); rata-rata tiga penilaian ditampilkan berdampingan dan dirinci di bagian Konsistensi penilaian.
        </p>
      </header>

      {isLoading && <Spinner label="Memuat hasil..." />}
      {error && <ErrorBox error={error} />}

      {data && (
        <>
          <div className="grid gap-3 md:grid-cols-5">
            {data.map((c) => (
              <div key={c.key} className="rounded-lg border border-border bg-surface p-3">
                <div className="flex items-baseline justify-between">
                  <span className="font-semibold text-text-primary">{c.key}</span>
                  <span className="text-[10px] uppercase tracking-wide text-text-muted">{CONDITION_INFO[c.key].role}</span>
                </div>
                <div className="text-xs text-text-secondary">{CONDITION_INFO[c.key].title}</div>
                <div className="mt-2 grid grid-cols-2 gap-2 border-t border-border pt-2">
                  <div>
                    <div className="text-[10px] uppercase tracking-wide text-text-muted">HR penilaian ke-1</div>
                    <div className="text-xl font-semibold tabular-nums text-text-primary">{fmtPct(c.summary.hr_pct)}</div>
                  </div>
                  <div>
                    <div className="text-[10px] uppercase tracking-wide text-text-muted">Rata-rata 3 penilaian</div>
                    <div className="text-xl font-semibold tabular-nums text-text-primary">{fmtPct(consOf(c.key)?.mean_pct)}</div>
                  </div>
                </div>
                <div className="mt-1 text-[11px] text-text-muted">
                  ke-1: H {c.summary.H} / (N {c.summary.n} − A {c.summary.A} − U {c.summary.U})
                  {consOf(c.key) && <> · rentang {fmtPct(consOf(c.key)?.min_pct)}–{fmtPct(consOf(c.key)?.max_pct)}</>}
                </div>
              </div>
            ))}
          </div>

          <Card title="Grafik perbandingan" right={<ConditionLegend />}>
            <div className="grid gap-4 lg:grid-cols-2 xl:grid-cols-3">
              <ChartCard title="Hallucination rate (HR), penilaian ke-1" sub="Metrik utama · makin rendah makin baik">
                <BarChart bars={bars((s) => s.hr_pct, (c) => `H ${c.summary.H}, A ${c.summary.A}`)} max={40} format={(v) => `${v.toFixed(1)}%`} better="lower" />
              </ChartCard>
              <ChartCard title="HR, rata-rata 3 penilaian" sub="Metrik utama · makin rendah makin baik">
                <BarChart bars={(data ?? []).map((c) => ({ key: c.key, value: consOf(c.key)?.mean_pct ?? null, detail: `rentang ${fmtPct(consOf(c.key)?.min_pct)}–${fmtPct(consOf(c.key)?.max_pct)}` }))} max={40} format={(v) => `${v.toFixed(1)}%`} better="lower" />
              </ChartCard>
              <ChartCard title="Failure rate (FR)" sub="ABSTAIN dihitung gagal · makin rendah makin baik">
                <BarChart bars={bars((s) => s.fr_pct)} max={50} format={(v) => `${v.toFixed(1)}%`} better="lower" />
              </ChartCard>
              <ChartCard title="ABSTAIN" sub="Proporsi jawaban yang menolak menjawab">
                <BarChart bars={bars((s) => s.abstain_pct)} max={30} format={(v) => `${v.toFixed(1)}%`} />
              </ChartCard>
              <ChartCard title="Answer relevance (Ansrel)" sub="Skor panel 0–1 · makin tinggi makin baik">
                <BarChart bars={bars((s) => s.ansrel_mean)} max={1} format={(v) => v.toFixed(3)} better="higher" />
              </ChartCard>
              <ChartCard title="Context relevance (Ctxrel)" sub="Skor panel 0–1 per item konteks · A tanpa konteks">
                <BarChart bars={bars((s) => s.ctxrel_mean)} max={1} format={(v) => v.toFixed(3)} better="higher" />
              </ChartCard>
              <ChartCard title="Pertanyaan dengan ≥1 konteks relevan" sub="Makin tinggi makin baik">
                <BarChart bars={bars((s) => s.questions_with_relevant_pct)} max={100} format={(v) => `${v.toFixed(1)}%`} better="higher" />
              </ChartCard>
              <ChartCard title="Sitasi valid" sub="Jawaban dengan ≥1 kutipan [SO-id] yang ada di konteks">
                <BarChart bars={bars((s) => s.citation_valid_pct)} max={100} format={(v) => `${v.toFixed(1)}%`} better="higher" />
              </ChartCard>
              <ChartCard title="Latensi retrieval" sub="Detik per pertanyaan · makin rendah makin baik">
                <BarChart bars={bars((s) => s.mean_retrieval_latency_sec)} format={(v) => `${v.toFixed(2)} s`} better="lower" />
              </ChartCard>
              <ChartCard title="Latensi total" sub="Retrieval + generasi LLM · makin rendah makin baik">
                <BarChart bars={bars((s) => s.mean_total_latency_sec)} format={(v) => `${v.toFixed(2)} s`} better="lower" />
              </ChartCard>
              <ChartCard title="Token prompt" sub="Rata-rata token input ke LLM">
                <BarChart bars={bars((s) => s.mean_prompt_tokens)} format={(v) => v.toLocaleString('id-ID')} />
              </ChartCard>
            </div>
          </Card>

          {cons.data?.available && (
            <Card title="Konsistensi penilaian (3×)" right={<RepeatLegend />}>
              <p className="mb-3 text-xs text-text-secondary">
                Panel judge dijalankan tiga kali pada jawaban dan konteks yang sama (prompt, parser dan pengaturan identik, suhu 0). Penilaian ke-1 adalah hasil resmi.
                Sumber: <code>{cons.data.source}</code>.
              </p>
              <div className="grid gap-4 lg:grid-cols-2">
                <ChartCard title="HR panel per penilaian" sub="Titik = penilaian ke-1/2/3 · garis tegak = rata-rata · pita = rentang">
                  <RangeChart rows={cons.data.conditions.map((c) => ({ key: c.key, values: (c.units.panel?.runs ?? []).map((r) => r.hr_pct), mean: c.units.panel?.mean_pct ?? null }))} max={30} min={10} />
                </ChartCard>
                <div className="overflow-x-auto rounded-lg border border-border">
                  <table className="w-full text-sm">
                    <thead className="bg-bg text-left text-xs uppercase tracking-wide text-text-muted">
                      <tr>
                        <th className="px-3 py-2">Kondisi</th>
                        <th className="px-3 py-2 text-right">Ke-1</th>
                        <th className="px-3 py-2 text-right">Ke-2</th>
                        <th className="px-3 py-2 text-right">Ke-3</th>
                        <th className="px-3 py-2 text-right">Rata-rata</th>
                        <th className="px-3 py-2 text-right">Ke-1 − rata-rata</th>
                        <th className="px-3 py-2 text-right">Label sama di 3×</th>
                        <th className="px-3 py-2 text-right">κ Fleiss</th>
                      </tr>
                    </thead>
                    <tbody>
                      {cons.data.conditions.map((c) => {
                        const u = c.units.panel
                        return (
                          <tr key={c.key} className="border-t border-border">
                            <td className="px-3 py-2 font-medium text-text-primary">{c.key}</td>
                            {[0, 1, 2].map((i) => (
                              <td key={i} className="px-3 py-2 text-right tabular-nums" title={u?.runs[i] ? `${u.runs[i].hallucinated}/${u.runs[i].denominator}` : undefined}>{fmtPct(u?.runs[i]?.hr_pct)}</td>
                            ))}
                            <td className="px-3 py-2 text-right font-semibold tabular-nums">{fmtPct(u?.mean_pct)}</td>
                            <td className="px-3 py-2 text-right tabular-nums">{u?.run1_minus_mean_pp == null ? '—' : `${u.run1_minus_mean_pp > 0 ? '+' : ''}${u.run1_minus_mean_pp.toFixed(1)} pp`}</td>
                            <td className="px-3 py-2 text-right tabular-nums">{u?.items_same_label ?? '—'}/{u?.n_items ?? '—'} ({fmtPct(u?.pct_same_label)})</td>
                            <td className="px-3 py-2 text-right tabular-nums">{fmtNum(u?.kappa_4class, 3)}</td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="mt-4 grid gap-4 lg:grid-cols-3">
                {(['llama', 'deepseek', 'qwen3-235b'] as const).map((j) => (
                  <ChartCard key={j} title={`HR ${j} per penilaian`} sub="Satu judge saja · penyebut tanpa ABSTAIN judge itu">
                    <RangeChart rows={cons.data!.conditions.map((c) => ({ key: c.key, values: (c.units[j]?.runs ?? []).map((r) => r.hr_pct), mean: c.units[j]?.mean_pct ?? null }))} max={45} />
                  </ChartCard>
                ))}
              </div>

              <div className="mt-4 grid gap-4 lg:grid-cols-2">
                <div>
                  <div className="mb-1 text-sm font-semibold text-text-primary">Urutan kondisi (panel, HR terendah → tertinggi)</div>
                  <ul className="space-y-1 text-sm">
                    {cons.data.ordering.filter((o) => o.unit === 'panel').map((o) => (
                      <li key={o.penilaian} className="flex flex-wrap items-center gap-1">
                        <span className="w-24 text-xs text-text-muted">Penilaian ke-{o.penilaian}</span>
                        {o.order.map((k, i) => (
                          <span key={k} className="flex items-center gap-1">
                            <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[k] }} />
                            <span>{k}</span>
                            {i < o.order.length - 1 && <span className="text-text-muted">&lt;</span>}
                          </span>
                        ))}
                      </li>
                    ))}
                  </ul>
                  {(() => {
                    const t = cons.data!.kendall_tau.find((k) => k.unit === 'panel' && k.ordering.startsWith('own'))
                    return t ? <p className="mt-1 text-xs text-text-muted">Kendall τ rata-rata antar penilaian (panel): {fmtNum(t.tau_mean, 2)}</p> : null
                  })()}
                </div>
                <div className="rounded-md bg-bg p-3 text-xs text-text-secondary">
                  <div className="mb-1 font-semibold text-text-primary">Cara membaca</div>
                  <ul className="list-disc space-y-1 pl-4">
                    <li>Pita yang saling tumpang tindih berarti selisih antar kondisi lebih kecil daripada variasi antar penilaian.</li>
                    <li>“Label sama di 3×” = item yang label panelnya identik di ketiga penilaian.</li>
                    <li>κ Fleiss (4 kelas) dengan tiga penilaian sebagai penilai; 0,61–0,80 = kuat.</li>
                    <li>Ke-1 − rata-rata negatif berarti hasil resmi lebih rendah (lebih baik) daripada rata-rata tiga penilaian.</li>
                  </ul>
                </div>
              </div>
            </Card>
          )}

          <Card title="HR per judge" right={<ConditionLegend />}>
            <p className="mb-3 text-xs text-text-secondary">Penilaian ke-1. HR bila hanya satu judge yang menilai: hallucinated / (N − ABSTAIN judge itu). Menunjukkan konsistensi urutan kondisi antar judge.</p>
            <div className="grid gap-4 lg:grid-cols-3">
              {(['llama', 'deepseek', 'qwen3-235b'] as const).map((j) => (
                <ChartCard key={j} title={j} sub={{ llama: 'Llama-3.3-70B', deepseek: 'DeepSeek-V3.2', 'qwen3-235b': 'Qwen3-235B' }[j]}>
                  <BarChart bars={bars((s) => s.per_judge_hr_pct?.[j])} max={45} format={(v) => `${v.toFixed(1)}%`} better="lower" />
                </ChartCard>
              ))}
            </div>
          </Card>

          <Card title="Tabel lengkap">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-bg text-left text-xs uppercase tracking-wide text-text-muted">
                  <tr>
                    <th className="px-3 py-2">Metrik</th>
                    {data.map((c) => <th key={c.key} className="px-3 py-2 text-right">{c.key}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {([
                    ['HR', (s) => fmtPct(s.hr_pct)],
                    ['FR', (s) => fmtPct(s.fr_pct)],
                    ['H / A / U', (s) => `${s.H} / ${s.A} / ${s.U}`],
                    ['ABSTAIN', (s) => fmtPct(s.abstain_pct)],
                    ['Ansrel (skor)', (s) => fmtNum(s.ansrel_mean, 4)],
                    ['Ansrel MENJAWAB / SEBAGIAN / TIDAK', (s) => s.ansrel_labels ? `${s.ansrel_labels.MENJAWAB} / ${s.ansrel_labels.MENJAWAB_SEBAGIAN} / ${s.ansrel_labels.TIDAK_MENJAWAB}` : '—'],
                    ['Ctxrel (skor)', (s) => fmtNum(s.ctxrel_mean, 4)],
                    ['Ctxrel RELEVANT / PARTIAL / IRRELEVANT', (s) => s.ctxrel_labels ? `${s.ctxrel_labels.RELEVANT} / ${s.ctxrel_labels.PARTIAL} / ${s.ctxrel_labels.IRRELEVANT}` : '—'],
                    ['Pertanyaan ≥1 konteks relevan', (s) => fmtPct(s.questions_with_relevant_pct)],
                    ['Sitasi valid', (s) => fmtPct(s.citation_valid_pct)],
                    ['HR llama / deepseek / qwen3', (s) => s.per_judge_hr_pct ? ['llama', 'deepseek', 'qwen3-235b'].map((j) => fmtPct(s.per_judge_hr_pct![j])).join(' / ') : '—'],
                    ['Latensi retrieval', (s) => fmtNum(s.mean_retrieval_latency_sec, 2, ' s')],
                    ['Latensi generasi', (s) => fmtNum(s.mean_generation_latency_sec, 2, ' s')],
                    ['Latensi total', (s) => fmtNum(s.mean_total_latency_sec, 2, ' s')],
                    ['Token prompt', (s) => (s.mean_prompt_tokens ?? '—').toLocaleString()],
                  ] as [string, (s: ConditionSummary) => string][]).map(([label, f]) => (
                    <tr key={label} className="border-t border-border">
                      <td className="px-3 py-2 text-text-secondary">{label}</td>
                      {data.map((c) => <td key={c.key} className="px-3 py-2 text-right tabular-nums text-text-primary">{f(c.summary)}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>

          <Card title="Keterangan simbol dan singkatan">
            <dl className="grid gap-x-6 gap-y-2 text-sm md:grid-cols-2">
              {GLOSSARY.map(([k, v]) => (
                <div key={k} className="flex gap-3">
                  <dt className="w-28 shrink-0 font-semibold text-text-primary">{k}</dt>
                  <dd className="text-text-secondary">{v}</dd>
                </div>
              ))}
              {Object.entries(CONDITION_INFO).map(([k, v]) => (
                <div key={k} className="flex gap-3">
                  <dt className="w-28 shrink-0 font-semibold text-text-primary">{k}</dt>
                  <dd className="text-text-secondary">{v.title}: {v.role.toLowerCase()}.</dd>
                </div>
              ))}
            </dl>
          </Card>
        </>
      )}
    </div>
  )
}
