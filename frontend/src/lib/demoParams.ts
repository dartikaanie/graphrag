// Human-readable conditions and frozen parameters for the demo "Jalankan" page.

import type { ConditionKey } from '@/types/demo'

export interface ConditionInfo {
  title: string
  role: string
  description: string
  steps: string[]
}

export const CONDITION_INFO: Record<ConditionKey, ConditionInfo> = {
  A: {
    title: 'LLM murni',
    role: 'Baseline',
    description:
      'Pertanyaan (judul, isi, tag) langsung dikirim ke gpt-4o-mini tanpa konteks. Jawaban sepenuhnya berasal dari pengetahuan internal model, sehingga kondisi ini mengukur tingkat halusinasi tanpa retrieval.',
    steps: ['Pertanyaan', 'LLM', 'Jawaban'],
  },
  'B-vec': {
    title: 'RAG vektor',
    role: 'Pembanding (RAG konvensional)',
    description:
      'Pertanyaan diubah menjadi embedding, lalu dicari 5 jawaban Stack Overflow paling mirip di indeks FAISS. Konteks diberi label [SO-id]; LLM wajib mengutip sumber dan boleh menyatakan konteks tidak cukup (ABSTAIN).',
    steps: ['Pertanyaan', 'Embedding', 'FAISS top-5', 'Prompt + sitasi', 'Jawaban'],
  },
  'B-Acc': {
    title: 'RAG vektor + rerank trust',
    role: 'Ablasi (trust tanpa graf)',
    description:
      'Seperti B-vec, tetapi 10 kandidat FAISS di-rerank dengan skor (1 − α)·similarity + α·accepted, lalu 5 teratas dipakai. Memisahkan efek sinyal kepercayaan dari efek struktur graf.',
    steps: ['Pertanyaan', 'FAISS pool 10', 'Rerank trust', 'Top-5', 'Jawaban'],
  },
  'C-Acc': {
    title: 'GraphRAG, trust accepted',
    role: 'Usulan',
    description:
      'Anchor dipilih dari pertanyaan pemilik jawaban FAISS teratas. Dari anchor, graf pengetahuan ditelusuri: jawaban langsung (1-hop) dan pertanyaan terkait lewat embedding, co-occurrence tag atau tautan duplikat (2-hop), ditambah semantic expansion. Kandidat diberi skor (1 − α)·similarity + α·trust, dengan trust = 1 untuk accepted answer dan 0 untuk lainnya.',
    steps: ['Pertanyaan', 'Anchor', 'Traversal 1/2-hop', 'Semantic expansion', 'Skor trust', 'Top-5', 'Jawaban'],
  },
  'C-Acc+Vote': {
    title: 'GraphRAG, trust accepted + vote',
    role: 'Usulan',
    description:
      'Seperti C-Acc, tetapi trust menggabungkan status accepted dan vote komunitas: 0,7·accepted + 0,3·log-score (dinormalisasi). Jawaban yang tidak accepted tetapi banyak di-upvote tetap bisa terpilih.',
    steps: ['Pertanyaan', 'Anchor', 'Traversal 1/2-hop', 'Semantic expansion', 'Skor trust + vote', 'Top-5', 'Jawaban'],
  },
}

export interface ParamField {
  group: string
  label: string
  value: string
  help?: string
}

// not shown on the page (implementation pins or sampling settings that do not matter for one question)
const HIDDEN = new Set([
  'config_hash', 'fusion_mode', 'fusion_w_path_trust', 'fusion_w_intrinsic', 'require_grounding',
  'c_retrieval_version', 'leakage', 'expansion_require_answer', 'expansion_overfetch',
  'provider', 'condition', 'provenance_version', 'n_sample', 'seed', 'oversample_pool',
])

const yes = (v: unknown) => (v ? 'Ya' : 'Tidak')

function answerWeightText(w: string): string {
  if (w.startsWith('accepted=1.0 else 0.0')) return '1 jika accepted answer, 0 jika tidak'
  if (w.startsWith('0.7*accepted')) return '0,7 × accepted + 0,3 × log-score vote (dinormalisasi, P99 = 46)'
  return w
}

/** Frozen preset config -> labelled read-only fields, grouped. */
export function paramFields(config: Record<string, unknown>): ParamField[] {
  const f: ParamField[] = []
  const c = config as Record<string, any> // eslint-disable-line @typescript-eslint/no-explicit-any
  if (c.model) f.push({ group: 'Generator', label: 'Model LLM', value: String(c.model), help: 'Model yang menulis jawaban (OpenAI).' })
  if (c.require_citation !== undefined)
    f.push({ group: 'Generator', label: 'Sitasi wajib', value: yes(c.require_citation), help: 'Setiap klaim harus mengutip sumber [SO-id] dari konteks.' })
  if (c.top_k !== undefined) f.push({ group: 'Retrieval', label: 'Konteks ke prompt', value: `${c.top_k} jawaban`, help: 'Jumlah item konteks dengan skor tertinggi yang masuk prompt.' })
  if (c.corpus) f.push({ group: 'Retrieval', label: 'Korpus', value: 'Jawaban Stack Overflow di KG (725.795, potongan 400 token)', help: 'Indeks FAISS, embedding all-MiniLM-L6-v2.' })
  if (c.n_anchor !== undefined) f.push({ group: 'Retrieval', label: 'Jumlah anchor', value: String(c.n_anchor), help: 'Pertanyaan KG yang menjadi titik awal penelusuran graf.' })
  if (c.enable_semantic_expansion !== undefined)
    f.push({ group: 'Retrieval', label: 'Semantic expansion', value: c.enable_semantic_expansion ? `Aktif, ${c.n_semantic_expansion} pertanyaan` : 'Tidak aktif', help: 'Pertanyaan tambahan dari pencarian semantik untuk memperluas kandidat.' })
  if (c.semantic_expansion_trust_cap !== undefined)
    f.push({ group: 'Retrieval', label: 'Batas trust expansion', value: String(c.semantic_expansion_trust_cap), help: 'Trust maksimum untuk kandidat hasil expansion (tidak lewat graf).' })
  if (c.alpha !== undefined)
    f.push({ group: 'Pemeringkatan', label: 'α (bobot trust)', value: String(c.alpha), help: 'Skor = (1 − α) · similarity + α · trust. Dipilih pada data dev.' })
  if (c.rerank) {
    f.push({ group: 'Pemeringkatan', label: 'Pool rerank', value: `${c.rerank.pool} kandidat FAISS`, help: 'Kandidat awal sebelum diurutkan ulang.' })
    f.push({ group: 'Pemeringkatan', label: 'Bobot trust', value: c.rerank.mode === 'acc' ? '1 jika accepted answer, 0 jika tidak' : '0,7 × accepted + 0,3 × vote' })
    f.push({ group: 'Pemeringkatan', label: 'α (bobot trust)', value: '0.25', help: 'Skor = (1 − α) · similarity + α · trust, sama dengan Kondisi C.' })
  }
  if (c.binary_trust) f.push({ group: 'Pemeringkatan', label: 'Jenis trust', value: 'Accepted (biner)' })
  if (c.vote_trust) f.push({ group: 'Pemeringkatan', label: 'Jenis trust', value: 'Accepted + vote komunitas' })
  if (c.v5) {
    const v = c.v5
    const g = 'Anchoring tingkat jawaban (retrieval v5)'
    f.push({ group: g, label: 'Kandidat jawaban awal', value: `${v.n_b_answers} jawaban teratas FAISS`, help: 'Anchor = pertanyaan pemilik jawaban-jawaban ini (bukan pertanyaan yang paling mirip judulnya).' })
    f.push({ group: g, label: 'Pemindaian maksimum', value: `${v.answer_scan_max} jawaban`, help: 'Dipindai lebih dalam bila jawaban teratas berasal dari terlalu sedikit pertanyaan berbeda.' })
    f.push({ group: g, label: 'Bobot trust jawaban', value: answerWeightText(String(v.answer_weight)) })
    f.push({ group: g, label: 'Filter skor negatif', value: v.filter === 'none' ? 'Tidak' : 'Ya', help: 'Membuang jawaban non-accepted dengan vote negatif.' })
  }
  // anything new that is neither mapped above nor hidden is still shown, raw
  const mapped = new Set(['model', 'require_citation', 'top_k', 'corpus', 'n_anchor', 'enable_semantic_expansion',
    'n_semantic_expansion', 'semantic_expansion_trust_cap', 'alpha', 'rerank', 'binary_trust', 'vote_trust', 'v5'])
  for (const [k, v] of Object.entries(c)) {
    if (!HIDDEN.has(k) && !mapped.has(k)) f.push({ group: 'Lainnya', label: k, value: typeof v === 'object' ? JSON.stringify(v) : String(v) })
  }
  return f
}
