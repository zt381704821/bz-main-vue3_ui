import { describe, expect, it } from 'vitest'
import { calcDistance, isValidCoordinate, isWithinRange } from '../geo'

// 武汉某打卡点（GCJ-02）
const POINT = { latitude: 30.50051, longitude: 114.431128, validRange: 500 }

describe('isValidCoordinate', () => {
  it('接受合法的纬度经度组合', () => {
    expect(isValidCoordinate(30.50051, 114.431128)).toBe(true)
    expect(isValidCoordinate(0, 0)).toBe(true)
    expect(isValidCoordinate(90, 180)).toBe(true)
    expect(isValidCoordinate(-90, -180)).toBe(true)
  })

  it('拒绝经纬度颠倒（latitude=114.431128 超出 ±90）', () => {
    expect(isValidCoordinate(114.431128, 30.50051)).toBe(false)
  })

  it('拒绝空值与非数字', () => {
    expect(isValidCoordinate(null, 114.431128)).toBe(false)
    expect(isValidCoordinate(undefined, undefined)).toBe(false)
    expect(isValidCoordinate('', '')).toBe(false)
    expect(isValidCoordinate('abc', 114.431128)).toBe(false)
  })
})

describe('calcDistance', () => {
  it('同一点距离为 0 米', () => {
    expect(calcDistance(30.50051, 114.431128, 30.50051, 114.431128)).toBe(0)
  })

  it('纬度差 0.01° 约 1113 米', () => {
    expect(calcDistance(30.51051, 114.431128, 30.50051, 114.431128)).toBe(1113)
  })

  it('北纬 30.5° 处经度差 0.01° 约 959 米', () => {
    expect(calcDistance(30.50051, 114.441128, 30.50051, 114.431128)).toBe(959)
  })

  it('距离与参数顺序无关', () => {
    const a = calcDistance(30.50051, 114.431128, 30.51051, 114.431128)
    const b = calcDistance(30.51051, 114.431128, 30.50051, 114.431128)
    expect(a).toBe(b)
  })

  it('经纬度顺序颠倒时返回 -1，而不是几千公里的假距离', () => {
    expect(calcDistance(114.431128, 30.50051, 30.50051, 114.431128)).toBe(-1)
  })

  it('打卡点坐标非法时返回 -1', () => {
    expect(calcDistance(30.50051, 114.431128, 114.431128, 30.50051)).toBe(-1)
  })
})

describe('isWithinRange 签到范围判定', () => {
  it('同一点在有效半径内', () => {
    expect(isWithinRange(30.50051, 114.431128, POINT)).toBe(true)
    expect(isWithinRange(30.50051, 114.431128, POINT, 500)).toBe(true)
  })

  it('约 288 米时，半径 500 米通过、半径 200 米不通过', () => {
    const lat = 30.50051
    const lng = 114.434128
    expect(calcDistance(lat, lng, POINT.latitude, POINT.longitude)).toBe(288)
    expect(isWithinRange(lat, lng, POINT)).toBe(true)
    expect(isWithinRange(lat, lng, { ...POINT, validRange: 200 })).toBe(false)
  })

  it('超出 validRange 判定失败（约 959 米 > 500 米）', () => {
    expect(isWithinRange(30.50051, 114.441128, POINT)).toBe(false)
  })

  it('validRange 缺失或为 0 时回退默认半径', () => {
    const near = { latitude: 30.50051, longitude: 114.434128 }
    expect(isWithinRange(30.50051, 114.434128, near, 500)).toBe(true)
    expect(isWithinRange(30.50051, 114.434128, { ...near, validRange: 0 }, 500)).toBe(true)
    expect(isWithinRange(30.50051, 114.434128, { ...near, validRange: 0 }, 100)).toBe(false)
  })

  it('坐标异常或点位缺失时判定失败', () => {
    expect(isWithinRange(114.431128, 30.50051, POINT)).toBe(false)
    expect(isWithinRange(30.50051, 114.431128, null)).toBe(false)
    expect(isWithinRange(30.50051, 114.431128, { latitude: 114.431128, longitude: 30.50051 })).toBe(false)
  })
})
