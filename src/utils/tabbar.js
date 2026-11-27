/**
 * 微信自定义 tabBar 在每个 Tab 页都有独立实例。
 * 页面显示时主动同步，避免切页后选中态停留在旧页面；
 * 同时把「待办消息」总数角标带到当前实例上。
 */
let messageBadgeText = ''

function getTabBarInstance() {
  const pages = typeof getCurrentPages === 'function' ? getCurrentPages() : []
  const page = pages[pages.length - 1]
  if (!page || typeof page.getTabBar !== 'function') return null
  return page.getTabBar()
}

function applyMessageBadge(tabBar) {
  if (!tabBar || typeof tabBar.setData !== 'function' || !tabBar.data || !tabBar.data.tabs) return
  const first = tabBar.data.tabs[0]
  if (!first || first.badgeText === messageBadgeText) return
  tabBar.setData({ 'tabs[0].badgeText': messageBadgeText })
}

function applyNativeBadge() {
  // #ifndef MP-WEIXIN
  try {
    if (messageBadgeText) uni.setTabBarBadge({ index: 0, text: messageBadgeText })
    else uni.removeTabBarBadge({ index: 0 })
  } catch (e) {
    // 不使用原生 tabBar 的环境忽略即可
  }
  // #endif
}

export function syncTabBar(selected) {
  const apply = () => {
    const tabBar = getTabBarInstance()
    if (tabBar && typeof tabBar.setData === 'function' && tabBar.data.selected !== selected) {
      tabBar.setData({ selected, switching: false })
    }
    applyMessageBadge(tabBar)
  }

  apply()
  setTimeout(apply, 32)
}

/**
 * 设置「待办消息」总数角标（0 表示不显示）
 * @param {Number} total 待办消息总数
 */
export function setMessageBadgeTotal(total) {
  const num = Number(total)
  const safe = Number.isFinite(num) && num > 0 ? Math.floor(num) : 0
  messageBadgeText = safe === 0 ? '' : safe > 99 ? '99+' : String(safe)

  applyNativeBadge()
  applyMessageBadge(getTabBarInstance())
}
