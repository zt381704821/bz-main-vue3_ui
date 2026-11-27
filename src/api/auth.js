import config from '@/config'
import { http } from '@/utils/http'
import { imagePathToDataUri } from '@/utils/image-base64'

export function staffLogin(data) {
  return http({
    url: '/wxApi/v1/auth/login',
    method: 'POST',
    data: {
      loginType: 'staff',
      username: data.username,
      password: data.password,
      wxCode: data.wxCode || '',
      code: data.wxCode || ''
    },
    auth: false,
    silent: true
  })
}

export function getStaffProfile(pin) {
  return http({
    url: '/wxApi/v1/auth/profile',
    params: pin ? { pin } : undefined
  })
}

export function staffLogout() {
  return http({ url: '/wxApi/v1/auth/logout', method: 'POST' })
}

export function changePassword(data) {
  return http({
    url: '/wxApi/v1/auth/password',
    method: 'POST',
    data
  })
}

/**
 * 上传员工头像 / 人事登记照
 * 接口：POST /wxApi/v1/auth/avatar（JSON Base64，非 multipart）
 * 传 filePath 时自动转 Base64；也可直接传 photoBase64
 */
export async function uploadAvatar({ filePath, photoBase64 } = {}) {
  let dataUri = photoBase64
  if (!dataUri) {
    const image = await imagePathToDataUri(filePath)
    dataUri = image.dataUri
  }
  const res = await http({
    url: '/wxApi/v1/auth/avatar',
    method: 'POST',
    data: { photoBase64: dataUri },
    noEmployeeId: true,
    timeout: 60000,
    silent: true
  })
  const data = (res && res.data) || {}
  const path = data.avatar || data.emp_photo || data.url || ''
  const base = config.baseUrl.replace(/\/+$/, '')
  return Object.assign({}, data, {
    path,
    fullUrl: path ? base + (path.charAt(0) === '/' ? path : '/' + path) : ''
  })
}
