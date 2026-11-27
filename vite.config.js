import { defineConfig, loadEnv } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

// 需要转发到后端的接口前缀（开发环境 H5 使用，规避浏览器跨域）
const PROXY_PREFIXES = ['/wxApi', '/system', '/dict', '/user', '/profile', '/file']

// https://vitejs.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const target = String(env.VITE_APP_BASE_URL || '').trim().replace(/\/+$/, '')
  const proxy = {}
  if (target) {
    PROXY_PREFIXES.forEach((prefix) => {
      proxy[prefix] = { target, changeOrigin: true }
    })
  }
  return {
    plugins: [
      uni(),
    ],
    server: {
      host: '0.0.0.0',
      port: 5173,
      proxy
    },
  }
})
