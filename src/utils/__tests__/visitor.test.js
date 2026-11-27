import { describe, expect, it } from 'vitest'
import {
  appointmentStatusLabel,
  registerStatusLabel,
  statusClass
} from '@/utils/visitor'

describe('visitor status helpers', () => {
  it('returns business labels for known status values', () => {
    expect(appointmentStatusLabel('2')).toBe('待来访')
    expect(registerStatusLabel('3')).toBe('已签离')
  })

  it('preserves unknown values for forward compatibility', () => {
    expect(appointmentStatusLabel('99')).toBe('99')
  })

  it('maps status domains to semantic tones', () => {
    expect(statusClass('appointment', '2')).toBe('st-normal')
    expect(statusClass('approval', '1')).toBe('st-warn')
    expect(statusClass('register', '4')).toBe('st-danger')
    expect(statusClass('unknown', '1')).toBe('st-muted')
  })
})
