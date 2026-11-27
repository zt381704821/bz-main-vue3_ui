import { defineStore } from 'pinia'
import config from '@/config'
import { staffLogin, staffLogout, getStaffProfile } from '@/api/auth'
import { getToken, setToken, removeToken } from '@/utils/auth'

function absUrl(path) {
  if (!path) return ''
  if (/^https?:\/\//.test(path)) return path
  const base = config.baseUrl.replace(/\/+$/, '')
  return base + (path.charAt(0) === '/' ? path : '/' + path)
}

function read(key, fallback = '') {
  const value = uni.getStorageSync(key)
  return value === '' || value === undefined || value === null ? fallback : value
}

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken() || '',
    id: read('user_id', 0),
    name: read('user_name'),
    localname: read('user_localname'),
    pin: read('user_pin'),
    deptname: read('user_deptname'),
    deptnumber: read('user_deptnumber'),
    mobile: read('user_mobile'),
    hiredday: read('user_hiredday'),
    card: read('user_card'),
    avatar: read('user_avatar'),
    roles: read('user_roles', []),
    permissions: read('user_permissions', [])
  }),
  actions: {
    persist(key, value) {
      uni.setStorageSync(key, value)
    },
    applyProfile(user = {}) {
      this.id = user.id || user.employeeId || user.userId || 0
      this.name = user.name || user.userName || ''
      this.localname = user.localname || ''
      this.pin = user.pin || user.empNo || user.username || ''
      this.deptname = user.deptname || user.deptName || ''
      this.deptnumber = user.deptnumber || user.deptNumber || ''
      this.mobile = user.mobile || ''
      this.hiredday = user.hiredday || user.hiredDate || ''
      this.card = user.card || ''
      this.avatar = absUrl(user.avatar || user.emp_photo || '')
      this.persist('user_id', this.id)
      this.persist('user_name', this.name)
      this.persist('user_localname', this.localname)
      this.persist('user_pin', this.pin)
      this.persist('user_deptname', this.deptname)
      this.persist('user_deptnumber', this.deptnumber)
      this.persist('user_mobile', this.mobile)
      this.persist('user_hiredday', this.hiredday)
      this.persist('user_card', this.card)
      this.persist('user_avatar', this.avatar)
    },
    async loginByStaff({ username, password, wxCode }) {
      const res = await staffLogin({
        username: (username || '').trim(),
        password: password || '',
        wxCode: wxCode || ''
      })
      const token = res?.data?.token || res?.token
      if (typeof token !== 'string' || !token.trim()) {
        throw new Error('登录响应缺少有效令牌，请联系管理员')
      }
      this.token = token
      setToken(this.token)
      const user = res?.data?.user || res?.user || res?.data || {}
      if (user && typeof user === 'object') this.applyProfile(user)
      return res
    },
    async fetchProfile() {
      const res = await getStaffProfile(this.pin)
      if (res?.data?.user) this.applyProfile(res.data.user)
      return res
    },
    setAvatar(url) {
      this.avatar = url
      this.persist('user_avatar', url)
    },
    async logout() {
      try {
        await staffLogout()
      } catch (e) {
        /* 接口失败也清本地登录态 */
      }
      this.token = ''
      this.id = ''
      this.name = ''
      this.avatar = ''
      this.roles = []
      this.permissions = []
      removeToken()
      ;[
        'user_id', 'user_name', 'user_localname', 'user_pin',
        'user_deptname', 'user_deptnumber', 'user_mobile',
        'user_hiredday', 'user_card', 'user_avatar',
        'user_roles', 'user_permissions', 'storage_data'
      ].forEach((key) => uni.removeStorageSync(key))
      this.localname = ''
      this.pin = ''
      this.deptname = ''
      this.deptnumber = ''
      this.mobile = ''
      this.hiredday = ''
      this.card = ''
    }
  }
})
