import { describe, expect, it } from 'vitest'
import { attendanceStatsItems } from '@/utils/attendance-stats'

describe('attendance statistics response', () => {
  it('maps documented fields without inventing values', () => {
    expect(attendanceStatsItems({ should: '176', lateCount: '0' })).toEqual([
      { key: 'should', label: '应出勤', value: '176', unit: '小时' },
      { key: 'lateCount', label: '迟到次数', value: '0', unit: '次' }
    ])
  })
  it('retains a supplied items array and rejects malformed responses', () => {
    const items = [{ label: '自定义', value: 0 }]
    expect(attendanceStatsItems({ items })).toBe(items)
    expect(attendanceStatsItems(null)).toBeNull()
    expect(attendanceStatsItems({ items: 'invalid' })).toBeNull()
  })
})
