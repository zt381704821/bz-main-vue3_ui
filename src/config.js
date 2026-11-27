const envBaseUrl = String(import.meta.env.VITE_APP_BASE_URL || '').trim().replace(/\/+$/, '')
const apiMode = import.meta.env.VITE_APP_API_MODE === 'gateway' ? 'gateway' : 'monolith'

let baseUrl = envBaseUrl

// #ifdef H5
// H5 开发环境经 Vite 代理同源转发，baseUrl 置空即可规避浏览器跨域
if (import.meta.env.DEV) baseUrl = ''
// #endif

if (!baseUrl && !import.meta.env.DEV) {
  throw new Error('缺少 VITE_APP_BASE_URL，请复制 .env.example 创建对应的 .env.*.local')
}

export default {
  baseUrl,
  apiMode,
  appInfo: {
    name: 'IOE',
    version: import.meta.env.VITE_APP_VERSION || '1.0.0',
    logo: '/static/images/cosco-identity/logo.png'
  }
}
