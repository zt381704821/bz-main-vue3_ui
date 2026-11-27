import { http as request } from '@/utils/http'
import { getEmployeeId } from '@/utils/common'

// 申请类型（文档 §4.9：GET /wxApi/v1/attendance/apply/types）
export function getApplyTypes(params) {
  return request({
    url: '/wxApi/v1/attendance/apply/types',
    method: 'get',
    params: params
  })
}

// 提交申请（文档 §4.9：POST /wxApi/v1/attendance/apply）
export function submitApply(data, options) {
  return request({
    url: '/wxApi/v1/attendance/apply',
    method: 'post',
    data: Object.assign({ employeeId: getEmployeeId() }, data || {}),
    timeout: (options && options.timeout) || 60000
  })
}

// 申请列表（文档 §4.10：GET /wxApi/v1/attendance/apply/list）
// scope：mine=我的申请（默认）/ approve=我的审批（待办）
// status：pending / approved / rejected / cancelled
export function getApplyList(params, silent) {
  return request({
    url: '/wxApi/v1/attendance/apply/list',
    method: 'get',
    params: params,
    silent: silent === true
  })
}

// 申请详情（文档 §4.11：GET /wxApi/v1/attendance/apply/{id}）
export function getApplyDetail(id, params) {
  return request({
    url: '/wxApi/v1/attendance/apply/' + id,
    method: 'get',
    params: params
  })
}

// 撤销申请（文档 §4.12：POST /wxApi/v1/attendance/apply/{id}/cancel）
export function cancelApply(id, data) {
  return request({
    url: '/wxApi/v1/attendance/apply/' + id + '/cancel',
    method: 'post',
    data: Object.assign({ employeeId: getEmployeeId() }, data || {})
  })
}

// 审批通过（文档 §4.13：POST /wxApi/v1/attendance/apply/{id}/approve）
export function approveApply(id, data) {
  return request({
    url: '/wxApi/v1/attendance/apply/' + id + '/approve',
    method: 'post',
    // §1.3.3：employeeId 为 POST Body 必填身份字段
    data: Object.assign({ employeeId: getEmployeeId() }, data || {})
  })
}

// 审批拒绝 / 驱回（文档 §4.14：POST /wxApi/v1/attendance/apply/{id}/reject）
export function rejectApply(id, data) {
  return request({
    url: '/wxApi/v1/attendance/apply/' + id + '/reject',
    method: 'post',
    // §4.14：remark 必填（拒绝原因）
    data: Object.assign({ employeeId: getEmployeeId() }, data || {})
  })
}
