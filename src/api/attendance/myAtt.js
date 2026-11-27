import { http as request } from '@/utils/http'

// 获取考勤日历数据（文档 §4.1：GET /wxApi/v1/attendance/calendar）
export function getAttendanceCalendar(params) {
  return request({
    url: '/wxApi/v1/attendance/calendar',
    method: 'get',
    params: params
  })
}

// 获取考勤统计数据（文档 §4.2：GET /wxApi/v1/attendance/stats）
export function getAttendanceStats(params) {
  return request({
    url: '/wxApi/v1/attendance/stats',
    method: 'get',
    params: params
  })
}

// 获取当月补签次数（文档 §4.8：GET /wxApi/v1/attendance/patch/count）
export function getPatchCount(params, silent) {
  return request({
    url: '/wxApi/v1/attendance/patch/count',
    method: 'get',
    params: params,
    silent: silent === true
  })
}

// 假期结余（GET /wxApi/v1/attendance/vacation）
export function getVacation(params) {
  return request({
    url: '/wxApi/v1/attendance/vacation',
    method: 'get',
    params: params
  })
}
