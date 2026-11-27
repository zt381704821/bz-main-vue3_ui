# -*- coding: utf-8 -*-
"""用例 01：小程序启动与登录首页渲染。

对应页面：src/pages/login.vue
覆盖点：冷启动落在登录首页、员工/访客入口渲染、基础运行环境可用。
"""
from cases.base_case import BaseCase


class AppLaunchTest(BaseCase):
    """启动与登录首页"""

    def _open_login(self):
        """回到登录首页（单独执行本模块时不依赖上一个用例留下的页面状态）。"""
        self.relaunch("/pages/login")
        self.wait_for_path("pages/login")

    def test_01_cold_start_landing_on_login_page(self):
        """启动后默认进入登录首页，三个核心节点均存在"""
        self._open_login()
        self.assert_exists(".cosco-identity")
        self.assert_exists(".cosco-staff-btn")
        self.assert_exists(".cosco-visitor-btn")

    def test_02_login_page_content(self):
        """登录首页文案与主视觉资源渲染正常"""
        self._open_login()
        self.assert_texts_contain(".cosco-staff-text-cn", ["员工登录"])
        self.assert_texts_contain(".cosco-staff-text-en", ["Employee Login"])
        self.assert_texts_contain(".cosco-visitor-text-cn", ["访客登录"])
        self.assert_texts_contain(".cosco-visitor-text-en", ["For Visitor"])
        self.assert_exists("image.cosco-hero-bg")
        self.assert_exists("image.cosco-logo")

    def test_03_runtime_environment(self):
        """基础库与运行平台信息可读取（用于确认模拟器/真机连接正常）"""
        info = self.sys_info()
        self.assertTrue(info, "无法获取小程序运行环境信息，请检查 minium 与开发者工具连接")
        self.assertIn("SDKVersion", info, "运行环境信息缺少 SDKVersion：%s" % info)
