# -*- coding: utf-8 -*-
"""用例 09：消息列表与消息详情（待办）页。

对应页面：
- src/pages/index.vue（消息首页）
- src/pages/message/detail/index.vue

只验证页面渲染与列表/详情节点，不校验通知数据与后端内容。
"""
from cases.base_case import BaseCase


class MessageDetailTest(BaseCase):
    """消息与消息详情页"""

    def test_01_message_page_cards(self):
        """消息首页：问候语与消息卡片渲染"""
        self.relaunch("/pages/index")
        self.wait_for_path("pages/index")
        self.assert_exists(".msg-header-greeting")
        has_card = self.exists(".msg-card-title") or self.exists(".msg-card-desc")
        self.assertTrue(has_card, "消息首页未渲染消息卡片内容")

    def test_02_message_detail_page_structure(self):
        """消息详情页：标题、统计区与列表容器渲染"""
        self.relaunch("/pages/message/detail/index")
        self.wait_for_path("pages/message/detail/index")
        self.assert_exists(".todo-page")
        self.assert_exists(".todo-nav-title")
        self.assert_exists(".todo-hero")
        self.assert_exists(".todo-list")
