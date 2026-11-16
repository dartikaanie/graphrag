// Run with: node --test src/lib/commonDenominator.test.ts   (from frontend/; Node 22.6+ strips the types itself)
import assert from 'node:assert/strict'
import { test } from 'node:test'

import {
  COMMON_TOOLTIP, commonAvailability, commonCells, effectiveMode, fmtOnS, fmtRate, hallucinatedAndAbstain, labelFromConfig,
  orderedLabels,
} from './commonDenominator.ts'

const RUNS = {
  A: { run_id: 'A-1' },
  B: { run_id: 'B-1' },
  'C-Acc': { run_id: 'CA-1' },
  'C-Acc+Vote': { run_id: 'CV-1' },
}

test('Common is enabled only when all four conditions are selected', () => {
  const all = commonAvailability(['CV-1', 'A-1', 'B-1', 'CA-1'], RUNS)
  assert.equal(all.enabled, true)
  assert.equal(all.reason, null)
  const three = commonAvailability(['A-1', 'B-1', 'CA-1'], RUNS)
  assert.equal(three.enabled, false)
  assert.match(three.reason ?? '', /Missing: C-Acc\+Vote/)
  const other = commonAvailability(['A-1', 'B-1', 'CA-1', 'X-9'], RUNS)
  assert.equal(other.enabled, false)
})

test('a missing data payload disables Common', () => {
  assert.equal(commonAvailability(['A-1'], undefined).enabled, false)
})

test('the toggle falls back to Own when Common is not available', () => {
  const on = commonAvailability(['A-1', 'B-1', 'CA-1', 'CV-1'], RUNS)
  const off = commonAvailability(['A-1'], RUNS)
  assert.equal(effectiveMode('common', on), 'common')
  assert.equal(effectiveMode('common', off), 'own')
  assert.equal(effectiveMode('own', on), 'own')
})

test('columns follow the order of the selected runs', () => {
  const a = commonAvailability(['CV-1', 'A-1', 'B-1', 'CA-1'], RUNS)
  assert.deepEqual(orderedLabels(['CV-1', 'A-1', 'B-1', 'CA-1'], a.labelByRunId), ['C-Acc+Vote', 'A', 'B', 'C-Acc'])
})

test('rates are shown as percentages with two decimals; no inferential wording in the tooltip', () => {
  assert.equal(fmtRate(0.2230215827), '22.30%')
  assert.equal(fmtRate(null), '—')
  assert.equal(COMMON_TOOLTIP, 'S = questions not ABSTAIN in B, C-Acc and C-Acc+Vote. Descriptive only.')
  assert.doesNotMatch(COMMON_TOOLTIP, /p-value|significan|interval/i)
})

const DATA = {
  available: true,
  n_S: 278,
  runs: { A: { run_id: 'A-1', run_file: '' }, B: { run_id: 'B-1', run_file: '' }, 'C-Acc': { run_id: 'CA-1', run_file: '' }, 'C-Acc+Vote': { run_id: 'CV-1', run_file: '' } },
  S_panel: {
    A: { hallucinated: 62, n: 278, rate_common_denominator: 62 / 278 },
    B: { hallucinated: 69, n: 278, rate_common_denominator: 69 / 278 },
    'C-Acc': { hallucinated: 55, n: 278, rate_common_denominator: 55 / 278 },
    'C-Acc+Vote': { hallucinated: 49, n: 278, rate_common_denominator: 49 / 278 },
  },
} as never

const FOUR = [
  { id: 'A-1', label: 'A' as const }, { id: 'B-1', label: 'B' as const },
  { id: 'CA-1', label: 'C-Acc' as const }, { id: 'CV-1', label: 'C-Acc+Vote' as const },
]

test('conditions are matched by run config, not by display label', () => {
  assert.equal(labelFromConfig('A'), 'A')
  assert.equal(labelFromConfig('B', false, false), 'B')
  assert.equal(labelFromConfig('C', true, false), 'C-Acc')
  assert.equal(labelFromConfig('C', false, true), 'C-Acc+Vote')
  assert.equal(labelFromConfig('C', false, false), null) // the C-v2 reference
  assert.equal(labelFromConfig('C', true, true), null)
  assert.equal(labelFromConfig('D'), null)
})

test('with the four runs the rate on S is 22.30 / 24.82 / 19.78 / 17.63 over |S| = 278, lowest highlighted', () => {
  const c = commonCells(FOUR, DATA)
  assert.equal(c.enabled, true)
  assert.equal(c.nS, 278)
  assert.deepEqual(['A-1', 'B-1', 'CA-1', 'CV-1'].map((id) => fmtRate(c.byRun[id].rate)), ['22.30%', '24.82%', '19.78%', '17.63%'])
  assert.equal(fmtOnS(c.byRun['CV-1']), '17.63% (49/278)')
  assert.deepEqual([...c.lowest], ['CV-1'])
})

test('with fewer than four runs (or a different run of a condition) every NEW cell is n/a', () => {
  const three = commonCells(FOUR.slice(0, 3), DATA)
  assert.equal(three.enabled, false)
  assert.deepEqual(three.byRun, {})
  assert.equal(fmtOnS(three.byRun['A-1']), 'n/a (needs all four runs)')
  const otherB = commonCells([FOUR[0], { id: 'B-2', label: 'B' }, FOUR[2], FOUR[3]], DATA)
  assert.equal(otherB.enabled, false)
  assert.equal(commonCells(FOUR, undefined).enabled, false)
})

test('hallucinated and ABSTAIN counts come from the panel label distribution; existing figures are not altered', () => {
  const d = { FAKTUAL: 259, HALUSINASI_SEBAGIAN: 15, HALUSINASI_PENUH: 45, ABSTAIN: 65 }
  assert.deepEqual(hallucinatedAndAbstain(d), { hallucinated: 60, abstain: 65 })
  assert.deepEqual(hallucinatedAndAbstain(undefined), { hallucinated: 0, abstain: 0 })
})
