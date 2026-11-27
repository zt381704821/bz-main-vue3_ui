import { describe, expect, it } from 'vitest'
import { signLocationState } from '../sign-location-state'

describe('sign location display', () => {
  it('never labels an unknown location as outside the range', () => {
    expect(signLocationState({ loading: true, configured: false, distance: -1 }).status).toBe('正在获取签到位置')
    expect(signLocationState({ loading: false, configured: false, distance: -1 }).status).toBe('签到配置不可用')
    expect(signLocationState({ loading: false, configured: true, distance: -1 }).status).toBe('位置未获取，请重试')
  })
  it('distinguishes a measured position inside and outside the range', () => {
    expect(signLocationState({ configured: true, distance: 2, inRange: true }).action).toBe('点击签到')
    expect(signLocationState({ configured: true, distance: 600, inRange: false }).status).toBe('未在签到范围内')
  })
})
