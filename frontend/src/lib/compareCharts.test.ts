// Run with: node --test src/lib/compareCharts.test.ts   (from frontend/)
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { boxStats, chartConditions, hallCounts, labelShare, severityShares, wilson } from './compareCharts.ts'

test('conditions follow the fixed order, not the selection order', () => {
  const c = chartConditions([{ id: 'x', key: 'C-Acc+Vote' }, { id: 'y', key: 'A' }, { id: 'z', key: 'B' }])
  assert.deepEqual(c.map((x) => x.name), ['A', 'B', 'C-Acc+Vote'])
})

test('hallucination counts and severity use the non-ABSTAIN denominator', () => {
  const d = { FAKTUAL: 259, ABSTAIN: 65, HALUSINASI_PENUH: 45, HALUSINASI_SEBAGIAN: 15 }
  assert.deepEqual(hallCounts(d), { k: 60, n: 319 })
  const s = severityShares(d)!
  assert.ok(Math.abs(s.partial + s.full - (100 * 60) / 319) < 1e-9)
  assert.equal(severityShares({ ABSTAIN: 5 }), null)
})

test('label share is a percentage of the whole distribution', () => {
  assert.equal(labelShare({ a: 1, b: 3 }, 'b'), 75)
  assert.equal(labelShare({}, 'b'), null)
})

test('wilson interval brackets the rate and is null without data', () => {
  const [lo, hi] = wilson(60, 319)!
  assert.ok(lo < 60 / 319 && hi > 60 / 319 && lo > 0.14 && hi < 0.24)
  assert.equal(wilson(0, 0), null)
})

test('box stats: mean, median and outliers', () => {
  const b = boxStats([1, 2, 3, 4, 100, null])!
  assert.equal(b.n, 5)
  assert.equal(b.median, 3)
  assert.deepEqual(b.outliers, [100])
  assert.equal(boxStats([]), null)
})
