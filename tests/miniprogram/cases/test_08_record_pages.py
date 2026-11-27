# -*- coding: utf-8 -*-
"""用例 08：来访记录与访问记录详情页。

对应页面：
- src/pages/mini-vis/visit-record/index.vue
- src/pages/mini-vis/visit-record/detail.vue

只断言页面结构与空态/列表渲染，不校验接口返回的数据内容。
"""
import unittest

from cases.base_case import BaseCase


@unittest.skip("来访记录 / 我的预约页面依赖登录态与后端列表数据，本轮（不登录、不测后端）跳过")
class VisitRecordPageTest(BaseCase):
    """来访记录相关页面"""

    def _open(self, path):
        self.relaunch(path)
        self.wait_for_path(path)

    def test_01_visit_record_page_structure(self):
        """来访记录页：筛选区与列表容器渲染"""
        self._open("/pages/mini-vis/visit-record/index")
        self.assert_exists(".vr-page")
        self.assert_exists(".vr-filter")
        self.assert_exists(".vr-list")
        has_card = self.exists(".vr-card")
        has_empty = self.exists(".vr-empty")
        self.assertTrue(has_card or has_empty, "来访记录页既没有列表项也没有空态提示")

    def test_02_visit_record_detail_page(self):
        """访问记录详情页：详情卡片与字段行渲染"""
        self._open("/pages/mini-vis/visit-record/detail")
        self.assert_exists(".vrd-page")
        self.assert_exists(".vrd-scroll")
        self.assertGreaterEqual(len(self.els(".vrd-card")), 1, "详情页卡片未渲染")

    def test_03_invite_record_page_structure(self):
        """我的预约页：页面容器渲染"""
        self._open("/pages/mini-vis/invite-record/index")
        self.assert_exists(".ir-page")
