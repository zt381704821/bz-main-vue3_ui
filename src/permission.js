import { getToken } from '@/utils/auth'

// 登录页面
const loginPage = '/pages/login'
  
// 页面白名单
const whiteList = [
  '/pages/login', '/pages/staff-login', '/pages/mini-vis/index', '/pages/common/webview/index', '/pages/common/textview/index', '/pages/index'
]

// 检查地址白名单
function checkWhite(url) {
  const path = url.split('?')[0]
  if (whiteList.indexOf(path) !== -1) return true
  // 访客模块（外部访客免登录）整棵子树放行：身份由页面内 isStaff() 与后端按 Token / X-Wx-Code 区分，
  // 员工专属页（approval/visit-record）再由页面内 !isStaff() 拦截
  if (path.indexOf('/pages/mini-vis/') === 0) return true
  return false
}

// 页面跳转验证拦截器
const list = ['navigateTo', 'redirectTo', 'reLaunch', 'switchTab']
list.forEach(item => {
  uni.addInterceptor(item, {
    invoke(to) {
      if (getToken()) {
        if (to.url === loginPage) {
          uni.reLaunch({ url: "/" })
        }
        return true
      } else {
        if (checkWhite(to.url)) {
          return true
        }
        uni.reLaunch({ url: loginPage })
        return false
      }
    }
  })
})
