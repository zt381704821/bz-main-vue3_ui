import { http as request } from '@/utils/http'

// 获取签到配置（文档 §4.3：/wxApi/v1/attendance/sign/config）
export function getSignConfig(params) {
  return request({
    url: '/wxApi/v1/attendance/sign/config',
    method: 'get',
    params: params
  })
}

// 执行打卡（文档 §4.4：POST /wxApi/v1/attendance/sign/in，Body JSON）
export function doSignIn(data) {
  return request({
    url: '/wxApi/v1/attendance/sign/in',
    method: 'post',
    data: data
  })
}

// 获取打卡记录（文档 §4.5：/wxApi/v1/attendance/sign/records）
export function getTodaySignRecords(params, silent) {
  return request({
    url: '/wxApi/v1/attendance/sign/records',
    method: 'get',
    params: params,
    silent: silent === true
  })
}
