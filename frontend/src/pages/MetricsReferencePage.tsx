import { useState } from 'react'
import { Link } from 'react-router-dom'
import { cx } from '@/lib/demoFormat'

interface Metric {
  id: string
  name: string
  role: 'Utama' | 'Pendukung' | 'Diagnostik'
  group: string
  what: string
  how: string
  formula?: string
  read: string
  scope: string
  limits: string
}

const METRICS: Metric[] = [
  {
    id: 'hallucination-rate',
    name: 'Hallucination Rate (HR)',
    role: 'Utama',
    group: 'Halusinasi',
    what: 'Proporsi jawaban yang mengandung klaim salah atau dikarang, di antara jawaban yang benar-benar mencoba menjawab.',
    how: 'Setiap jawaban diberi label panel (lihat “Label halusinasi”). H = jumlah label HALUSINASI_PENUH + HALUSINASI_SEBAGIAN, A = ABSTAIN, U = panel tidak sepakat. Persentase dibulatkan sekali ke 1 desimal (half-up) dari hitungan, tanpa pembulatan antara.',
    formula: 'HR = H / (N − A − U)',
    read: 'Makin rendah makin baik. ABSTAIN dikeluarkan dari penyebut: menolak menjawab tidak dihitung sebagai halusinasi.',
    scope: 'Semua kondisi (A tidak pernah ABSTAIN).',
    limits: 'Kondisi yang sering ABSTAIN bisa tampak lebih baik pada HR; karena itu FR selalu dilaporkan berdampingan.',
  },
  {
    id: 'failure-rate',
    name: 'Failure Rate (FR)',
    role: 'Utama',
    group: 'Halusinasi',
    what: 'Proporsi pertanyaan yang tidak dijawab dengan benar: berhalusinasi atau menolak menjawab.',
    how: 'Sama dengan HR, tetapi ABSTAIN dihitung sebagai kegagalan.',
    formula: 'FR = (H + A) / (N − U)',
    read: 'Makin rendah makin baik. Selisih FR − HR memperlihatkan seberapa besar peran ABSTAIN.',
    scope: 'Semua kondisi.',
    limits: 'Memperlakukan ABSTAIN yang tepat (konteks memang tidak cukup) sama dengan jawaban salah.',
  },
  {
    id: 'hallucination-labels',
    name: 'Label halusinasi (panel)',
    role: 'Utama',
    group: 'Halusinasi',
    what: 'Klasifikasi setiap jawaban: FAKTUAL, HALUSINASI_SEBAGIAN, HALUSINASI_PENUH atau ABSTAIN.',
    how: 'Judge memecah jawaban menjadi maksimal 8 klaim dan menilai tiap klaim terhadap accepted answer dan pengetahuan mapan: SUPPORTED, UNVERIFIABLE, CONTRADICTED atau FABRICATED, dengan tingkat CORE (bagian solusi utama) atau MINOR. Label diturunkan dengan aturan tetap di kode, bukan dari label yang dilaporkan judge: tidak mencoba menjawab → ABSTAIN; tidak ada klaim salah → FAKTUAL; ada klaim CORE yang CONTRADICTED/FABRICATED → HALUSINASI_PENUH; semua klaim salah MINOR → HALUSINASI_SEBAGIAN. Label panel = mayoritas 2 dari 3 judge.',
    read: 'FAKTUAL tidak berarti jawaban sama dengan accepted answer; pendekatan berbeda yang valid tetap FAKTUAL.',
    scope: 'Semua kondisi.',
    limits: 'Penilaian LLM, bukan anotasi manusia; divalidasi dengan controlled injection, kesepakatan antar judge dan uji ulang (folder llm_validation).',
  },
  {
    id: 'faithfulness',
    name: 'Faithfulness',
    role: 'Pendukung',
    group: 'Grounding',
    what: 'Seberapa jauh klaim jawaban didukung oleh konteks yang diberikan ke LLM.',
    how: 'Untuk setiap klaim judge menilai supported_by_context (YES/NO).',
    formula: 'faithfulness = klaim dengan supported_by_context = YES / klaim yang dinilai',
    read: '0–1, makin tinggi makin setia pada konteks. Dilaporkan per judge.',
    scope: 'B-vec, B-Acc, C-Acc, C-Acc+Vote. Kosong untuk A, ABSTAIN dan jawaban tanpa klaim (kosong ≠ 0).',
    limits: 'Jawaban bisa setia pada konteks yang salah; faithfulness mengukur groundedness, bukan kebenaran.',
  },
  {
    id: 'citation-support',
    name: 'Citation support',
    role: 'Pendukung',
    group: 'Grounding',
    what: 'Apakah sumber yang dikutip benar-benar mendukung klaim yang mengutipnya.',
    how: 'Untuk klaim yang membawa sitasi, judge menilai cited_item_supports (YES/NO) terhadap item konteks yang dikutip.',
    formula: 'citation support = klaim bersitasi yang didukung sumbernya / klaim bersitasi',
    read: '0–1, makin tinggi makin baik.',
    scope: 'Kondisi dengan retrieval; kosong bila tidak ada klaim bersitasi.',
    limits: 'Hanya menilai klaim yang diberi sitasi.',
  },
  {
    id: 'valid-citation',
    name: 'Sitasi valid (NF2)',
    role: 'Pendukung',
    group: 'Grounding',
    what: 'Apakah jawaban mengutip minimal satu sumber [SO-<id>] yang benar-benar ada di konteks yang diberikan.',
    how: 'Regex mencari token sitasi ([SO-1234] dan variasinya); setiap id dicocokkan dengan question_id item konteks. Hanya id yang cocok yang dihitung valid.',
    formula: 'sitasi valid = jawaban dengan ≥1 sitasi valid / N',
    read: 'Makin tinggi makin baik. Selisih antara “ada sitasi” dan “sitasi valid” menunjukkan id yang dikarang.',
    scope: 'Kondisi dengan retrieval.',
    limits: 'Pemeriksaan format dan keberadaan sumber, bukan isi; isi diukur oleh citation support. ABSTAIN biasanya tanpa sitasi.',
  },
  {
    id: 'answer-relevance',
    name: 'Answer relevance (Ansrel)',
    role: 'Pendukung',
    group: 'Relevansi',
    what: 'Seberapa langsung jawaban menjawab pertanyaan, terlepas dari benar atau salahnya.',
    how: 'Panel 3 judge (prompt ansrel-v1) memberi label MENJAWAB, MENJAWAB_SEBAGIAN atau TIDAK_MENJAWAB tanpa melihat kondisi. Label panel = mayoritas; bila ketiganya berbeda dipakai label tengah.',
    formula: 'skor: MENJAWAB = 1, SEBAGIAN = 0,5, TIDAK = 0; Ansrel = rata-rata skor panel per jawaban',
    read: 'Makin tinggi makin baik. A cenderung tinggi karena selalu menjawab (tidak pernah ABSTAIN).',
    scope: 'Semua kondisi.',
    limits: 'Jawaban yang relevan tetap bisa berhalusinasi; baca bersama HR.',
  },
  {
    id: 'context-relevance',
    name: 'Context relevance (Ctxrel)',
    role: 'Pendukung',
    group: 'Relevansi',
    what: 'Kualitas retrieval: seberapa relevan setiap item konteks terhadap pertanyaan.',
    how: 'Panel 3 judge (prompt ctxrel-v2) menilai satu item konteks per panggilan, tanpa mengetahui peringkat atau kondisinya: RELEVANT, PARTIAL atau IRRELEVANT. Item yang sama (pertanyaan, jawaban, teks) dinilai sekali dan dipakai bersama antar kondisi.',
    formula: 'skor: RELEVANT = 1, PARTIAL = 0,5, IRRELEVANT = 0; Ctxrel = rata-rata skor panel per item konteks',
    read: 'Makin tinggi makin baik. Dilengkapi persentase pertanyaan yang minimal satu konteksnya RELEVANT.',
    scope: 'Kondisi dengan retrieval.',
    limits: 'Relevansi topik tidak sama dengan kebenaran isi jawaban sumber.',
  },
  {
    id: 'latency',
    name: 'Latensi',
    role: 'Pendukung',
    group: 'Efisiensi',
    what: 'Waktu per pertanyaan.',
    how: 'Retrieval: dari pertanyaan masuk sampai konteks siap. Generasi: panggilan LLM. Total: dari pertanyaan masuk sampai jawaban selesai. Dirata-rata per run.',
    read: 'Makin rendah makin baik. Target NF3: retrieval ≤ 15 detik.',
    scope: 'Semua kondisi (A tanpa retrieval).',
    limits: 'Bergantung pada mesin, Neo4j lokal dan jaringan API saat run; bukan benchmark terkontrol.',
  },
  {
    id: 'tokens',
    name: 'Token prompt',
    role: 'Diagnostik',
    group: 'Efisiensi',
    what: 'Ukuran input ke LLM (pertanyaan + konteks + instruksi), sebagai indikator biaya.',
    how: 'Diambil dari usage yang dilaporkan API OpenAI per jawaban.',
    read: 'Konteks 5 jawaban menambah sekitar 1.700 token dibanding A.',
    scope: 'Semua kondisi.',
    limits: 'Tidak memengaruhi kualitas secara langsung.',
  },
  {
    id: 'cosine-similarity',
    name: 'Cosine similarity',
    role: 'Diagnostik',
    group: 'Kemiripan',
    what: 'Kemiripan semantik jawaban LLM dengan accepted answer.',
    how: 'Kedua teks di-embed dengan all-MiniLM-L6-v2, lalu dihitung cosine-nya.',
    read: '0–1; bandingkan selisih antar kondisi, bukan nilai absolut.',
    scope: 'Semua kondisi; tidak tersedia untuk pertanyaan tulisan pengguna (tanpa acuan).',
    limits: 'Proksi kemiripan kata/makna, bukan kebenaran; metrik baseline dari studi yang direplikasi, bukan metrik utama tesis ini.',
  },
]

const GROUPS = ['Halusinasi', 'Grounding', 'Relevansi', 'Efisiensi', 'Kemiripan']

const ROLE_STYLE: Record<Metric['role'], string> = {
  Utama: 'bg-primary-soft text-primary border-primary-border',
  Pendukung: 'bg-bg text-text-secondary border-border',
  Diagnostik: 'bg-bg text-text-muted border-border',
}

export function MetricsReferencePage() {
  const [group, setGroup] = useState<string>('')
  const shown = METRICS.filter((m) => !group || m.group === group)

  return (
    <div className="max-w-5xl space-y-6">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Metrik evaluasi</h1>
        <p className="mt-1 text-sm text-text-secondary">
          Definisi setiap metrik: apa yang diukur, cara menghitung, cara membaca dan batasannya. Nilai per kondisi ada di{' '}
          <Link to="/demo/results" className="text-primary hover:underline">Hasil Eksperimen Uji</Link>; desain kondisi di{' '}
          <Link to="/methodology" className="text-primary hover:underline">Methodology</Link>.
        </p>
      </header>

      <section className="rounded-lg border border-border bg-surface p-4">
        <h2 className="mb-2 text-sm font-semibold text-text-primary">Instrumen penilaian: panel 3 judge</h2>
        <div className="grid gap-4 text-sm text-text-secondary md:grid-cols-2">
          <ul className="list-disc space-y-1 pl-5">
            <li>Judge: <b>Llama-3.3-70B</b>, <b>DeepSeek-V3.2</b>, <b>Qwen3-235B</b> (tiga keluarga model berbeda, lewat DeepInfra).</li>
            <li>Prompt halusinasi <b>judge-v2.3</b>; relevansi <b>ansrel-v1</b> dan <b>ctxrel-v2</b>. Suhu 0, keluaran JSON.</li>
            <li>Judge menerima pertanyaan, accepted answer sebagai acuan, konteks yang diambil dan jawaban kandidat.</li>
          </ul>
          <ul className="list-disc space-y-1 pl-5">
            <li><b>Blinding</b>: judge tidak tahu kondisi atau model; sitasi [SO-id] diganti penanda netral [K1]–[K5].</li>
            <li><b>Agregasi</b>: label panel = mayoritas 2 dari 3. Tanpa mayoritas → U (tidak sepakat), dikeluarkan dari penyebut.</li>
            <li>Demo dashboard boleh memakai 1 atau 2 judge: 1 judge = label judge; 2 judge = label bila sepakat, “tidak sepakat” bila berbeda. Itu bukan konfigurasi panel tesis.</li>
          </ul>
        </div>
      </section>

      <div className="flex flex-wrap gap-1">
        {['', ...GROUPS].map((g) => (
          <button
            key={g || 'all'}
            type="button"
            onClick={() => setGroup(g)}
            className={cx('rounded-md border px-3 py-1 text-sm', group === g ? 'border-primary bg-primary-soft font-medium text-primary' : 'border-border hover:bg-bg')}
          >
            {g || 'Semua'}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {shown.map((m) => (
          <article key={m.id} id={m.id} className="scroll-mt-6 rounded-lg border border-border bg-surface p-4">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-semibold text-text-primary">{m.name}</h2>
              <span className={cx('rounded border px-1.5 py-0.5 text-[11px] font-medium', ROLE_STYLE[m.role])}>Metrik {m.role.toLowerCase()}</span>
              <span className="text-[11px] text-text-muted">{m.group}</span>
            </div>
            <p className="mt-1 text-sm text-text-primary">{m.what}</p>
            {m.formula && <div className="mt-2 rounded-md bg-bg px-3 py-2 font-mono text-sm text-text-primary">{m.formula}</div>}
            <dl className="mt-3 grid gap-x-6 gap-y-2 text-sm md:grid-cols-2">
              <div><dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">Cara menghitung</dt><dd className="text-text-secondary">{m.how}</dd></div>
              <div><dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">Cara membaca</dt><dd className="text-text-secondary">{m.read}</dd></div>
              <div><dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">Berlaku untuk</dt><dd className="text-text-secondary">{m.scope}</dd></div>
              <div><dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">Batasan</dt><dd className="text-text-secondary">{m.limits}</dd></div>
            </dl>
          </article>
        ))}
      </div>
    </div>
  )
}
