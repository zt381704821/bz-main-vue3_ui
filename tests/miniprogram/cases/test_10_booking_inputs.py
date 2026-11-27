# -*- coding: utf-8 -*-
"""用例 10：访客预约表单字段完整性与输入交互。

对应页面：src/pages/mini-vis/index.vue

只验证前端字段渲染与输入行为，不提交预约、不校验接口。
"""
from cases.base_case import BaseCase


class BookingFormInputTest(BaseCase):
    """访客预约表单字段与输入"""

    def _open(self):
        self.relaunch("/pages/mini-vis/index")
        self.wait_for_path("pages/mini-vis/index")
        self.assert_exists(".cosco-vform-submit")

    def test_01_all_field_labels_rendered(self):
        """预约表单包含全部业务字段标签（访问区域为条件渲染，单独判断）"""
        self._open()
        expected = ["被访人", "访问开始时间", "访问结束时间", "访问事由",
                    "访客姓名", "访客类型", "访客手机号", "企业名称", "车牌号",
                    "证件类型", "证件号码", "访客照片"]
        self.assert_texts_contain(".cosco-vform-label", expected)
        if "访问区域" in " ".join(self.texts(".cosco-vform-label")):
            self.assert_exists(".cosco-vform-label")

    def test_02_text_fields_accept_input(self):
        """姓名 / 手机号 / 企业名称 / 车牌号 均可输入，且不触发页面跳转"""
        self._open()
        self.scroll_to_bottom()
        self.input_text("input[placeholder='请输入访客姓名']", "自动化测试")
        self.input_text("input[placeholder='请填写访客手机号（选填）']", "13800000000")
        self.input_text("input[placeholder='请输入企业名称（选填）']", "测试公司")
        self.input_text("input[placeholder='请输入车牌号（选填）']", "沪A12345")
        self.assert_path("pages/mini-vis/index")
        self.assert_exists(".cosco-vform-submit")

    def test_03_reason_field_accepts_input(self):
        """访问事由（多行文本）可输入，输入后仍停留在预约表单"""
        self._open()
        self.scroll_to_bottom()
        self.assert_exists("textarea[placeholder='请输入访问事由']")
        self.input_text("textarea[placeholder='请输入访问事由']", "业务沟通")
        self.assert_path("pages/mini-vis/index")
        self.assert_exists(".cosco-vform-submit")
