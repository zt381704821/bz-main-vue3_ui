import { beforeEach, describe, expect, it, vi } from 'vitest'
import { getEmployeeId } from '@/utils/common'

beforeEach(() => {
  globalThis.uni = {
    getStorageSync: vi.fn()
  }
})

describe('getEmployeeId', () => {
  it('prefers the persisted employee database id', () => {
    uni.getStorageSync.mockReturnValueOnce(42)
    expect(getEmployeeId(7)).toBe(42)
  })

  it('never substitutes the employee pin for the database id', () => {
    uni.getStorageSync.mockReturnValueOnce('')
    expect(getEmployeeId(7)).toBe(7)
    expect(uni.getStorageSync).toHaveBeenCalledTimes(1)
  })
})
