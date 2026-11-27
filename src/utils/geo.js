/**
 * 考勤签到定位计算工具（GCJ-02 坐标直接参与计算，不做坐标系转换）
 * 固定使用 WGS84 赤道半径，与原签到页算法保持一致。
 */
const EARTH_RADIUS = 6378137

/** 经纬度是否合法：纬度 ±90、经度 ±180，且均为有限数字 */
export function isValidCoordinate(lat, lng) {
  const la = Number(lat)
  const ln = Number(lng)
  return Number.isFinite(la) && Number.isFinite(ln) && Math.abs(la) <= 90 && Math.abs(ln) <= 180
}

/**
 * 两点球面距离（米），Haversine 公式
 * 任一坐标非法（例如经纬度顺序颠倒导致 latitude=114）时返回 -1，
 * 避免把错误数据算成几千公里的假距离后展示给用户。
 */
export function calcDistance(lat1, lng1, lat2, lng2) {
  if (!isValidCoordinate(lat1, lng1) || !isValidCoordinate(lat2, lng2)) return -1
  const radLat1 = (Number(lat1) * Math.PI) / 180
  const radLat2 = (Number(lat2) * Math.PI) / 180
  const a = radLat1 - radLat2
  const b = (Number(lng1) * Math.PI) / 180 - (Number(lng2) * Math.PI) / 180
  const s = 2 * Math.asin(Math.sqrt(
    Math.sin(a / 2) * Math.sin(a / 2) +
    Math.cos(radLat1) * Math.cos(radLat2) * Math.sin(b / 2) * Math.sin(b / 2)
  ))
  return Math.round(s * EARTH_RADIUS)
}

/**
 * 当前位置是否在打卡点有效半径内
 * @param {Number} lat 当前纬度
 * @param {Number} lng 当前经度
 * @param {{ latitude: Number, longitude: Number, validRange?: Number }} point 打卡点
 * @param {Number} defaultRange validRange 缺失时的默认半径（米）
 */
export function isWithinRange(lat, lng, point, defaultRange = 500) {
  if (!point) return false
  const distance = calcDistance(lat, lng, point.latitude, point.longitude)
  if (distance < 0) return false
  const range = Number(point.validRange)
  const validRange = Number.isFinite(range) && range > 0 ? range : defaultRange
  return distance <= validRange
}
