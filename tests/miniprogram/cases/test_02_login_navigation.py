# -*- coding: utf-8 -*-
"""用例 02：登录首页入口跳转与页面回退。

覆盖点：
- 员工登录 / 访客预约入口跳转
- 自定义导航栏返回
- 用户服务协议 / 隐私政策文本页
- 访客预约表单进入选择被访人页
"""
from cases.base_case import BaseCase


class LoginNavigationTest(BaseCase):
    """登录入口与页面跳转"""

    def _open_login(self):
        self.relaunch("/pages/login")
        self.assert_exists(".cosco-staff-btn")

    def test_01_staff_login_entry(self):
        """员工登录入口进入员工登录页"""
        self._open_login()
        self.tap(".cosco-staff-btn")
        self.assert_path("pages/staff-login")
        self.assert_nav_title("员工登录")
        self.assert_texts_contain(".cosco-submit-text", ["立即登录"])
        self.assert_any(["input.cosco-input"], "员工登录页缺少工号/密码输入框")

    def test_02_visitor_entry(self):
        """访客登录入口进入访客预约表单"""
        self._open_login()
        self.tap(".cosco-visitor-btn")
        self.assert_path("pages/mini-vis/index")
        self.assert_nav_title("访客预约")
        self.assert_texts_contain(".cosco-vform-title-text", ["填写预约信息"])
        self.assert_texts_contain(".cosco-vform-submit-text", ["提交预约"])
        self.assert_exists(".cosco-vform-mine")

    def test_03_back_to_login_page(self):
        """自定义导航栏返回按钮回到登录首页"""
        self._open_login()
        self.tap(".cosco-staff-btn")
        self.assert_path("pages/staff-login")
        self.tap_nav_back()
        self.assert_path("pages/login")
        self.assert_exists(".cosco-identity")

    def test_04_open_user_agreement(self):
        """《用户服务协议》跳转到文本浏览页并渲染内容"""
        self.relaunch("/pages/staff-login")
        self.assert_exists(".cosco-protocol-link")
        links = self.els(".cosco-protocol-link")
        self.assertGreaterEqual(len(links), 2, "协议链接数量不足：%d" % len(links))
        links[0].tap()
        self.assert_path("pages/common/textview/index")
        self.assert_texts_contain(".view-card-title", ["用户服务协议"])
        self.assertGreater(len(self.text_of(".view-content")), 30, "用户服务协议内容为空")

    def test_05_open_privacy_policy(self):
        """《隐私政策》跳转到文本浏览页并渲染内容"""
        self.relaunch("/pages/staff-login")
        self.assert_exists(".cosco-protocol-link")
        links = self.els(".cosco-protocol-link")
        self.assertGreaterEqual(len(links), 2, "协议链接数量不足：%d" % len(links))
        links[1].tap()
        self.assert_path("pages/common/textview/index")
        self.assert_texts_contain(".view-card-title", ["隐私政策"])
        self.assertGreater(len(self.text_of(".view-content")), 30, "隐私政策内容为空")

    def test_06_visitor_host_list_entry(self):
        """访客表单点击被访人字段进入选择被访人页"""
        self.relaunch("/pages/mini-vis/index?from=visitor")
        self.tap_containing(".cosco-vform-field", "被访人")
        self.assert_path("pages/mini-vis/host-list")
        self.assert_nav_title("选择被访人")
        self.assert_exists("input.search-input")
