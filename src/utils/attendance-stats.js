const fields = [
  ['should', '应出勤', '小时'], ['actual', '实际出勤', '小时'], ['valid', '有效出勤', '小时'],
  ['late', '迟到时长', '分钟'], ['lateCount', '迟到次数', '次'], ['early', '早退时长', '分钟'],
  ['earlyCount', '早退次数', '次'], ['absent', '旷工', '天'], ['lackCard', '缺卡', '次'],
  ['otUsual', '工作日加班', '小时'], ['otRest', '休息日加班', '小时'], ['otHoliday', '节假日加班', '小时'],
  ['leave', '请假', '天'], ['out', '外出', '次'], ['trip', '出差', '次'], ['signCount', '签到', '次']
]

export function attendanceStatsItems(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) return null
  if (Object.prototype.hasOwnProperty.call(data, 'items')) return Array.isArray(data.items) ? data.items : null
  return fields.filter(([key]) => data[key] !== undefined && data[key] !== null && data[key] !== '')
    .map(([key, label, unit]) => ({ key, label, value: data[key], unit }))
}
