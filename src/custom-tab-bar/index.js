Component({
  data: {
    selected: 0,
    switching: false,
    tabs: [
      {
        pagePath: '/pages/index',
        iconPath: '/static/images/tabbar/msg-line.png',
        selectedIconPath: '/static/images/tabbar/msg-fill.png',
        text: '消息',
        badgeText: ''
      },
      {
        pagePath: '/pages/work/index',
        iconPath: '/static/images/tabbar/work-line.png',
        selectedIconPath: '/static/images/tabbar/work-fill.png',
        text: '工作台',
        badgeText: ''
      },
      {
        pagePath: '/pages/mini-base/index',
        iconPath: '/static/images/tabbar/mine-line.png',
        selectedIconPath: '/static/images/tabbar/mine-fill.png',
        text: '我的',
        badgeText: ''
      }
    ]
  },

  lifetimes: {
    attached() {
      this.syncSelected()
    }
  },

  pageLifetimes: {
    show() {
      this.syncSelected()
    }
  },

  methods: {
    syncSelected() {
      const pages = getCurrentPages()
      const current = pages[pages.length - 1]
      const route = current && current.route ? `/${current.route}` : ''
      const selected = this.data.tabs.findIndex(item => item.pagePath === route)
      if (selected >= 0 && selected !== this.data.selected) {
        this.setData({ selected })
      }
    },

    switchTab(event) {
      const index = Number(event.currentTarget.dataset.index)
      const target = this.data.tabs[index]
      if (!target || index === this.data.selected || this.data.switching) return

      const previous = this.data.selected
      this.setData({ selected: index, switching: true }, () => {
        wx.switchTab({
          url: target.pagePath,
          fail: () => {
            this.setData({ selected: previous, switching: false })
          },
          complete: () => {
            this.setData({ switching: false })
          }
        })
      })
    }
  }
})
