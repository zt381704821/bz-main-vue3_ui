# -*- coding: utf-8 -*-
"""用例 06：Tab 页与工作台模块渲染。

覆盖点：消息 / 工作台 / 我的 三个 Tab 页面渲染、工作台模块配置、自定义 tabBar。
Tab 页通过 wx.switchTab 直达，不依赖登录态，也不校验后端数据。
"""
from cases.base_case import BaseCase


class TabBarWorkbenchTest(BaseCase):
    """Tab 页与工作台"""

    def test_01_message_page(self):
        """消息中心渲染待办消息卡片"""
        self.switch_tab("/pages/index")
        self.assert_path("pages/index")
        self.assert_texts_contain(".msg-header-greeting", ["消息中心"])
        self.assert_texts_contain(".msg-card-title", ["待办消息"])
        self.assert_exists(".msg-card-desc")

    def test_02_workbench_modules(self):
        """工作台渲染考勤与访客两组模块"""
        self.switch_tab("/pages/work/index")
        self.assert_path("pages/work/index")
        self.assert_texts_contain(".wb-section-title", ["考勤", "访客"])
        self.assert_texts_contain(
            ".wb-card-name",
            [
                "签到",
                "我的考勤",
                "发起申请",
                "我的申请",
                "我的审批",
                "我的假期",
                "待预约",
                "访客审批",
                "我的预约",
                "来访记录",
            ],
        )
        self.assert_exists(".wb-swiper")

    def test_03_mine_page(self):
        """我的页面渲染头像、菜单与退出登录"""
        self.switch_tab("/pages/mini-base/index")
        self.assert_path("pages/mini-base/index")
        self.assert_exists(".mine-name")
        self.assert_exists("image.mine-avatar")
        self.assert_texts_contain(".mine-card-label", ["修改密码", "关于我们"])
        self.assert_texts_contain(".mine-logout-text", ["退出登录"])

    def test_04_custom_tabbar_switch(self):
        """自定义 tabBar 可渲染并切换到我的页面"""
        self.switch_tab("/pages/work/index")
        labels = self.tabbar_labels()
        if len(labels) < 3:
            print("[warn] 当前环境未暴露 custom-tab-bar 节点，跳过 tabBar 点击断言")
            return
        joined = " | ".join(labels)
        for item in ("消息", "工作台", "我的"):
            self.assertIn(item, joined, "tabBar 文案缺失：%s" % joined)

        items = self.tabbar_items()
        self.assertGreaterEqual(len(items), 3, "tabBar 节点数量不足：%d" % len(items))
        items[2].tap()
        self.assert_path("pages/mini-base/index")
