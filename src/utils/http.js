import config from '@/config'
import { getToken } from '@/utils/auth'
import { useUserStore } from '@/stores/user'

const SENSITIVE = new Set([
  'authorization',
  'accesstoken',
  'refreshtoken',
  'token',
  'password',
  'code',
  'wxcode',
  'sessionkey',
  'openid',
  'unionid',
  'phone',
  'mobile',
  'idno',
  'idcard',
  'idcardno',
  'employeeid',
  'userid',
  'pin'
])

function isSensitiveKey(key) {
  const normalized = String(key).toLowerCase().replace(/[^a-z0-9]/g, '')
  return SENSITIVE.has(normalized)
    || normalized.endsWith('token')
    || normalized.includes('password')
}

function mask(value) {
  if (Array.isArray(value)) return value.map(mask)
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [
      key,
      isSensitiveKey(key) ? '***' : mask(item)
    ]))
  }
  if (typeof value === 'string' && value.length > 200) {
    return `${value.slice(0, 60)}...[${value.length} 字符]`
  }
  return value
}

function withQuery(url, params) {
  if (!params) return url
  const query = Object.entries(params)
    .filter(([, value]) => value !== undefined && value !== null && value !== '')
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value)}`)
    .join('&')
  if (!query) return url
  return url + (url.includes('?') ? '&' : '?') + query
}

export function http(options) {
  const method = (options.method || 'GET').toUpperCase()
  const legacy = { ...(options.headers || {}) }
  const auth = options.auth !== false && legacy.isToken !== false
  delete legacy.isToken
  const header = { ...legacy, ...(options.header || {}) }
  if (auth && getToken()) {
    header.Authorization = 'Bearer ' + getToken()
  }
  header['X-Client-Platform'] = 'wechat'
  header['X-Client-Version'] = config.appInfo?.version || '1.0.0'
  if ((method === 'POST' || method === 'PUT') && !header['Content-Type']) {
    header['Content-Type'] = 'application/json'
  }

  let url = options.url
  let params = { ...(options.params || {}) }
  if (!options.noEmployeeId && params.employeeId == null && options.data?.employeeId == null) {
    const cached = uni.getStorageSync('user_id') || uni.getStorageSync('user_pin') || ''
    if (cached !== '') params.employeeId = cached
  }
  url = withQuery(url, params)

  return new Promise((resolve, reject) => {
    uni.request({
      url: config.baseUrl.replace(/\/+$/, '') + url,
      method,
      data: options.data,
      header,
      timeout: options.timeout || 20000,
      success: (res) => {
        const body = res.data || {}
        const code = body.code || res.statusCode
        const msg = body.msg || '请求失败'
        if (import.meta.env.DEV) {
          // eslint-disable-next-line no-console
          console.debug('[API]', method, url.split('?')[0], {
            request: mask(options.data || params),
            httpStatus: res.statusCode,
            code
          })
        }
        if (code === 401 && !options.passThrough401 && options.auth !== false) {
          uni.showModal({
            title: '提示',
            content: '登录状态已过期，是否重新登录？',
            success: (modal) => {
              if (!modal.confirm) return
              useUserStore().logout().finally(() => {
                uni.reLaunch({ url: '/pages/login' })
              })
            }
          })
          reject(body)
          return
        }
        if (code !== 200) {
          if (!options.silent) uni.showToast({ title: String(msg), icon: 'none' })
          reject(body)
          return
        }
        resolve(body)
      },
      fail: (error) => {
        const message = error?.errMsg?.includes('timeout') ? '系统接口请求超时' : '请求失败，请检查网络连接'
        if (!options.silent) uni.showToast({ title: message, icon: 'none' })
        reject(error)
      }
    })
  })
}
