/**
 * 考勤申请记录 —— 展示字段构建工具
 *
 * 后端返回两类数据：
 *   1) 主表字段：startTime / endTime / leaveTypeName / remark ... （部分类型存在 start=end 的情况）
 *   2) formFields：按表单定义下发的字段（label/value/readonly），最贴近业务
 *
 * 策略：以 formFields 中「非只读」字段为准；其值为空时按字段名回退到主表同名时间字段，
 *       两者都空才显示占位符 —。
 */

/** 空值判断（0 视为有值） */
function isEmpty(v) {
  return v === null || v === undefined || v === ''
}

/** 附件字段判断：后端表单定义为 image，兼容历史 file（附件由页面单独以按钮/图片展示） */
export function isFileField(f) {
  return !!f && (f.type === 'image' || f.type === 'file')
}

/**
 * formFields 值为空时，按字段名回退主表字段
 * starttime / start_time / startDatetime → startTime
 * endtime   / end_time   / endDatetime   → endTime
 * sign_time / clockDatetime              → startTime（补卡类）
 */
function fallbackValue(field, item) {
  const key = String(field || '').toLowerCase().replace(/_/g, '')
  if (!key) return ''
  if (key.indexOf('start') === 0) return item.startTime || ''
  if (key.indexOf('end') === 0) return item.endTime || ''
  if (key.indexOf('sign') === 0 || key.indexOf('clock') === 0) return item.startTime || ''
  return ''
}

/**
 * 业务字段行（不含单号/备注/拒绝原因）
 * @param {Object} item 申请记录
 * @returns {Array<{label:String, value:String}>}
 */
export function buildBizRows(item) {
  const rows = []
  if (!item) return rows

  // 排除附件字段：其 value 是文件路径，需由页面拼域名后以图片/按钮展示，不能当文本渲染
  const biz = (item.formFields || []).filter(f => !f.readonly && !isFileField(f))
  if (biz.length) {
    biz.forEach(f => {
      // 类型字段用主表中文名展示，避免表单下发的是 ID
      if (item.leaveTypeName && /类型/.test(f.label || '')) return
      const raw = isEmpty(f.value) ? fallbackValue(f.field, item) : f.value
      rows.push({ label: f.label || f.field, value: isEmpty(raw) ? '—' : raw })
    })
  } else {
    if (item.startTime) rows.push({ label: '开始时间', value: item.startTime })
    if (item.endTime) rows.push({ label: '结束时间', value: item.endTime })
  }
  return rows
}

/**
 * 列表展示行（业务字段 + 备注 + 拒绝原因）
 * @param {Object} item 申请记录
 * @returns {Array<{label:String, value:String, reject:Boolean}>}
 */
export function buildApplyRows(item) {
  const rows = []
  if (!item) return rows

  if (item.applicationNo) rows.push({ label: '单号', value: item.applicationNo })
  if (item.leaveTypeName) rows.push({ label: '假期类型', value: item.leaveTypeName })

  buildBizRows(item).forEach(r => rows.push(r))

  if (item.remark) rows.push({ label: '备注', value: item.remark })
  if (item.rejectReason) rows.push({ label: '拒绝原因', value: item.rejectReason, reject: true })
  return rows
}
