import { http as request } from '@/utils/http'
import { getToken } from '@/utils/auth'

/**
 * 访客小程序接口（设计契约：小程序访客模块对接详细文档）
 * 统一前缀：/wxApi/v1/visitor
 *
 * 两种身份：
 *  - 外部访客：不登录，每次请求前重新 wx.login() 拿新 code，通过 X-Wx-Code 头携带；禁止带 Authorization。
 *  - 员工：沿用现有员工登录 Token，通过 Authorization: Bearer {token} 携带；禁止带 X-Wx-Code。
 * 两种凭证同时存在或均不存在时，服务端拒绝（由后端保证）。
 */

// 仅开发环境记录请求阶段和路径，不输出请求头、表单或响应数据。
function vlog(tag, url, _payload) {
  if (!import.meta.env.DEV) return
  // eslint-disable-next-line no-console
  console.debug(`[访客API][${tag}] ${url}`)
}

// 获取微信登录 code（外部访客每次接口调用前都必须重新获取，code 仅可用一次）
export function wxLoginCode() {
  return new Promise((resolve, reject) => {
    // #ifdef MP-WEIXIN
    uni.login({
      provider: 'weixin',
      success: (res) => {
        resolve(res.code || '')
      },
      fail: (err) => reject(err)
    })
    // #endif
    // #ifndef MP-WEIXIN
    resolve('')
    // #endif
  })
}

// 当前是否为员工身份（携带 Token）
export function isStaff() {
  return !!getToken()
}

/**
 * 解析请求头：
 *  - 员工：不设 isToken:false，由 request 自动注入 Authorization。
 *  - 外部访客：isToken:false 禁止注入 Authorization，并强制带上 X-Wx-Code。
 * @param {Object} extra 额外头
 * @param {string} wxCode 外部访客的微信登录 code
 */
function visitorHeaders(extra = {}, wxCode) {
  const header = Object.assign({}, extra)
  if (isStaff()) {
    // 员工：走默认 Authorization 注入，不要 X-Wx-Code
    delete header['X-Wx-Code']
  } else {
    // 外部访客：禁止 Authorization，要求带 X-Wx-Code
    header.isToken = false
    header['X-Wx-Code'] = wxCode || ''
  }
  return header
}

// 6. 查询被访人（外部访客带 X-Wx-Code；员工带 Token；查询范围相同）
export function getHosts(params = {}, opts = {}) {
  const header = visitorHeaders({}, opts.wxCode)
  vlog('获取', '/wxApi/v1/visitor/hosts', params)
  return request({
    url: '/wxApi/v1/visitor/hosts',
    method: 'get',
    params,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/hosts', res && res.data)
    return res
  })
}

// 7. 提交预约（外部访客本人预约 / 员工代预约，请求体相同）
export function submitAppointment(data, opts = {}) {
  const header = visitorHeaders({ 'Content-Type': 'application/json' }, opts.wxCode)
  vlog('推送', '/wxApi/v1/visitor/appointments', { data, header })
  return request({
    url: '/wxApi/v1/visitor/appointments',
    method: 'post',
    data,
    noEmployeeId: true,
    // 带访客照片时 body 为 base64，体积较大，放宽超时
    timeout: 60000,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/appointments', res && res.data)
    return res
  })
}

// 外部访客绑定已有访客档案（仅外部访客，X-Wx-Code）
export function bindVisitor(data = {}, opts = {}) {
  const header = visitorHeaders({ 'Content-Type': 'application/json' }, opts.wxCode)
  // 日志脱敏：证件号不打印（文档 §2.3）
  vlog('推送', '/wxApi/v1/visitor/bind', { idType: data.idType, idNo: '***' })
  return request({
    url: '/wxApi/v1/visitor/bind',
    method: 'post',
    data,
    noEmployeeId: true,
    passThrough401: true,
    silent: opts.silent === true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/bind', res && res.data)
    return res
  })
}

// 8. 外部访客查询本人预约
export function getMyAppointments(params = {}, opts = {}) {
  const header = visitorHeaders({}, opts.wxCode)
  vlog('获取', '/wxApi/v1/visitor/appointments', params)
  return request({
    url: '/wxApi/v1/visitor/appointments',
    method: 'get',
    params,
    noEmployeeId: true,
    // 401（code 失效 / 未绑定档案）交由页面处理，不弹登录过期提示
    passThrough401: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/appointments', res && res.data)
    return res
  })
}

// 9. 查询预约详情（外部访客 / 员工共用，按身份做资源归属校验）
export function getAppointmentDetail(id, opts = {}) {
  const header = visitorHeaders({}, opts.wxCode)
  vlog('获取', `/wxApi/v1/visitor/appointments/${id}`, { id })
  return request({
    url: '/wxApi/v1/visitor/appointments/' + id,
    method: 'get',
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', `/wxApi/v1/visitor/appointments/${id}`, res && res.data)
    return res
  })
}

// 10. 取消预约（外部访客本人 / 员工本人提交的代预约）
export function cancelAppointment(id, data = {}, opts = {}) {
  const header = visitorHeaders({ 'Content-Type': 'application/json' }, opts.wxCode)
  vlog('推送', `/wxApi/v1/visitor/appointments/${id}/cancel`, { id, data, header })
  return request({
    url: '/wxApi/v1/visitor/appointments/' + id + '/cancel',
    method: 'post',
    data,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', `/wxApi/v1/visitor/appointments/${id}/cancel`, res && res.data)
    return res
  })
}

// 11. 员工查询本人作为被访人的预约
export function getReceivedAppointments(params = {}) {
  const header = visitorHeaders({})
  vlog('获取', '/wxApi/v1/visitor/appointments/received', params)
  return request({
    url: '/wxApi/v1/visitor/appointments/received',
    method: 'get',
    params,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/appointments/received', res && res.data)
    return res
  })
}

// 12. 员工查询本人提交的代预约
export function getSubmittedAppointments(params = {}) {
  const header = visitorHeaders({})
  vlog('获取', '/wxApi/v1/visitor/appointments/submitted', params)
  return request({
    url: '/wxApi/v1/visitor/appointments/submitted',
    method: 'get',
    params,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/appointments/submitted', res && res.data)
    return res
  })
}

// 13. 员工查询本人作为被访人的登记记录
export function getRegisters(params = {}) {
  const header = visitorHeaders({})
  vlog('获取', '/wxApi/v1/visitor/registers', params)
  return request({
    url: '/wxApi/v1/visitor/registers',
    method: 'get',
    params,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/registers', res && res.data)
    return res
  })
}

// 14.1 员工查询本人可办理审批待办（待我审批，仅员工 Token）
export function getApprovalTasks(params = {}) {
  const header = visitorHeaders({})
  vlog('获取', '/wxApi/v1/visitor/approvalTasks', params)
  return request({
    url: '/wxApi/v1/visitor/approvalTasks',
    method: 'get',
    params,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/approvalTasks', res && res.data)
    return res
  })
}

// 14.2 员工查询审批待办详情（仅员工 Token；返回 task + history）
export function getApprovalTaskDetail(taskId) {
  const header = visitorHeaders({})
  vlog('获取', `/wxApi/v1/visitor/approvalTasks/${taskId}`, { taskId })
  return request({
    url: '/wxApi/v1/visitor/approvalTasks/' + taskId,
    method: 'get',
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', `/wxApi/v1/visitor/approvalTasks/${taskId}`, res && res.data)
    return res
  })
}

// 14.3 通过审批待办（remark 可为空，最大 255）
export function approveApprovalTask(taskId, data = {}) {
  const header = visitorHeaders({ 'Content-Type': 'application/json' })
  vlog('推送', `/wxApi/v1/visitor/approvalTasks/${taskId}/approve`, data)
  return request({
    url: '/wxApi/v1/visitor/approvalTasks/' + taskId + '/approve',
    method: 'post',
    data,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', `/wxApi/v1/visitor/approvalTasks/${taskId}/approve`, res && res.data)
    return res
  })
}

// 14.4 驳回审批待办（remark 必填，最大 255）
export function rejectApprovalTask(taskId, data = {}) {
  const header = visitorHeaders({ 'Content-Type': 'application/json' })
  vlog('推送', `/wxApi/v1/visitor/approvalTasks/${taskId}/reject`, data)
  return request({
    url: '/wxApi/v1/visitor/approvalTasks/' + taskId + '/reject',
    method: 'post',
    data,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', `/wxApi/v1/visitor/approvalTasks/${taskId}/reject`, res && res.data)
    return res
  })
}

// 14.5 员工查询本人已办审批记录（我已审批，仅员工 Token）
export function getApprovalRecords(params = {}) {
  const header = visitorHeaders({})
  vlog('获取', '/wxApi/v1/visitor/approvalRecords', params)
  return request({
    url: '/wxApi/v1/visitor/approvalRecords',
    method: 'get',
    params,
    noEmployeeId: true,
    headers: header
  }).then((res) => {
    vlog('返回', '/wxApi/v1/visitor/approvalRecords', res && res.data)
    return res
  })
}
