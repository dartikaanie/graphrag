// Types of the /api/demo endpoints (backend/app/routers/demo.py)

export type ConditionKey = 'A' | 'B-vec' | 'B-Acc' | 'C-Acc' | 'C-Acc+Vote'
export type Source = 'official' | 'demo'

export interface ConditionSummary {
  condition: string
  n: number
  H: number
  A: number
  U: number
  hr_pct: number | null
  fr_pct: number | null
  abstain_pct: number | null
  citation_valid_pct: number | null
  mean_total_latency_sec: number | null
  mean_retrieval_latency_sec: number | null
  mean_generation_latency_sec?: number | null
  mean_prompt_tokens?: number | null
  per_judge_hr_pct?: Record<string, number | null>
  ansrel_mean?: number | null
  ansrel_labels?: Record<string, number> | null
  ctxrel_mean?: number | null
  ctxrel_labels?: Record<string, number> | null
  questions_with_relevant_pct?: number | null
  mean_context_items?: number | null
  error?: string
}

export interface DemoCondition {
  key: ConditionKey
  label: string
  description: string
  config_hash: string
  engine_condition: 'A' | 'B' | 'C'
  config: Record<string, unknown>
  summary: ConditionSummary
}

export interface DemoQuestion {
  question_id: number
  title: string
  tags: string
}

export interface DemoJob {
  run_id: string
  condition: string
  status: 'pending' | 'queued' | 'running' | 'completed' | 'failed' | 'cancelled'
  params: Record<string, unknown>
  created_at: string
  started_at: string | null
  finished_at: string | null
  progress: { current: number; total: number }
  summary: Record<string, unknown> | null
  error: string | null
  demo_run_id: string | null
}

export interface RecordRow {
  condition: ConditionKey
  source: Source
  demo_run_id: string | null
  question_id: number
  title: string
  tags: string
  has_valid_citation: boolean | null
  n_context_items: number
  total_latency_sec: number | null
  retrieval_latency_sec: number | null
  finished_at: string | null
  panel_label: string | null
  evaluated: boolean
  custom_question?: boolean
  stages?: string[]
}

export interface PathStep {
  node_type: string
  node_id: number
  edge_type_to_next?: string | null
}

export interface ContextItem {
  rank: number
  stage: 'vector' | 'hop1' | 'hop2' | 'expansion' | 'other'
  hop: number | string | null
  rel_type: string | null
  question_id: number
  answer_id: number
  question_title: string | null
  anchor_id: number | null
  via_question_id: number | null
  path: PathStep[]
  chunk_text: string
  is_accepted: boolean | null
  sim: number | null
  sim_norm: number | null
  trust: number | null
  trust_weight: number | null
  final_score: number | null
  alpha: number | null
  pool_rank: number | null
  seed_similarity: number | null
  cited: boolean
  text_hash: string
}

export interface ContextGroup {
  stage: ContextItem['stage']
  label: string
  items: ContextItem[]
}

export interface JudgeView {
  judge_id: string
  judge_model: string
  label: string | null
  score: number | null
  faithfulness: number | null
  citation_support: number | null
  completeness: string | null
  reasoning: string | null
  claims: { claim?: string; verdict?: string; severity?: string | null; evidence?: string; cited?: string[] }[] | null
  raw_response: string | null
  prompt_version: string | null
  latency_s: number | null
  estimated_cost_usd: number | null
  timestamp_utc: string | null
}

export interface PanelResult {
  panel_label: string | null
  n_judges: number
  is_thesis_panel?: boolean
  rule?: string
  unanimous?: boolean
  score?: number | null
  decided_by?: string | null
}

export interface Evaluation {
  halluc: { judges: Record<string, JudgeView>; panel: PanelResult }
  ansrel: { judges: Record<string, JudgeView>; panel: PanelResult }
  ctxrel: {
    items: { rank: number; answer_id: number; text_hash: string; judges: Record<string, JudgeView>; panel: PanelResult }[]
    mean_score: number | null
    n_items: number
    n_scored: number
  }
  judges_available: string[]
}

export interface DemoRecord {
  condition: ConditionKey
  condition_label: string
  description: string
  source: Source
  demo_run_id: string | null
  file: string
  run_id: string
  config_hash: string
  config: Record<string, unknown>
  custom_question?: boolean
  question: {
    id: number
    title: string
    tags: string
    body_html: string | null
    n_tokens: number | null
    ground_truth_html: string | null
    accepted_answer_id: number | null
  }
  anchors: { question_id: number; similarity: number }[]
  context_groups: ContextGroup[]
  score_formula: string | null
  alpha: number | null
  not_selected: { answer_ids?: number[]; question_ids?: number[]; n_answer_ids?: number; n_question_ids?: number } | null
  below_cutoff: { answer_id: number; rank: number; final_score: number }[]
  retrieval_counts: Record<string, number>
  query_text: string | null
  prompt_messages: { role: string; content: string }[]
  answer: string | null
  citations: {
    has_citation: boolean | null
    cited_source_ids: number[] | null
    has_valid_citation: boolean | null
    valid_cited_source_ids: number[] | null
  }
  metrics: {
    cosine_similarity: number | null
    retrieval_latency_sec: number | null
    generation_latency_sec: number | null
    total_latency_sec: number | null
    end_to_end_latency_sec: number | null
    prompt_tokens: number | null
    completion_tokens: number | null
    finish_reason: string | null
    response_model: string | null
    answered_at: string | null
  }
  evaluation: Evaluation
}

export interface JudgeInfo {
  judge_id: string
  model: string
  family: string
  price_per_m_input: number
  price_per_m_output: number
}

export type EvalMetric = 'halluc' | 'ansrel' | 'ctxrel'

export interface EvalPlan {
  condition: string
  question_id: number
  demo_run_id: string
  judges: string[]
  metrics: Partial<Record<EvalMetric, { calls: number; cached: number; usd: number; note?: string }>>
  total_usd: number
  total_calls: number
  note: string
}

export interface QuestionRecordRef {
  ref: string
  condition: ConditionKey
  source: Source
  demo_run_id: string | null
  finished_at: string | null
}

export interface CompareDiff {
  same_label: boolean
  ctx_shared: number
  ctx_new: number
  ctx_dropped: number
  ctx_identical_order: boolean
  same_answer: boolean
  latency_delta_sec: number | null
}

export interface CompareColumn {
  ref: string
  condition: ConditionKey
  source: Source
  demo_run_id: string | null
  answer: string | null
  context_groups: ContextGroup[]
  citations: DemoRecord['citations']
  metrics: DemoRecord['metrics']
  config_hash: string
  halluc_panel: PanelResult
  halluc_judges: Record<string, string>
  faithfulness: Record<string, number | null>
  citation_support: Record<string, number | null>
  ansrel_judges: Record<string, string>
  ctxrel_labels: Record<string, number>
  ctxrel_n_scored: number
  n_context_items: number
  custom_question: boolean
  run_id: string
  ansrel_panel: PanelResult
  ctxrel_mean: number | null
  diff: CompareDiff | null
  ctx_in_baseline: boolean[]
}

export interface CompareResponse {
  question_id: number
  question: DemoRecord['question']
  baseline: string
  columns: CompareColumn[]
}

export interface ConsistencyUnit {
  runs: { penilaian: number; hr_pct: number | null; hallucinated: number; denominator: number; abstain: number }[]
  mean_pct: number | null
  min_pct: number | null
  max_pct: number | null
  run1_minus_mean_pp: number | null
  items_same_label: number | null
  n_items: number | null
  pct_same_label: number | null
  kappa_4class: number | null
  kappa_3class: number | null
}

export interface ConsistencySummary {
  available: boolean
  units: string[]
  conditions: { key: ConditionKey; units: Record<string, ConsistencyUnit> }[]
  ordering: { unit: string; penilaian: number; order: string[] }[]
  kendall_tau: { unit: string; ordering: string; tau_mean: number | null; tau_1_2: number | null; tau_1_3: number | null; tau_2_3: number | null }[]
  source: string
}

export interface ConsistencyItem {
  rows: { penilaian: number; judges: Record<string, string>; panel: string | null }[]
  stable: boolean
  n_penilaian: number
}
