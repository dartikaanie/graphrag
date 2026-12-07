import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiGet, apiPost } from './client'
import type {
  CompareResponse,
  ConsistencyItem,
  ConsistencySummary,
  DemoCondition,
  DemoJob,
  DemoQuestion,
  DemoRecord,
  EvalMetric,
  EvalPlan,
  JudgeInfo,
  QuestionRecordRef,
  RecordRow,
  Source,
} from '@/types/demo'

export function useDemoConditions() {
  return useQuery({ queryKey: ['demo', 'conditions'], queryFn: () => apiGet<DemoCondition[]>('/api/demo/conditions') })
}

export function useDemoQuestions(q: string) {
  return useQuery({
    queryKey: ['demo', 'questions', q],
    queryFn: () => apiGet<DemoQuestion[]>('/api/demo/questions', { q }),
    placeholderData: (prev) => prev,
  })
}

export function useDemoRecords(condition: string, source: Source) {
  return useQuery({
    queryKey: ['demo', 'records', condition, source],
    queryFn: () => apiGet<RecordRow[]>('/api/demo/records', { condition, source }),
    enabled: !!condition,
  })
}

export function useDemoRecord(condition: string, questionId: number, source: Source, demoRunId?: string) {
  return useQuery({
    queryKey: ['demo', 'record', condition, questionId, source, demoRunId ?? null],
    queryFn: () =>
      apiGet<DemoRecord>('/api/demo/record', { condition, question_id: questionId, source, demo_run_id: demoRunId }),
    enabled: !!condition && !!questionId,
  })
}

export function useQuestionRecords(questionId: number | null) {
  return useQuery({
    queryKey: ['demo', 'question-records', questionId],
    queryFn: () => apiGet<QuestionRecordRef[]>('/api/demo/question-records', { question_id: questionId ?? undefined }),
    enabled: !!questionId,
  })
}

/** refs: "<condition>|official|" or "<condition>|demo|<run_id>"; the first is the baseline. */
export function useDemoCompare(questionId: number | null, refs: string[]) {
  return useQuery({
    queryKey: ['demo', 'compare', questionId, refs.join(',')],
    queryFn: () =>
      apiGet<CompareResponse>('/api/demo/compare', { question_id: questionId ?? undefined, refs: refs.join(',') || undefined }),
    enabled: !!questionId,
    placeholderData: (prev) => prev,
  })
}

export function useDemoJudges() {
  return useQuery({ queryKey: ['demo', 'judges'], queryFn: () => apiGet<JudgeInfo[]>('/api/demo/judges') })
}

/** Polls a job every 1.5 s until it reaches a final state. */
export function useDemoJob(jobId: string | null) {
  return useQuery({
    queryKey: ['demo', 'job', jobId],
    queryFn: () => apiGet<DemoJob>(`/api/demo/jobs/${jobId}`),
    enabled: !!jobId,
    refetchInterval: (query) => {
      const s = query.state.data?.status
      return s && ['completed', 'failed', 'cancelled'].includes(s) ? false : 1500
    },
  })
}

export function useStartDemoRun() {
  return useMutation({
    mutationFn: (body: { condition: string; question_id?: number; custom?: { title: string; body: string; tags: string } }) =>
      apiPost<{ job_id: string; question_id: number }>('/api/demo/run', body),
  })
}

export interface EvalBody {
  condition: string
  question_id: number
  demo_run_id?: string | null
  judges: string[]
  metrics: EvalMetric[]
  confirm_usd?: number
}

export function useEvalPlan() {
  return useMutation({ mutationFn: (body: EvalBody) => apiPost<EvalPlan>('/api/demo/evaluate/plan', body) })
}

export function useStartEvaluation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: EvalBody) => apiPost<{ job_id: string; plan: EvalPlan }>('/api/demo/evaluate', body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['demo', 'records'] }),
  })
}

export function useConsistency() {
  return useQuery({ queryKey: ['demo', 'consistency'], queryFn: () => apiGet<ConsistencySummary>('/api/demo/consistency') })
}

export function useConsistencyItem(condition: string, questionId: number, enabled: boolean) {
  return useQuery({
    queryKey: ['demo', 'consistency-item', condition, questionId],
    queryFn: () => apiGet<ConsistencyItem>('/api/demo/consistency/item', { condition, question_id: questionId }),
    enabled,
  })
}
