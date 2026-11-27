import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  getLoadingDepth,
  hideLoading,
  resetLoading,
  showLoading,
  withLoading
} from '@/utils/loading'

beforeEach(() => {
  globalThis.uni = {
    showLoading: vi.fn(),
    hideLoading: vi.fn((options = {}) => {
      if (options.complete) options.complete()
    })
  }
  resetLoading()
  vi.clearAllMocks()
})

describe('loading service', () => {
  it('uses reference counting for concurrent operations', async () => {
    showLoading({ title: '第一次' })
    showLoading({ title: '第二次' })

    expect(getLoadingDepth()).toBe(2)
    expect(uni.showLoading).toHaveBeenCalledTimes(1)

    await hideLoading()
    expect(uni.hideLoading).not.toHaveBeenCalled()

    await hideLoading()
    expect(getLoadingDepth()).toBe(0)
    expect(uni.hideLoading).toHaveBeenCalledTimes(1)
  })

  it('ignores orphan hide calls', async () => {
    await hideLoading()
    expect(uni.hideLoading).not.toHaveBeenCalled()
  })

  it('always releases loading after task failure', async () => {
    await expect(withLoading(
      () => Promise.reject(new Error('failed')),
      { title: '处理中' }
    )).rejects.toThrow('failed')

    expect(getLoadingDepth()).toBe(0)
    expect(uni.hideLoading).toHaveBeenCalledTimes(1)
  })
})
