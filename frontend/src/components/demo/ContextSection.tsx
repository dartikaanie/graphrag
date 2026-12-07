import type { ContextGroup, ContextItem, DemoRecord } from '@/types/demo'
import { Chip, Collapsible, LabelBadge, PathDiagram } from './ui'
import { cx, fmtNum } from '@/lib/demoFormat'

const STAGE_TONE: Record<string, string> = {
  vector: 'border-l-slate-400',
  hop1: 'border-l-blue-500',
  hop2: 'border-l-indigo-500',
  expansion: 'border-l-amber-500',
  other: 'border-l-slate-300',
}

const STAGE_HELP: Record<string, string> = {
  vector: 'Jawaban KG paling mirip secara embedding (FAISS), tanpa graf.',
  hop1: 'Jawaban yang terhubung langsung ke pertanyaan anchor (Q → HAS_ANSWER / HAS_ACCEPTED_ANSWER → A).',
  hop2: 'Satu langkah lebih jauh: anchor → pertanyaan lain (EMBED_SIM / TAG_COOCCUR / IS_RELATED_TO) → jawabannya.',
  expansion: 'Pertanyaan tambahan dari pencarian semantik ketika traversal kurang; trust dibatasi (cap 0.4).',
}

function Weights({ it, formula }: { it: ContextItem; formula: boolean }) {
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      {it.is_accepted !== null && it.is_accepted !== undefined && (
        <Chip tone={it.is_accepted ? 'green' : 'slate'} title="Apakah jawaban ini accepted answer di Stack Overflow">
          {it.is_accepted ? 'accepted' : 'not accepted'}
        </Chip>
      )}
      {it.sim !== null && <Chip title="cosine similarity pertanyaan ↔ jawaban">sim {fmtNum(it.sim, 3)}</Chip>}
      {it.sim_norm !== null && <Chip title="similarity setelah normalisasi min-max dalam pool">sim_norm {fmtNum(it.sim_norm, 3)}</Chip>}
      {it.trust !== null && <Chip tone="amber" title="bobot trust jawaban (accepted / vote)">trust {fmtNum(it.trust, 3)}</Chip>}
      {it.final_score !== null && (
        <Chip tone="blue" title={formula ? `(1 − ${it.alpha}) × ${fmtNum(it.sim_norm, 3)} + ${it.alpha} × ${fmtNum(it.trust, 3)}` : undefined}>
          final {fmtNum(it.final_score, 4)}
        </Chip>
      )}
      {it.pool_rank !== null && it.pool_rank !== undefined && <Chip title="peringkat awal di pool FAISS sebelum rerank">pool rank {it.pool_rank}</Chip>}
      {it.cited && <Chip tone="blue">dikutip LLM</Chip>}
    </div>
  )
}

function Item({ it, record, ctxLabel }: { it: ContextItem; record: DemoRecord; ctxLabel?: string | null }) {
  const formula = record.alpha !== null && it.final_score !== null && it.sim_norm !== null && it.trust !== null
  return (
    <div id={`ctx-q${it.question_id}`} className="rounded-md border border-border bg-surface p-3">
      <div className="mb-2 flex flex-wrap items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-full bg-primary text-xs font-semibold text-white">{it.rank}</span>
          <span className="font-mono text-xs text-text-secondary">[SO-{it.question_id}] · answer {it.answer_id}</span>
          {it.rel_type && <span className="text-xs text-text-muted">{it.rel_type}</span>}
        </div>
        {ctxLabel !== undefined && (
          <span className="flex items-center gap-1 text-xs text-text-muted">
            context relevance <LabelBadge label={ctxLabel} />
          </span>
        )}
      </div>
      <Weights it={it} formula={formula} />
      {formula && (
        <div className="mt-1.5 font-mono text-[11px] text-text-muted">
          final = (1 − {it.alpha}) × {fmtNum(it.sim_norm, 4)} + {it.alpha} × {fmtNum(it.trust, 4)} = {fmtNum(it.final_score, 4)}
        </div>
      )}
      {it.path.length > 0 && (
        <div className="mt-2">
          <PathDiagram path={it.path} anchorId={it.anchor_id} />
        </div>
      )}
      <Collapsible title={<span className="text-xs">Teks yang diberikan ke LLM</span>}>
        <pre className="max-h-64 overflow-auto whitespace-pre-wrap text-xs text-text-secondary">{it.chunk_text}</pre>
      </Collapsible>
    </div>
  )
}

export function ContextSection({ record }: { record: DemoRecord }) {
  const ctxByKey = new Map(record.evaluation.ctxrel.items.map((c) => [`${c.answer_id}:${c.text_hash}`, c.panel.panel_label]))
  if (record.condition === 'A') {
    return <p className="text-sm text-text-secondary">Kondisi A tidak memakai retrieval: LLM hanya menerima pertanyaan.</p>
  }
  return (
    <div className="space-y-4">
      {record.anchors.length > 0 && (
        <div>
          <div className="mb-1 text-xs font-semibold uppercase tracking-wide text-text-muted">Anchor (titik masuk ke graf)</div>
          <div className="flex flex-wrap gap-2">
            {record.anchors.map((a) => (
              <Chip key={a.question_id} tone="blue" title="pertanyaan KG paling mirip, sebagai titik awal traversal">
                Q#{a.question_id} · sim {fmtNum(a.similarity, 3)}
              </Chip>
            ))}
          </div>
        </div>
      )}
      {Object.keys(record.retrieval_counts).length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {Object.entries(record.retrieval_counts).map(([k, v]) => (
            <Chip key={k}>{k}: {v}</Chip>
          ))}
        </div>
      )}
      {record.score_formula && (
        <div className="rounded-md bg-bg px-3 py-2 text-sm">
          Skor peringkat: <code className="font-mono">{record.score_formula}</code>, α = {record.alpha}. Lima skor tertinggi masuk prompt.
        </div>
      )}
      {record.context_groups.map((g: ContextGroup) => (
        <div key={g.stage} className={cx('space-y-2 border-l-4 pl-3', STAGE_TONE[g.stage])}>
          <div>
            <div className="text-sm font-semibold text-text-primary">
              {g.label} <span className="font-normal text-text-muted">({g.items.length} item)</span>
            </div>
            {STAGE_HELP[g.stage] && <div className="text-xs text-text-muted">{STAGE_HELP[g.stage]}</div>}
          </div>
          {g.items.map((it) => (
            <Item
              key={`${it.rank}-${it.answer_id}`}
              it={it}
              record={record}
              ctxLabel={record.evaluation.ctxrel.n_scored ? (ctxByKey.get(`${it.answer_id}:${it.text_hash}`) ?? null) : undefined}
            />
          ))}
        </div>
      ))}
      {record.below_cutoff.length > 0 && (
        <Collapsible title={`Kandidat di bawah cutoff (${record.below_cutoff.length}): tidak masuk prompt`}>
          <table className="w-full text-xs">
            <thead className="text-left text-text-muted">
              <tr><th className="py-1">Peringkat</th><th>Answer ID</th><th className="text-right">final score</th></tr>
            </thead>
            <tbody>
              {record.below_cutoff.map((b) => (
                <tr key={b.answer_id} className="border-t border-border">
                  <td className="py-1">{b.rank}</td>
                  <td className="font-mono">{b.answer_id}</td>
                  <td className="text-right tabular-nums">{fmtNum(b.final_score, 4)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Collapsible>
      )}
    </div>
  )
}
