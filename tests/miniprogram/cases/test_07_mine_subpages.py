# -*- coding: utf-8 -*-
"""用例 07：「我的」下级页面（个人信息 / 设置 / 关于 / 修改密码）。

对应页面：
- src/pages/mini-base/info/index.vue
- src/pages/mini-base/setting/index.vue
- src/pages/mini-base/about/index.vue
- src/pages/mini-base/pwd/index.vue

只验证页面结构与关键节点渲染，不涉及登录态与后端数据。
"""
from cases.base_case import BaseCase


class MineSubPagesTest(BaseCase):
    """「我的」下级页面渲染"""

    def _open(self, path):
        self.relaunch(path)
        self.wait_for_path(path)

    def test_01_profile_info_page(self):
        """个人信息页：卡片与字段标签渲染"""
        self._open("/pages/mini-base/info/index")
        self.assert_exists(".info-page")
        self.assert_exists(".info-card")
        self.assert_exists(".info-item")
        self.assert_exists(".info-label")

    def test_02_setting_page(self):
        """设置页：菜单列表渲染"""
        self._open("/pages/mini-base/setting/index")
        self.assert_exists(".setting-container")
        self.assert_exists(".menu-list")
        self.assertGreaterEqual(len(self.els(".list-cell")), 1, "设置页菜单项未渲染")

    def test_03_about_page(self):
        """关于页：Logo、标题与内容区渲染"""
        self._open("/pages/mini-base/about/index")
        self.assert_exists(".about-container")
        self.assert_exists("image.about-logo")
        self.assert_exists(".about-title-text")
        self.assert_exists(".content-section")

    def test_04_password_page(self):
        """修改密码页：表单卡片与输入项渲染"""
        self._open("/pages/mini-base/pwd/index")
        self.assert_exists(".pwd-page")
        self.assert_exists(".pwd-card")
        self.assertGreaterEqual(len(self.els(".pwd-item")), 2, "修改密码页输入项不足")
        self.assertGreaterEqual(len(self.els("input.pwd-input")), 1, "修改密码页输入框未渲染")
