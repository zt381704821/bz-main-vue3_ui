# -*- coding: utf-8 -*-
import minium


class ProbeTest(minium.MiniTest):
    def test_01_probe_hello(self):
        page = self.page
        element = page.get_element(".hello")
        print("PROBE PAGE: %s" % page.path)
        print("PROBE TEXT: %s" % element.inner_text)
        self.assertIn("hello", element.inner_text)
