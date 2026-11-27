# -*- coding: utf-8 -*-
"""用例 11：考勤与审批相关页面（工作台入口下的 9 个考勤页 + 2 个访客审批页）。

对应页面：
- src/pages/mini-att/myAtt          我的考勤
- src/pages/mini-att/sign           签到
- src/pages/mini-att/apply          发起申请
- src/pages/mini-att/apply-start    选择申请类型
- src/pages/mini-att/my-apply       我的申请
- src/pages/mini-att/apply-detail   申请/审批列表
- src/pages/mini-att/apply-detail-info  申请详情
- src/pages/mini-att/my-approval    我的审批
- src/pages/mini-att/vacation       我的假期
- src/pages/mini-vis/approval       访客审批
- src/pages/mini-vis/approval-task-detail 审批任务详情

只验证页面结构与列表/空态渲染，不点击会触发后端的按钮（签到、提交等），
也不断言接口数据。
"""
from cases.base_case import BaseCase


class AttendancePagesTest(BaseCase):
    """考勤与审批页面渲染"""

    def _open(self, path):
        self.relaunch(path)
        self.wait_for_path(path)

    def test_01_my_attendance_page(self):
        """我的考勤：页面容器、视图 tab、月份栏与日历渲染"""
        self._open("/pages/mini-att/myAtt/index")
        self.assert_exists(".myatt-page")
        self.assert_exists(".att-tabs")
        self.assert_exists(".att-month-bar")
        self.assert_exists(".att-month-text")
        self.assert_exists(".att-calendar")

    def test_02_sign_page(self):
        """签到页：头部信息、时钟与日期渲染"""
        self._open("/pages/mini-att/sign/index")
        self.assert_exists(".sign-page")
        self.assert_exists(".sign-header")
        self.assert_exists(".sign-clock")
        self.assert_exists(".sign-clock-time")
        self.assert_exists(".sign-date-text")

    def test_03_apply_page_structure(self):
        """发起申请：页面容器渲染，表单区块或加载态二者其一存在"""
        self._open("/pages/mini-att/apply/index")
        self.assert_exists(".apply-page")
        self.assert_exists(".apply-body")
        self.assertTrue(
            self.exists(".apply-section") or self.exists(".apply-loading"),
            "发起申请页既没有表单区块也没有加载态",
        )

    def test_04_vacation_page(self):
        """我的假期：假期卡片与额度信息渲染"""
        self._open("/pages/mini-att/vacation/index")
        self.assert_exists(".vacation-page")
        self.assert_exists(".vacation-body")
        self.assertGreaterEqual(len(self.els(".vacation-card")), 1, "我的假期页卡片未渲染")
        self.assert_exists(".vacation-card-title")

    def test_05_my_apply_page(self):
        """我的申请：页面容器与宫格区域渲染"""
        self._open("/pages/mini-att/my-apply/index")
        self.assert_exists(".myapply-page")
        self.assert_exists(".myapply-body")
        self.assert_exists(".myapply-grid")

    def test_06_apply_start_page(self):
        """选择申请类型：页面容器与宫格区域渲染"""
        self._open("/pages/mini-att/apply-start/index")
        self.assert_exists(".applystart-page")
        self.assert_exists(".applystart-body")
        self.assert_exists(".applystart-grid")

    def test_07_apply_detail_list_page(self):
        """申请/审批列表页：tab 与列表或空态渲染"""
        self._open("/pages/mini-att/apply-detail/index")
        self.assert_exists(".detail-page")
        self.assert_exists(".detail-tabs")
        self.assertTrue(
            self.exists(".detail-item") or self.exists(".detail-empty"),
            "列表页既没有列表项也没有空态",
        )

    def test_08_apply_detail_info_page(self):
        """申请详情信息页：页面容器渲染，卡片或加载态二者其一存在"""
        self._open("/pages/mini-att/apply-detail-info/index")
        self.assert_exists(".dinfo-page")
        self.assert_exists(".dinfo-body")
        self.assertTrue(
            self.exists(".dinfo-card") or self.exists(".dinfo-loading"),
            "详情页既没有详情卡片也没有加载态",
        )

    def test_09_my_approval_page(self):
        """我的审批：tab 与列表或空态渲染"""
        self._open("/pages/mini-att/my-approval/index")
        self.assert_exists(".approval-page")
        self.assert_exists(".approval-tabs")
        self.assertTrue(
            self.exists(".approval-item") or self.exists(".approval-empty"),
            "我的审批页既没有列表项也没有空态",
        )

    def test_10_visitor_approval_page(self):
        """访客审批：路由可达（该页在无数据时不上屏业务节点，仅校验落地页）"""
        self._open("/pages/mini-vis/approval/index")
        self.assert_path("pages/mini-vis/approval/index")

    def test_11_approval_task_detail_page(self):
        """审批任务详情：缺 taskId 时应兜底跳回访客首页（页面自身契约）"""
        self.relaunch("/pages/mini-vis/approval-task-detail/index")
        self.wait(2)
        current = self.current_path()
        self.assertTrue(
            current in ("pages/mini-vis/approval-task-detail/index", "pages/mini-vis/index"),
            "审批任务详情页缺参数时应停留在本页或兜底跳回访客首页，实际为 %s" % current,
        )
