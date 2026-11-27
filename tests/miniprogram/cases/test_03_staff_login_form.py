# -*- coding: utf-8 -*-
"""用例 03：员工登录表单前端校验。

说明：登录请求依赖后端，本文件只验证前端校验与交互，
不发起真实登录（真实登录见 cases/staff_login_e2e.py，默认不执行）。
原生 Toast 由微信渲染，无法通过页面节点断言，
因此这里通过“仍停留在当前页、关键元素仍在”来验证校验已生效。
"""
import unittest

from cases.base_case import BaseCase


@unittest.skip("登录相关流程依赖后端环境，按测试范围（不登录、不测后端）默认跳过，需要时单独执行本模块")
class StaffLoginFormTest(BaseCase):
    """员工登录页表单校验与交互"""

    def _open(self):
        self.relaunch("/pages/staff-login")
        self.assert_exists(".cosco-submit")

    def test_01_form_structure(self):
        """登录表单字段、协议与按钮渲染完整"""
        self._open()
        self.assert_texts_contain(".cosco-label", ["工号", "密码"])
        self.assert_texts_contain(".cosco-protocol-normal", ["我已阅读并同意"])
        self.assert_texts_contain(".cosco-protocol-link", ["《用户服务协议》", "《隐私政策》"])
        self.assert_texts_contain(".cosco-submit-text", ["立即登录"])
        self.assert_exists("input.cosco-input")

    def test_02_requires_agreement(self):
        """未勾选协议直接登录：停留在当前页，不发起跳转"""
        self._open()
        self.assertFalse(self.exists(".cosco-checkbox--checked"), "协议复选框默认应为未勾选状态")
        self.tap(".cosco-submit")
        self.wait(1.5)
        self.assert_path("pages/staff-login")
        self.assert_exists(".cosco-submit")

    def test_03_agreement_toggle(self):
        """协议复选框可勾选、可取消"""
        self._open()
        self.assertFalse(self.exists(".cosco-checkbox--checked"))
        self.tap(".cosco-protocol")
        self.assert_exists(".cosco-checkbox--checked")
        self.tap(".cosco-protocol")
        self.assertFalse(self.exists(".cosco-checkbox--checked"), "再次点击后复选框应取消勾选")

    def test_04_requires_username(self):
        """勾选协议但工号为空：停留在当前页"""
        self._open()
        self.tap(".cosco-protocol")
        self.assert_exists(".cosco-checkbox--checked")
        self.tap(".cosco-submit")
        self.wait(1.5)
        self.assert_path("pages/staff-login")

    def test_05_requires_password(self):
        """填写工号但密码为空：停留在当前页"""
        self._open()
        self.tap(".cosco-protocol")
        self.input_text("input.cosco-input", "E10001", index=0)
        self.tap(".cosco-submit")
        self.wait(1.5)
        self.assert_path("pages/staff-login")
        self.assert_exists(".cosco-input-suffix")

    def test_06_password_visibility_toggle(self):
        """密码可见性切换不改变页面结构"""
        self._open()
        before = len(self.els("input.cosco-input"))
        self.tap(".cosco-input-suffix")
        self.wait(0.5)
        self.assertEqual(len(self.els("input.cosco-input")), before, "密码切换后输入框数量异常")
        self.assert_path("pages/staff-login")
