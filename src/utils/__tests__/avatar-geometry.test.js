import { describe, expect, it } from 'vitest'
import { avatarGeometry } from '@/utils/avatar-geometry'

describe('avatar crop geometry', () => {
  it('preserves aspect ratio and fits a centered square selection', () => {
    const a = avatarGeometry(800, 400, 320)
    expect(a.width).toBe(320)
    expect(a.height).toBe(160)
    expect(a.cropWidth).toBe(a.cropHeight)
    expect(a.left + a.cropWidth + a.right).toBe(a.width)
    expect(a.top + a.cropHeight + a.bottom).toBe(a.height)
  })
  it('handles portrait images and rejects invalid dimensions', () => {
    const a = avatarGeometry(300, 600, 300)
    expect(a.width).toBe(150)
    expect(a.height).toBe(300)
    expect(a.cropWidth).toBe(a.cropHeight)
    expect(avatarGeometry(0, 400, 300)).toBeNull()
  })
})
