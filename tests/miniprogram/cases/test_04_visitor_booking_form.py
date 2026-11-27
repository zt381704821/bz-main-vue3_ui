# -*- coding: utf-8 -*-
"""用例 04：访客预约表单（免登录）。

对应页面：src/pages/mini-vis/index.vue
覆盖点：表单字段渲染、必填校验、自定义时间选择器、同行人入口、我的预约入口。
所有断言只依赖前端渲染，不依赖后端返回。
"""
import re

from cases.base_case import BaseCase


class VisitorBookingFormTest(BaseCase):
    """访客预约表单"""

    def _open(self):
        self.relaunch("/pages/mini-vis/index?from=visitor")
        self.assert_exists(".cosco-vform-submit")

    def _field_text(self, keyword):
        return self.element_text_containing(".cosco-vform-field", keyword)

    def test_01_form_fields(self):
        """预约表单核心字段与分组渲染完整"""
        self._open()
        self.assert_texts_contain(
            ".cosco-vform-label",
            ["被访人", "访问开始时间", "访问结束时间", "访问事由", "访客姓名", "证件号码"],
        )
        self.assert_texts_contain(".cosco-vform-section", ["主访客信息", "同行人员"])
        self.assert_texts_contain(".cosco-vform-submit-text", ["提交预约"])
        self.assert_exists("textarea.cosco-vform-textarea")

    def test_02_submit_requires_host(self):
        """未选择被访人直接提交：停留在预约表单"""
        self._open()
        self.scroll_to_bottom()
        self.tap(".cosco-vform-submit")
        self.wait(1.5)
        self.assert_path("pages/mini-vis/index")
        self.assert_exists(".cosco-vform-submit")

    def test_03_start_time_picker_cancel(self):
        """开始时间选择器可打开并取消"""
        self._open()
        self.tap_containing(".cosco-vform-field", "访问开始时间")
        self.assert_exists(".time-sheet")
        self.assert_texts_contain(".time-title", ["开始时间"])
        self.assert_exists(".time-picker-view")
        self.tap(".time-cancel")
        self.wait_until_gone(".time-sheet")
        self.assertIn("请选择开始时间", self._field_text("访问开始时间"))

    def test_04_start_time_picker_confirm(self):
        """开始时间选择器确定后回填 yyyy-MM-dd HH:mm 文本"""
        self._open()
        self.tap_containing(".cosco-vform-field", "访问开始时间")
        self.assert_exists(".time-sheet")
        self.tap(".time-confirm")
        self.wait_until_gone(".time-sheet")
        field_text = self._field_text("访问开始时间")
        self.assertNotIn("请选择开始时间", field_text, "确定后开始时间未回填：%s" % field_text)
        self.assertTrue(
            re.search(r"\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}", field_text),
            "开始时间格式不符合 yyyy-MM-dd HH:mm：%s" % field_text,
        )

    def test_05_child_page_entries(self):
        """同行人“管理”入口进入同行人员页"""
        self._open()
        self.scroll_to_bottom()
        self.tap(".cosco-vform-section-action")
        self.assert_path("pages/mini-vis/together")
        self.assert_nav_title("同行人员")
        self.assert_exists(".tg-add-btn")

    def test_06_my_appointments_entry(self):
        """访客身份下“我的预约”入口进入预约记录页"""
        self._open()
        self.tap(".cosco-vform-mine")
        self.assert_path("pages/mini-vis/invite-record")
        self.assert_exists(".ir-page")
        title = self.nav_title()
        if title:
            self.assertTrue(
                ("我的预约" in title) or ("我的访客" in title),
                "预约记录页标题不符合预期：%s" % title,
            )
