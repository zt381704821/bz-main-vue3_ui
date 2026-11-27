# -*- coding: utf-8 -*-
"""可选用例：员工真实登录流程（依赖后端）。

默认不参与 cases 目录自动发现，需要显式指定模块执行：

    set MINIUM_TEST_USERNAME=E10001
    set MINIUM_TEST_PASSWORD=******
    python run.py --platform ide --module cases.staff_login_e2e

该用例会请求后端登录接口，不在“不测后端”的常规回归范围内。
"""
import os
import unittest

from cases.base_case import BaseCase

USERNAME = os.environ.get("MINIUM_TEST_USERNAME", "")
PASSWORD = os.environ.get("MINIUM_TEST_PASSWORD", "")


@unittest.skipUnless(USERNAME and PASSWORD, "未配置 MINIUM_TEST_USERNAME / MINIUM_TEST_PASSWORD")
class StaffLoginE2ETest(BaseCase):
    """真实员工登录冒烟"""

    def test_01_login_and_enter_workbench(self):
        self.relaunch("/pages/login")
        self.tap(".cosco-staff-btn")
        self.assert_path("pages/staff-login")

        self.tap(".cosco-protocol")
        self.assert_exists(".cosco-checkbox--checked")
        self.input_text("input.cosco-input", USERNAME, index=0)
        self.input_text("input.cosco-input", PASSWORD, index=1)

        self.tap(".cosco-submit")
        self.assert_exists(".workbench-page", timeout=40)
        self.assert_path("pages/work/index")
        self.assert_texts_contain(".wb-card-name", ["签到"])
        self.shot("login_success")

        self.switch_tab("/pages/mini-base/index")
        self.assert_path("pages/mini-base/index")
        name = self.text_of(".mine-name")
        self.assertNotIn("未登录", name, "登录后我的页面未回显用户信息：%s" % name)
