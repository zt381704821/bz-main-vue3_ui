/**
 * 访客模块公共字典 / 状态 / 类型映射
 * 所有访客页面统一引用此处，确保「字段、类型、状态文案」与对接文档完全一致。
 */

// 访客类型（§4.1）
export const VISITOR_TYPES = [
  { value: '1', label: '普通访客' },
  { value: '2', label: '商务访客' },
  { value: '3', label: '服务访客' },
  { value: '4', label: '其他' }
]

// 证件类型（§4.2）
export const ID_TYPES = [
  { value: 'ID_CARD_2', label: '二代身份证' },
  { value: 'ID_CARD_1', label: '一代身份证' },
  { value: 'DRIVER_LICENSE', label: '驾驶证' },
  { value: 'PASSPORT', label: '护照' },
  { value: 'HK_MACAO_PASS', label: '港澳通行证' },
  { value: 'TW_COMPATRIOT', label: '台胞证' },
  { value: 'OTHER', label: '其他' }
]

// 审批方式（§4.1）
const APPROVAL_MODE = {
  '1': '需要审批',
  '2': '自动通过'
}

// 预约状态（§4.3）
const APPOINTMENT_STATUS = {
  '0': '草稿',
  '1': '已提交',
  '2': '待来访',
  '4': '已变更',
  '5': '已取消',
  '6': '已签到',
  '7': '已完成',
  '8': '已过期',
  '9': '审批驳回'
}

// 预约状态：已签到（用于展示二维码等签到后能力）
export const STATUS_CHECKED_IN = '6'

// 审批状态（§4.3）
const APPROVAL_STATUS = {
  '0': '草稿',
  '1': '待审批',
  '2': '已通过',
  '3': '已驳回',
  '4': '已取消',
  '5': '已作废',
  '6': '已终止'
}

// 登记状态（§4.3）
const REGISTER_STATUS = {
  '0': '待登记',
  '1': '已签到',
  '2': '访问中',
  '3': '已签离',
  '4': '异常',
  '5': '强制结束',
  '6': '超时未签离',
  '7': '审批驳回'
}

// 申请来源（§4.4）
const APPLY_SOURCE = {
  '1': '访客申请',
  '2': '被访人代申请',
  '3': '前台代申请',
  '4': '管理员代申请'
}

// 登记来源（§4.4）
const REGISTER_SOURCE = {
  '1': '预约登记',
  '2': '现场登记',
  '3': '团体签到'
}

// 通用取值：map[value] -> label，未命中返回默认值或原值
function labelOf(map, val, def) {
  const key = String(val)
  if (map && map[key] !== undefined) return map[key]
  return def !== undefined ? def : key
}

export function visitorTypeLabel(v) { return labelOf(VISITOR_TYPES_MAP(), v, v) }
function VISITOR_TYPES_MAP() {
  const m = {}
  VISITOR_TYPES.forEach((i) => { m[i.value] = i.label })
  return m
}
export function idTypeLabel(v) {
  const m = {}
  ID_TYPES.forEach((i) => { m[i.value] = i.label })
  return labelOf(m, v, v)
}
export function appointmentStatusLabel(v) { return labelOf(APPOINTMENT_STATUS, v, v) }
export function approvalStatusLabel(v) { return labelOf(APPROVAL_STATUS, v, v) }
export function registerStatusLabel(v) { return labelOf(REGISTER_STATUS, v, v) }
export function approvalModeLabel(v) { return labelOf(APPROVAL_MODE, v, v) }
export function applySourceLabel(v) { return labelOf(APPLY_SOURCE, v, v) }
export function registerSourceLabel(v) { return labelOf(REGISTER_SOURCE, v, v) }

// 状态 -> 样式类（用于列表/详情展示，绿色=正常/通过，橙色=待处理，红色=驳回/取消/异常，灰色=其它）
export function statusClass(type, val) {
  const v = String(val)
  if (type === 'appointment') {
    if (['2', '6', '7'].indexOf(v) >= 0) return 'st-normal'
    if (['1'].indexOf(v) >= 0) return 'st-warn'
    if (['5', '8', '9'].indexOf(v) >= 0) return 'st-danger'
    return 'st-muted'
  }
  if (type === 'approval') {
    if (v === '2') return 'st-normal'
    if (v === '1') return 'st-warn'
    if (['3', '4', '5', '6'].indexOf(v) >= 0) return 'st-danger'
    return 'st-muted'
  }
  if (type === 'register') {
    if (['1', '2', '3'].indexOf(v) >= 0) return 'st-normal'
    if (['4', '5', '6', '7'].indexOf(v) >= 0) return 'st-danger'
    return 'st-muted'
  }
  return 'st-muted'
}
