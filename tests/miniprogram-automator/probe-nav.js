// 诊断：导航栏组件内部元素能否被选择器取到
const fs = require('fs')
const net = require('net')
const path = require('path')
const { spawn } = require('child_process')
const automator = require('miniprogram-automator')

const CLI_PATH = 'D:\\weixin\\微信web开发者工具\\cli.bat'
const PROJECT_PATH = 'F:\\XCX\\xcx\\bz-main-vue3\\dist\\build\\mp-weixin'
const APPID = 'wxd146efc2737edc0f'
const PORT = 9420
const configPath = path.join(PROJECT_PATH, 'project.config.json')

const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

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
    const tick = () => {
      const socket = net.connect({ host: '127.0.0.1', port }, () => {
        socket.destroy()
        resolve(true)
      })
      socket.on('error', () => {
        socket.destroy()
        if (Date.now() > deadline) resolve(false)
        else setTimeout(tick, 1000)
      })
    }
    tick()
  })
}

;(async () => {
  const original = patchAppid()
  let mp
  try {
    const child = spawn('cmd.exe', ['/c', CLI_PATH, 'auto', '--project', PROJECT_PATH, '--auto-port', String(PORT)], {
      cwd: path.dirname(CLI_PATH),
      detached: true,
      stdio: 'ignore',
    })
    child.unref()
    console.log('port:', await waitPort(PORT, 120000))
    await sleep(12000)
    mp = await automator.connect({ wsEndpoint: `ws://127.0.0.1:${PORT}` })

    let page = null
    for (let i = 0; i < 30; i++) {
      try {
        page = await mp.currentPage()
        if (page && page.path) break
      } catch (e) {
        page = null
      }
      await sleep(2000)
    }
    console.log('current page:', page && page.path)

    await mp.reLaunch('/pages/staff-login')
    await sleep(3000)
    page = await mp.currentPage()
    console.log('after relaunch:', page.path)

    const selectors = ['.app-nav', '.app-nav__title', '.app-nav__side', 'app-nav-bar>>>.app-nav__title', 'app-nav-bar>>>.app-nav']
    for (const sel of selectors) {
      try {
        const el = await page.$(sel)
        let text = null
        if (el) {
          try {
            text = await el.text()
          } catch (e) {
            text = '<text err>'
          }
        }
        console.log(sel, '=>', !!el, JSON.stringify(text))
      } catch (e) {
        console.log(sel, '=> ERR', e.message)
      }
    }
    console.log('login card:', !!(await page.$('.cosco-card')))
  } catch (e) {
    console.error('FAIL', e && e.stack ? e.stack : e)
  } finally {
    if (mp) {
      try {
        await mp.disconnect()
      } catch (e) {}
    }
    restoreAppid(original)
  }
})()
