import { useMemo, useState, type ReactNode } from 'react'
import type { PathStep } from '@/types/demo'
import { cx } from '@/lib/demoFormat'

export function Card({ title, right, children, className }: { title?: ReactNode; right?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={cx('rounded-lg border border-border bg-surface', className)}>
      {(title || right) && (
        <div className="flex items-center justify-between gap-3 border-b border-border px-4 py-2.5">
          <h2 className="text-sm font-semibold text-text-primary">{title}</h2>
          {right}
        </div>
      )}
      <div className="p-4">{children}</div>
    </section>
  )
}

const LABEL_STYLE: Record<string, string> = {
  FAKTUAL: 'bg-green-50 text-green-700 border-green-200',
  HALUSINASI_SEBAGIAN: 'bg-amber-50 text-amber-700 border-amber-200',
  HALUSINASI_PENUH: 'bg-red-50 text-red-700 border-red-200',
  ABSTAIN: 'bg-slate-100 text-slate-700 border-slate-300',
  UNRESOLVED: 'bg-purple-50 text-purple-700 border-purple-200',
  MENJAWAB: 'bg-green-50 text-green-700 border-green-200',
  MENJAWAB_SEBAGIAN: 'bg-amber-50 text-amber-700 border-amber-200',
  TIDAK_MENJAWAB: 'bg-red-50 text-red-700 border-red-200',
  RELEVANT: 'bg-green-50 text-green-700 border-green-200',
  PARTIAL: 'bg-amber-50 text-amber-700 border-amber-200',
  IRRELEVANT: 'bg-red-50 text-red-700 border-red-200',
}

const LABEL_TEXT: Record<string, string> = {
  UNRESOLVED: 'TIDAK SEPAKAT',
  HALUSINASI_SEBAGIAN: 'HALUSINASI SEBAGIAN',
  HALUSINASI_PENUH: 'HALUSINASI PENUH',
  MENJAWAB_SEBAGIAN: 'MENJAWAB SEBAGIAN',
  TIDAK_MENJAWAB: 'TIDAK MENJAWAB',
}

export function LabelBadge({ label, size = 'sm' }: { label: string | null | undefined; size?: 'sm' | 'lg' }) {
  if (!label) return <span className="text-xs text-text-muted">belum dievaluasi</span>
  return (
    <span
      className={cx(
        'inline-flex items-center rounded border font-medium whitespace-nowrap',
        size === 'lg' ? 'px-2.5 py-1 text-sm' : 'px-1.5 py-0.5 text-[11px]',
        LABEL_STYLE[label] ?? 'bg-slate-50 text-slate-600 border-slate-200',
      )}
    >
      {LABEL_TEXT[label] ?? label}
    </span>
  )
}

export function Chip({ children, tone = 'default', title }: { children: ReactNode; tone?: 'default' | 'blue' | 'green' | 'amber' | 'slate'; title?: string }) {
  const t = {
    default: 'bg-bg text-text-secondary border-border',
    blue: 'bg-primary-soft text-primary border-primary-border',
    green: 'bg-green-50 text-green-700 border-green-200',
    amber: 'bg-amber-50 text-amber-700 border-amber-200',
    slate: 'bg-slate-100 text-slate-700 border-slate-300',
  }[tone]
  return (
    <span title={title} className={cx('inline-flex items-center gap-1 rounded border px-1.5 py-0.5 text-[11px] font-mono', t)}>
      {children}
    </span>
  )
}

export function Stat({ label, value, hint, strong }: { label: string; value: ReactNode; hint?: string; strong?: boolean }) {
  return (
    <div className="min-w-0">
      <div className="text-[11px] uppercase tracking-wide text-text-muted">{label}</div>
      <div className={cx('tabular-nums', strong ? 'text-2xl font-semibold text-text-primary' : 'text-base text-text-primary')}>{value}</div>
      {hint && <div className="text-[11px] text-text-muted">{hint}</div>}
    </div>
  )
}

const CITE_RE = /\[SO[-: ]?(?:thread\s*)?(\d+)\]/gi

/** LLM answer as plain text (whitespace kept), [SO-<id>] citations highlighted: valid = blue, other = red. */
export function AnswerText({ text, validIds }: { text: string | null; validIds?: (number | string)[] | null }) {
  const valid = useMemo(() => new Set((validIds ?? []).map(String)), [validIds])
  if (!text) return <span className="text-text-muted">—</span>
  const parts: ReactNode[] = []
  let last = 0
  for (const m of text.matchAll(CITE_RE)) {
    const i = m.index ?? 0
    parts.push(text.slice(last, i))
    const ok = valid.has(m[1])
    parts.push(
      <a
        key={i}
        href={`#ctx-q${m[1]}`}
        title={ok ? 'sitasi valid: sumber ada di konteks' : 'sitasi tidak cocok dengan konteks'}
        className={cx('rounded px-1 font-mono text-[12px] no-underline', ok ? 'bg-primary-soft text-primary' : 'bg-red-50 text-red-700')}
      >
        {m[0]}
      </a>,
    )
    last = i + m[0].length
  }
  parts.push(text.slice(last))
  return <div className="whitespace-pre-wrap text-sm leading-relaxed text-text-primary">{parts}</div>
}

/** Stack Overflow HTML (local dataset) with scripts, event handlers and iframes removed. */
export function SafeHtml({ html, className }: { html: string | null | undefined; className?: string }) {
  const clean = useMemo(() => {
    if (!html) return ''
    const doc = new DOMParser().parseFromString(html, 'text/html')
    doc.querySelectorAll('script,style,iframe,object,embed,link,meta').forEach((n) => n.remove())
    doc.querySelectorAll('*').forEach((el) => {
      for (const a of Array.from(el.attributes)) {
        if (a.name.startsWith('on') || (a.name === 'href' && a.value.trim().toLowerCase().startsWith('javascript:'))) el.removeAttribute(a.name)
      }
    })
    return doc.body.innerHTML
  }, [html])
  if (!html) return <span className="text-sm text-text-muted">—</span>
  return <div className={cx('so-html text-sm leading-relaxed', className)} dangerouslySetInnerHTML={{ __html: clean }} />
}

export function Collapsible({ title, children, defaultOpen = false, right }: { title: ReactNode; children: ReactNode; defaultOpen?: boolean; right?: ReactNode }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="rounded-md border border-border">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left text-sm font-medium text-text-primary hover:bg-bg"
      >
        <span className="flex items-center gap-2">
          <span className="text-text-muted">{open ? '▾' : '▸'}</span>
          {title}
        </span>
        {right}
      </button>
      {open && <div className="border-t border-border p-3">{children}</div>}
    </div>
  )
}

const EDGE_SHORT: Record<string, string> = {
  HAS_ACCEPTED_ANSWER: 'accepted answer',
  HAS_ANSWER: 'answer',
  EMBED_SIM: 'embedding sim',
  TAG_COOCCUR: 'tag co-occur',
  IS_RELATED_TO: 'related / duplicate',
}

/** The traversal path of one context item: Question → … → Answer, with the edge types. */
export function PathDiagram({ path, anchorId }: { path: PathStep[]; anchorId?: number | null }) {
  if (!path?.length) return null
  return (
    <div className="flex flex-wrap items-center gap-1 text-[11px]">
      {path.map((s, i) => (
        <span key={i} className="flex items-center gap-1">
          <span
            className={cx(
              'rounded border px-1.5 py-0.5 font-mono',
              s.node_type === 'Question' ? 'border-sky-200 bg-sky-50 text-sky-800' : 'border-emerald-200 bg-emerald-50 text-emerald-800',
            )}
            title={s.node_type}
          >
            {s.node_type === 'Question' ? 'Q' : s.node_type === 'Answer' ? 'A' : s.node_type}#{s.node_id}
            {s.node_type === 'Question' && anchorId === s.node_id && <span className="ml-1 text-[10px] text-sky-600">(anchor)</span>}
          </span>
          {s.edge_type_to_next && (
            <span className="text-text-muted">
              —{EDGE_SHORT[s.edge_type_to_next] ?? s.edge_type_to_next}→
            </span>
          )}
        </span>
      ))}
    </div>
  )
}

export function Spinner({ label }: { label?: string }) {
  return (
    <div className="flex items-center gap-2 text-sm text-text-secondary">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      {label}
    </div>
  )
}

export function ErrorBox({ error }: { error: unknown }) {
  const msg = error instanceof Error ? error.message : typeof error === 'string' ? error : JSON.stringify(error)
  return <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{msg}</div>
}
