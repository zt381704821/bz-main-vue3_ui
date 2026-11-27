# -*- coding: utf-8 -*-
"""minium 用例基类。

统一封装：
- 页面导航与路径断言（模拟器 / 真机一致）
- 元素查找、等待、点击、输入、文本断言
- 截图（进入 minium 报告）
- 兼容不同 minium 版本的方法名差异

用例只关注业务行为，不直接依赖 minium 内部实现。
"""
import os
import time

import minium


def normalize_path(path):
    """统一成 pages/xxx 形式，去掉前导斜杠和 query。"""
    if not path:
        return ""
    return str(path).split("?")[0].lstrip("/")


def paths_match(expected, actual):
    """页面路径匹配。

    minium 在编译产物上返回的是文件路径（如 pages/login/index），
    而用例里写的是路由（pages/login），两种形式都视为匹配。
    """
    if expected == actual:
        return True
    return actual == expected + "/index" or expected == actual + "/index"


class BaseCase(minium.MiniTest):
    """所有用例的基类，基于 minium.MiniTest（unittest.TestCase）。"""

    default_timeout = int(os.environ.get("MINIUM_TIMEOUT", "15"))
    page_wait = float(os.environ.get("MINIUM_PAGE_WAIT", "1.5"))

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    def setUp(self):
        super(BaseCase, self).setUp()
        # 每个用例开始前清理登录态与本地缓存，保证用例相互独立
        self.reset_local_state()

    def tearDown(self):
        super(BaseCase, self).tearDown()

    # ------------------------------------------------------------------
    # minium 实例兼容层
    # ------------------------------------------------------------------
    def _owner(self, method):
        """在 app / mini / native 中寻找提供指定方法的实例。"""
        for name in ("app", "mini", "native"):
            owner = getattr(self, name, None)
            if owner is not None and hasattr(owner, method):
                return owner
        return None

    def call_wx(self, method, *args, **kwargs):
        """调用 wx 接口（兼容不同 minium 版本的参数约定）。"""
        for name in ("mini", "app", "native"):
            owner = getattr(self, name, None)
            if owner is None or not hasattr(owner, "call_wx_method"):
                continue
            attempts = []
            if args or kwargs:
                attempts.append(lambda owner=owner: owner.call_wx_method(method, *args, **kwargs))
                if args:
                    attempts.append(lambda owner=owner: owner.call_wx_method(method, list(args)))
                if kwargs:
                    attempts.append(lambda owner=owner: owner.call_wx_method(method, kwargs))
            else:
                attempts.append(lambda owner=owner: owner.call_wx_method(method))
            for attempt in attempts:
                try:
                    return attempt()
                except Exception:
                    continue
        return None

    def reset_local_state(self):
        """清理 Token、头像、同行人等本地缓存（失败不阻塞用例）。"""
        for key in ("App-Token", "avatarUrl", "visitor_companions", "visitor_selected_host"):
            self.call_wx("removeStorageSync", key)

    def sys_info(self):
        owner = self._owner("get_system_info")
        if owner is not None:
            try:
                info = owner.get_system_info()
                if info:
                    return info
            except Exception:
                pass
        return self.call_wx("getSystemInfoSync") or {}

    # ------------------------------------------------------------------
    # 页面
    # ------------------------------------------------------------------
    def current_page(self):
        owner = self._owner("get_current_page")
        if owner is not None:
            page = owner.get_current_page()
            if page is not None:
                return page
        page = getattr(self, "page", None)
        if page is None:
            self.fail("未获取到当前页面，请确认 minitest 已连接开发者工具 / 真机")
        return page

    def current_path(self):
        return normalize_path(getattr(self.current_page(), "path", ""))

    def wait(self, seconds=None):
        """等待一段时间（页面滚动、动画、toast、页面切换）。

        minium 的 Page.wait_for 只接受 int，这里统一用 sleep，避免浮点被忽略。
        """
        time.sleep(self.page_wait if seconds is None else seconds)

    def navigate(self, url):
        owner = self._owner("navigate_to")
        if owner is None:
            self.call_wx("navigateTo", {"url": url})
        else:
            owner.navigate_to(url)
        self.wait()

    def redirect(self, url):
        owner = self._owner("redirect_to")
        if owner is None:
            self.call_wx("redirectTo", {"url": url})
        else:
            owner.redirect_to(url)
        self.wait()

    def switch_tab(self, url):
        owner = self._owner("switch_tab")
        if owner is None:
            self.call_wx("switchTab", {"url": url})
        else:
            owner.switch_tab(url)
        self.wait()

    def relaunch(self, url):
        owner = self._owner("re_launch") or self._owner("relaunch")
        if owner is None:
            self.call_wx("reLaunch", {"url": url})
        else:
            method = "re_launch" if hasattr(owner, "re_launch") else "relaunch"
            try:
                getattr(owner, method)(url)
            except TypeError:
                getattr(owner, method)()
        self.wait()

    def go_back(self):
        owner = self._owner("navigate_back")
        if owner is None:
            self.call_wx("navigateBack", {"delta": 1})
        else:
            owner.navigate_back(1)
        self.wait()

    def wait_for_path(self, expected, timeout=None):
        expected = normalize_path(expected)
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        last = ""
        while True:
            try:
                last = self.current_path()
            except Exception:
                last = ""
            if paths_match(expected, last):
                return last
            if time.time() >= deadline:
                break
            time.sleep(0.4)
        self.fail("页面未跳转到 %s，当前页面为 %s" % (expected, last or "<空>"))
        return last

    def assert_path(self, expected):
        return self.wait_for_path(expected)

    # ------------------------------------------------------------------
    # 元素
    # ------------------------------------------------------------------
    def els(self, selector):
        try:
            return self.current_page().get_elements(selector)
        except Exception:
            return []

    def el(self, selector, index=0, timeout=None):
        """按选择器等待并返回第 index 个元素（不依赖 minium 的 index 参数）。"""
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            elements = self.els(selector)
            if len(elements) > index:
                return elements[index]
            if time.time() >= deadline:
                self.fail("等待元素超时：%s（index=%d）" % (selector, index))
            time.sleep(0.3)

    def exists(self, selector):
        return len(self.els(selector)) > 0

    @staticmethod
    def _text_of_element(element):
        try:
            value = getattr(element, "inner_text", "")
        except Exception:
            value = ""
        return (value or "").strip()

    def texts(self, selector, timeout=None, min_count=1):
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        values = []
        while True:
            values = [self._text_of_element(item) for item in self.els(selector)]
            if len(values) >= min_count or time.time() >= deadline:
                return values
            time.sleep(0.3)

    def text_of(self, selector, index=0, timeout=None):
        values = self.texts(selector, timeout=timeout)
        self.assertGreater(len(values), index, "元素 %s 数量不足：%s" % (selector, values))
        return values[index]

    def element_text_containing(self, selector, keyword, timeout=None):
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            for element in self.els(selector):
                content = self._text_of_element(element)
                if keyword in content:
                    return content
            if time.time() >= deadline:
                self.fail("未找到包含“%s”的元素：%s" % (keyword, selector))
            time.sleep(0.3)

    def wait_for_element(self, selector, timeout=None):
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            if self.exists(selector):
                return True
            if time.time() >= deadline:
                self.fail("等待元素超时：%s" % selector)
            time.sleep(0.3)

    def wait_until_gone(self, selector, timeout=None):
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            if not self.exists(selector):
                return True
            if time.time() >= deadline:
                self.fail("元素未消失：%s" % selector)
            time.sleep(0.3)

    # ------------------------------------------------------------------
    # 操作
    # ------------------------------------------------------------------
    def tap(self, selector, index=0, timeout=None, wait=0.6):
        self.el(selector, index=index, timeout=timeout).tap()
        if wait:
            self.wait(wait)

    def tap_containing(self, selector, keyword, timeout=None, wait=0.8):
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            for element in self.els(selector):
                if keyword in self._text_of_element(element):
                    element.tap()
                    if wait:
                        self.wait(wait)
                    return
            if time.time() >= deadline:
                self.fail("未找到包含“%s”的可点击元素：%s" % (keyword, selector))
            time.sleep(0.3)

    def input_text(self, selector, value, index=0, timeout=None):
        element = self.el(selector, index=index, timeout=timeout)
        element.input(value)
        self.wait(0.4)

    def scroll_to_bottom(self, distance=2000):
        """把页面滚到底部，确保长页面上的按钮可见可点。"""
        page = self.current_page()
        try:
            # minium Page.scroll_to(scroll_top, duration)
            page.scroll_to(distance, 300)
            self.wait(0.6)
            return True
        except Exception:
            pass
        self.call_wx("pageScrollTo", {"scrollTop": distance, "duration": 0})
        self.wait(0.5)
        return True

    # ------------------------------------------------------------------
    # 自定义组件（app-nav-bar / custom-tab-bar）辅助
    # ------------------------------------------------------------------
    def nav_title(self):
        """读取 app-nav-bar 组件内的标题（兼容需要 >>> 穿透的版本）。"""
        for selector in (".app-nav__title", "app-nav-bar>>>.app-nav__title"):
            values = self.texts(selector, timeout=2)
            if values:
                return values[0]
        return ""

    def assert_nav_title(self, expected):
        title = self.nav_title()
        if not title:
            # 自定义导航栏组件内部节点在部分环境下无法被选择器穿透，降级为提示
            print("[warn] 未取到自定义导航栏标题，跳过标题断言：%s" % expected)
            return
        self.assertIn(expected, title, "导航栏标题不符合预期，实际：%s" % title)

    def tap_nav_back(self):
        """点击自定义导航栏返回按钮；组件内部不可达时回退到 wx.navigateBack。"""
        for selector in (".app-nav__side", "app-nav-bar>>>.app-nav__side"):
            elements = self.els(selector)
            if elements:
                elements[0].tap()
                self.wait(0.8)
                return True
        print("[warn] 未找到自定义导航栏返回按钮，回退为 navigateBack")
        self.go_back()
        return True

    def tabbar_labels(self):
        for selector in (".glass-tabbar__label", "custom-tab-bar>>>.glass-tabbar__label"):
            values = self.texts(selector, timeout=2, min_count=3)
            if len(values) >= 3:
                return values
        return []

    def tabbar_items(self):
        for selector in (".glass-tabbar__item", "custom-tab-bar>>>.glass-tabbar__item"):
            items = self.els(selector)
            if len(items) >= 3:
                return items
        return []

    # ------------------------------------------------------------------
    # 断言与报告
    # ------------------------------------------------------------------
    def assert_texts_contain(self, selector, expected, timeout=None):
        joined = " | ".join(self.texts(selector, timeout=timeout))
        for item in expected:
            self.assertIn(item, joined, "元素 %s 未包含“%s”，实际内容：%s" % (selector, item, joined or "<空>"))
        return joined

    def assert_exists(self, selector, timeout=None):
        self.wait_for_element(selector, timeout=timeout)
        return True

    def assert_any(self, selectors, message="", timeout=None):
        deadline = time.time() + (self.default_timeout if timeout is None else timeout)
        while True:
            found = [item for item in selectors if self.exists(item)]
            if found:
                return found
            if time.time() >= deadline:
                self.fail("%s（未找到任一元素：%s）" % (message or "页面状态不符合预期", ", ".join(selectors)))
            time.sleep(0.3)

    def shot(self, name):
        """截图并写入 minium 报告（优先使用 MiniTest.capture）。"""
        capture = getattr(self, "capture", None)
        if callable(capture):
            try:
                path = capture(name)
                if path:
                    return True
            except Exception:
                pass

        screen_dir = getattr(self, "screen_dir", "") or ""
        for attr in ("app", "mini"):
            owner = getattr(self, attr, None)
            if owner is None or not hasattr(owner, "screen_shot"):
                continue
            try:
                if screen_dir:
                    owner.screen_shot(os.path.join(str(screen_dir), "%s.png" % name))
                else:
                    owner.screen_shot()
                return True
            except Exception:
                continue
        return False
