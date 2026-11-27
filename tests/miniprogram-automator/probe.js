// 连通性探针：自己拉起 cli auto -> automator.connect -> 读取登录页元素
const fs = require('fs')
const net = require('net')
const path = require('path')
const { spawn } = require('child_process')
const automator = require('miniprogram-automator')

const CLI_PATH = process.env.MP_CLI_PATH || 'D:\\weixin\\微信web开发者工具\\cli.bat'
const PROJECT_PATH =
  process.env.MP_PROJECT_PATH || 'F:\\XCX\\xcx\\bz-main-vue3\\dist\\build\\mp-weixin'
const APPID = process.env.MP_APPID || 'wxd146efc2737edc0f'
const PORT = Number(process.env.MP_AUTOMATION_PORT || 9420)

const configPath = path.join(PROJECT_PATH, 'project.config.json')

function patchAppid() {
  const data = JSON.parse(fs.readFileSync(configPath, 'utf8'))
  const original = data.appid
  if (original !== APPID) {
    data.appid = APPID
    fs.writeFileSync(configPath, JSON.stringify(data, null, 4), 'utf8')
  }
  return original
}

function restoreAppid(original) {
  if (!original) return
  const data = JSON.parse(fs.readFileSync(configPath, 'utf8'))
  if (data.appid !== original) {
    data.appid = original
    fs.writeFileSync(configPath, JSON.stringify(data, null, 4), 'utf8')
  }
}

function waitPort(port, timeoutMs) {
  const deadline = Date.now() + timeoutMs
  return new Promise((resolve) => {
    const tryOnce = () => {
      const socket = net.connect({ host: '127.0.0.1', port }, () => {
        socket.destroy()
        resolve(true)
      })
      socket.on('error', () => {
        socket.destroy()
        if (Date.now() > deadline) resolve(false)
        else setTimeout(tryOnce, 1000)
      })
    }
    tryOnce()
  })
}

;(async () => {
  const original = patchAppid()
  let miniProgram
  try {
    console.log('starting cli auto ...')
    const child = spawn('cmd.exe', ['/c', CLI_PATH, 'auto', '--project', PROJECT_PATH, '--auto-port', String(PORT)], {
      cwd: path.dirname(CLI_PATH),
      detached: true,
      stdio: 'ignore',
    })
    child.unref()

    const listening = await waitPort(PORT, 120000)
    console.log('port listening:', listening)
    if (!listening) throw new Error('automation port not ready')

    // 等小程序启动完成
    await new Promise((r) => setTimeout(r, 12000))

    miniProgram = await automator.connect({ wsEndpoint: `ws://127.0.0.1:${PORT}` })
    // 小程序（uni-app 产物）启动较慢，轮询等待当前页面就绪
    let page = null
    let lastErr = null
    const deadline = Date.now() + 90000
    while (Date.now() < deadline) {
      try {
        page = await miniProgram.currentPage()
        if (page && page.path) break
      } catch (err) {
        lastErr = err
        page = null
      }
      await new Promise((r) => setTimeout(r, 2000))
    }
    if (!page) throw lastErr || new Error('current page not ready')
    console.log('PAGE:', page.path)
    const btn = await page.$('.cosco-staff-btn')
    console.log('STAFF_BTN:', !!btn)
    const cn = await page.$('.cosco-staff-text-cn')
    console.log('STAFF_TEXT:', cn ? await cn.text() : null)
    const visitor = await page.$('.cosco-visitor-btn')
    console.log('VISITOR_BTN:', !!visitor)
    console.log('PROBE_OK')
  } catch (err) {
    console.error('PROBE_FAIL:', err && err.stack ? err.stack : err)
    process.exitCode = 1
  } finally {
    if (miniProgram) {
      try {
        await miniProgram.disconnect()
      } catch (e) {
        /* ignore */
      }
    }
    restoreAppid(original)
  }
})()
