import { describe, expect, it } from 'vitest'
import { createLatestRequest } from '../latest-request'

describe('latest request coordination', () => {
  it('ignores late success and failure from an earlier search', async () => {
    const gate = createLatestRequest()
    const first = gate.begin()
    const second = gate.begin()
    const state = []
    async function finish(id, outcome) {
      await Promise.resolve()
      if (gate.isCurrent(id)) state.push(outcome)
    }
    await finish(second, 'new results')
    await finish(first, 'old error')
    expect(state).toEqual(['new results'])
  })
  it('accepts the latest request after a retry', () => {
    const gate = createLatestRequest()
    const failed = gate.begin()
    const retry = gate.begin()
    expect(gate.isCurrent(failed)).toBe(false)
    expect(gate.isCurrent(retry)).toBe(true)
  })
})
