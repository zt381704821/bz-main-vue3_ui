/** Location is unknown until both a sign point and a measured distance exist. */
export function signLocationState({ loading, configured, distance, inRange }) {
  if (loading) return { status: '正在获取签到位置', action: '正在获取位置' }
  if (!configured) return { status: '签到配置不可用', action: '暂无法签到' }
  if (!Number.isFinite(distance) || distance < 0) return { status: '位置未获取，请重试', action: '暂无法签到' }
  return inRange
    ? { status: '已在签到范围内', action: '点击签到' }
    : { status: '未在签到范围内', action: '不在签到范围' }
}
