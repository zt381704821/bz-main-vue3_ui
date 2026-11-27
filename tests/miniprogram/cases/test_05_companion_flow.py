# -*- coding: utf-8 -*-
"""用例 05：同行人员新增流程（纯前端 + 本地缓存）。

对应页面：src/pages/mini-vis/together/index.vue、together-edit/index.vue
覆盖点：表单字段、必填校验、保存到本地缓存、列表回显与计数。
该流程不依赖后端，适合在模拟器和真机上稳定执行。
"""
from cases.base_case import BaseCase


class CompanionFlowTest(BaseCase):
    """同行人员新增流程"""

    def _open_together(self):
        """从访客预约表单进入同行人员列表（直接 reLaunch 该页会缺少来源页状态）。"""
        self.relaunch("/pages/mini-vis/index?from=visitor")
        self.assert_exists(".cosco-vform-submit")
        self.scroll_to_bottom()
        self.tap(".cosco-vform-section-action")
        self.assert_path("pages/mini-vis/together")
        self.assert_exists(".tg-add-btn")

    def _open_edit(self):
        """进入添加同行人页（首次进入偶发渲染慢，失败重试一次）。"""
        for attempt in range(2):
            self._open_together()
            self.tap(".tg-add-btn")
            self.assert_path("pages/mini-vis/together-edit")
            if self.exists(".cosco-vform-submit"):
                return
            print("[warn] 编辑页未渲染出提交按钮，重试第 %d 次" % (attempt + 1))
            self.wait(1.5)
        self.assert_exists(".cosco-vform-submit")

    def test_01_add_form_structure(self):
        """添加同行人表单字段渲染完整"""
        self._open_edit()
        self.assert_nav_title("添加同行人")
        self.assert_texts_contain(
            ".cosco-vform-label",
            ["访客姓名", "访客类型", "访客手机号", "企业名称", "证件类型", "证件号码", "车牌号", "访客照片"],
        )
        self.assert_texts_contain(".cosco-vform-submit-text", ["保存"])

    def test_02_save_requires_name(self):
        """未填写姓名直接保存：停留在编辑页"""
        self._open_edit()
        self.scroll_to_bottom()
        self.tap(".cosco-vform-submit")
        self.wait(1.2)
        self.assert_path("pages/mini-vis/together-edit")

    def test_03_add_companion_and_show_in_list(self):
        """填写姓名与证件号保存后返回列表并回显"""
        self._open_together()
        before = len(self.els(".tg-card"))

        self.tap(".tg-add-btn")
        self.assert_path("pages/mini-vis/together-edit")

        self.input_text("input[placeholder='请输入访客姓名']", "自动化同行人")
        self.scroll_to_bottom()
        self.input_text("input[placeholder='请输入证件号码']", "110101199001010011")
        self.tap(".cosco-vform-submit")

        self.assert_path("pages/mini-vis/together")
        self.assert_texts_contain(".tg-name", ["自动化同行人"])
        self.assertEqual(len(self.els(".tg-card")), before + 1, "同行人列表数量未增加")
