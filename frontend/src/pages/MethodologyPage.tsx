import { useState } from 'react'
import { Link } from 'react-router-dom'
import { CONDITION_COLOR, CONDITION_ORDER, cx } from '@/lib/demoFormat'
import { CONDITION_INFO } from '@/lib/demoParams'
import type { ConditionKey } from '@/types/demo'

interface ConditionSpec {
  question: string
  retrieval: { heading: string; body: string }[]
  ranking: string
  script: string
}

const SPEC: Record<ConditionKey, ConditionSpec> = {
  A: {
    question: 'Seberapa sering LLM berhalusinasi bila hanya mengandalkan pengetahuan internalnya?',
    retrieval: [],
    ranking: 'Tidak ada retrieval dan tidak ada konteks.',
    script: 'llm/a_pure_llm/a_baseline_replication.py',
  },
  'B-vec': {
    question: 'Apakah retrieval vektor konvensional mengurangi halusinasi dibanding LLM murni?',
    retrieval: [
      { heading: 'Korpus', body: 'Seluruh jawaban Stack Overflow di knowledge graph (725.795 jawaban), masing-masing berupa teks “Q: judul pertanyaan / A: isi jawaban” yang dipotong 400 token (tiktoken).' },
      { heading: 'Pencarian', body: 'Pertanyaan (judul + awal isi) di-embed dengan all-MiniLM-L6-v2, lalu dicari di indeks FAISS (inner product atas vektor ternormalisasi = cosine). Lima jawaban terdekat menjadi konteks.' },
    ],
    ranking: 'Murni similarity embedding; tidak ada sinyal kepercayaan dan tidak ada struktur graf.',
    script: 'llm/b_rag/b_condition_b_rag.py',
  },
  'B-Acc': {
    question: 'Berapa bagian perbaikan yang berasal dari sinyal kepercayaan saja, tanpa struktur graf?',
    retrieval: [
      { heading: 'Pool kandidat', body: 'Sama dengan B-vec, tetapi diambil 10 jawaban terdekat dari FAISS sebagai pool.' },
      { heading: 'Rerank', body: 'Status accepted setiap jawaban dibaca dari Neo4j; pool diurutkan ulang dengan rumus skor yang sama dengan Kondisi C, lalu 5 teratas dipakai.' },
    ],
    ranking: 'final = (1 − α) · sim_norm + α · trust, α = 0,25, trust = 1 untuk accepted answer dan 0 untuk lainnya. sim_norm = similarity setelah normalisasi min-max di dalam pool.',
    script: 'llm/b_rag/b_condition_b_rag.py --rerank acc',
  },
  'C-Acc': {
    question: 'Apakah retrieval berbasis graf pengetahuan dengan bobot kepercayaan mengurangi halusinasi lebih jauh?',
    retrieval: [
      { heading: 'a. Anchoring tingkat jawaban', body: 'Pencarian FAISS atas jawaban (sama dengan B) mengambil 10 jawaban teratas; pertanyaan pemiliknya diurutkan menurut jawaban terbaiknya, dan 3 pertanyaan teratas menjadi anchor. Bila 10 jawaban itu berasal dari terlalu sedikit pertanyaan, pemindaian diteruskan sampai 50 jawaban.' },
      { heading: 'b. Traversal graf', body: '1-hop: jawaban milik anchor (HAS_ACCEPTED_ANSWER / HAS_ANSWER). 2-hop: anchor → pertanyaan terkait lewat EMBED_SIM (kemiripan embedding), TAG_COOCCUR (tag yang sering muncul bersama) atau IS_RELATED_TO (tautan/duplikat) → jawabannya.' },
      { heading: 'c. Semantic expansion', body: '3 pertanyaan tambahan dari pencarian semantik, hanya pertanyaan yang punya jawaban. Trust kandidat expansion dibatasi maksimum 0,4 karena tidak terhubung lewat graf.' },
      { heading: 'd. Fusi', body: 'Semua kandidat digabung dan dideduplikasi per answer id, diberi skor, lalu 5 teratas masuk prompt. Kandidat di bawah cutoff tetap dicatat untuk transparansi.' },
    ],
    ranking: 'final = (1 − α) · sim_norm + α · trust, α = 0,25 (dipilih pada data dev), trust = 1 untuk accepted answer dan 0 untuk lainnya. Tidak ada filter skor negatif.',
    script: 'llm/c_graphrag/c_graphrag.py --c-retrieval-version v5 --alpha 0.25 --binary-trust',
  },
  'C-Acc+Vote': {
    question: 'Apakah menambahkan vote komunitas ke sinyal kepercayaan memperbaiki pemilihan konteks?',
    retrieval: [
      { heading: 'Retrieval', body: 'Identik dengan C-Acc: anchoring tingkat jawaban, traversal 1/2-hop, semantic expansion dan fusi yang sama.' },
    ],
    ranking: 'final = (1 − α) · sim_norm + α · trust, α = 0,25, trust = 0,7 · accepted + 0,3 · log-score vote (skor dinormalisasi log, batas P99 = 46). Jawaban non-accepted dengan banyak upvote tetap bisa terpilih.',
    script: 'llm/c_graphrag/c_graphrag.py --c-retrieval-version v5 --alpha 0.25 --vote-trust',
  },
}

const SHARED: { heading: string; body: string }[] = [
  { heading: 'Data', body: 'SORD (Stack Overflow), dimuat ke Neo4j sebagai graf Question, Answer, Tag dan User dengan edge HAS_ANSWER, HAS_ACCEPTED_ANSWER, TAGGED_WITH, IS_RELATED_TO, TAG_COOCCUR dan EMBED_SIM.' },
  { heading: 'Sampel uji', body: '384 pertanyaan dengan accepted answer, ditarik dari pool 1.536 kandidat (seed 42, maksimum 2.048 token) dan dibekukan dalam daftar ID; kelima kondisi menjawab pertanyaan yang sama persis.' },
  { heading: 'Generator', body: 'gpt-4o-mini (OpenAI), satu panggilan per pertanyaan, pengaturan default.' },
  { heading: 'Prompt', body: 'Kerangka 4 pesan (system, persona dari tag, konfirmasi assistant, pertanyaan) yang sama untuk semua kondisi. Kondisi dengan retrieval menambahkan konteks berlabel [SO-<id>] dengan dua aturan: jawab hanya berdasarkan konteks (grounding) dan kutip sumber setiap klaim (sitasi). Model boleh menyatakan konteks tidak cukup (ABSTAIN). Instruksi ini identik untuk B-vec, B-Acc, C-Acc dan C-Acc+Vote.' },
  { heading: 'Pencegahan kebocoran', body: 'Pada setiap query, pertanyaan uji itu sendiri beserta jawabannya dikecualikan dari semua tahap retrieval (mode thread), sehingga accepted answer tidak pernah muncul sebagai konteks.' },
  { heading: 'Evaluasi', body: 'Panel 3 judge LLM (Llama-3.3-70B, DeepSeek-V3.2, Qwen3-235B; prompt judge-v2.3, suhu 0) menilai setiap jawaban terhadap accepted answer tanpa mengetahui kondisinya. Label akhir = mayoritas 2 dari 3. Detail di halaman Metrik Evaluasi.' },
]

const COMPARISON: { label: string; v: Record<ConditionKey, string> }[] = [
  { label: 'Retrieval', v: { A: '—', 'B-vec': 'FAISS top-5', 'B-Acc': 'FAISS pool 10 → rerank', 'C-Acc': 'Anchor → traversal 1/2-hop → expansion', 'C-Acc+Vote': 'Sama dengan C-Acc' } },
  { label: 'Struktur graf', v: { A: 'Tidak', 'B-vec': 'Tidak', 'B-Acc': 'Tidak', 'C-Acc': 'Ya', 'C-Acc+Vote': 'Ya' } },
  { label: 'Sinyal trust', v: { A: '—', 'B-vec': 'Tidak', 'B-Acc': 'Accepted (1/0)', 'C-Acc': 'Accepted (1/0)', 'C-Acc+Vote': '0,7·accepted + 0,3·vote' } },
  { label: 'Skor peringkat', v: { A: '—', 'B-vec': 'similarity', 'B-Acc': '(1−α)·sim + α·trust', 'C-Acc': '(1−α)·sim + α·trust', 'C-Acc+Vote': '(1−α)·sim + α·trust' } },
  { label: 'α', v: { A: '—', 'B-vec': '—', 'B-Acc': '0,25', 'C-Acc': '0,25', 'C-Acc+Vote': '0,25' } },
  { label: 'Konteks ke prompt', v: { A: '0', 'B-vec': '5', 'B-Acc': '5', 'C-Acc': '5', 'C-Acc+Vote': '5' } },
  { label: 'Grounding + sitasi', v: { A: '—', 'B-vec': 'Ya', 'B-Acc': 'Ya', 'C-Acc': 'Ya', 'C-Acc+Vote': 'Ya' } },
  { label: 'Peran', v: { A: 'Baseline', 'B-vec': 'Pembanding', 'B-Acc': 'Ablasi', 'C-Acc': 'Usulan', 'C-Acc+Vote': 'Usulan' } },
]

export function MethodologyPage() {
  const [active, setActive] = useState<ConditionKey>('C-Acc+Vote')
  const info = CONDITION_INFO[active]
  const spec = SPEC[active]

  return (
    <div className="max-w-5xl space-y-6">
      <header>
        <h1 className="text-xl font-semibold text-text-primary">Metodologi: lima kondisi eksperimen</h1>
        <p className="mt-1 text-sm text-text-secondary">
          Kelima kondisi memakai sampel, generator, kerangka prompt dan instrumen evaluasi yang sama, sehingga yang berbeda hanya cara konteks dipilih.
          Hasilnya ada di <Link to="/demo/results" className="text-primary hover:underline">Hasil Eksperimen Uji</Link>; definisi metrik di{' '}
          <Link to="/docs/metrics" className="text-primary hover:underline">Metrik Evaluasi</Link>.
        </p>
      </header>

      <section className="rounded-lg border border-border bg-surface p-4">
        <h2 className="mb-3 text-sm font-semibold text-text-primary">Protokol bersama</h2>
        <dl className="grid gap-x-6 gap-y-3 md:grid-cols-2">
          {SHARED.map((s) => (
            <div key={s.heading}>
              <dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">{s.heading}</dt>
              <dd className="text-sm text-text-secondary">{s.body}</dd>
            </div>
          ))}
        </dl>
      </section>

      <section>
        <div className="mb-3 flex flex-wrap gap-1 border-b border-border">
          {CONDITION_ORDER.map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => setActive(k)}
              className={cx('-mb-px flex items-center gap-1.5 border-b-2 px-3 py-2 text-sm', active === k ? 'border-primary font-medium text-primary' : 'border-transparent text-text-secondary hover:text-text-primary')}
            >
              <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[k] }} />
              {k}
            </button>
          ))}
        </div>

        <div className="rounded-lg border border-border bg-surface p-5" style={{ borderLeft: `4px solid ${CONDITION_COLOR[active]}` }}>
          <div className="flex flex-wrap items-baseline gap-2">
            <h2 className="text-base font-semibold text-text-primary">{active}: {info.title}</h2>
            <span className="rounded bg-bg px-1.5 py-0.5 text-[11px] text-text-secondary">{info.role}</span>
          </div>
          <p className="mt-1 text-sm italic text-text-secondary">Pertanyaan yang dijawab: {spec.question}</p>
          <p className="mt-2 text-sm text-text-primary">{info.description}</p>

          <div className="mt-3 flex flex-wrap items-center gap-1.5 text-xs">
            {info.steps.map((s, i) => (
              <span key={s} className="flex items-center gap-1.5">
                <span className="rounded-full border border-primary-border bg-primary-soft px-2 py-0.5 text-primary">{s}</span>
                {i < info.steps.length - 1 && <span className="text-text-muted">→</span>}
              </span>
            ))}
          </div>

          {spec.retrieval.length > 0 && (
            <div className="mt-4">
              <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-text-muted">Desain retrieval</h3>
              <div className="space-y-1.5">
                {spec.retrieval.map((r) => (
                  <p key={r.heading} className="text-sm">
                    <span className="font-medium text-text-primary">{r.heading}: </span>
                    <span className="text-text-secondary">{r.body}</span>
                  </p>
                ))}
              </div>
            </div>
          )}
          <div className="mt-4">
            <h3 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-text-muted">Pemeringkatan</h3>
            <p className="text-sm text-text-secondary">{spec.ranking}</p>
          </div>
          <div className="mt-4 text-xs text-text-muted">
            Kode: <code className="rounded border border-border bg-bg px-1 py-0.5">{spec.script}</code>
          </div>
        </div>
      </section>

      <section>
        <h2 className="mb-2 text-sm font-semibold text-text-primary">Ringkasan perbandingan</h2>
        <div className="overflow-x-auto rounded-lg border border-border">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border-strong bg-bg">
                <th className="px-4 py-2.5 text-left font-medium text-text-secondary">Aspek</th>
                {CONDITION_ORDER.map((k) => (
                  <th key={k} className="px-4 py-2.5 text-left font-medium text-text-secondary">
                    <span className="flex items-center gap-1.5">
                      <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: CONDITION_COLOR[k] }} />
                      {k}
                    </span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {COMPARISON.map((row) => (
                <tr key={row.label} className="border-b border-border align-top last:border-b-0">
                  <td className="whitespace-nowrap px-4 py-2.5 font-medium text-text-primary">{row.label}</td>
                  {CONDITION_ORDER.map((k) => <td key={k} className="px-4 py-2.5 text-text-secondary">{row.v[k]}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-xs text-text-muted">
          Logika perbandingan: A → B-vec mengukur efek retrieval; B-vec → B-Acc mengukur efek sinyal trust tanpa graf; B-Acc → C-Acc mengukur efek struktur graf dengan trust yang sama;
          C-Acc → C-Acc+Vote mengukur efek menambahkan vote komunitas.
        </p>
      </section>
    </div>
  )
}
