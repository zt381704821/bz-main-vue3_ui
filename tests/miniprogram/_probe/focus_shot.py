# -*- coding: utf-8 -*-
"""把开发者工具窗口置顶并截图。"""
import ctypes
import sys
import time
from ctypes import wintypes

from PIL import ImageGrab

user32 = ctypes.windll.user32
user32.SetWindowPos.argtypes = [
    wintypes.HWND,
    wintypes.HWND,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_uint,
]
user32.SetWindowPos.restype = wintypes.BOOL
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_SHOWWINDOW = 0x0040
HWND_TOPMOST = wintypes.HWND(-1)
SW_RESTORE = 9

hwnds = []


@ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
def _enum(hwnd, _lparam):
    length = user32.GetWindowTextLengthW(hwnd)
    if length > 0:
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value
        keyword = sys.argv[1] if len(sys.argv) > 1 else ""
        if keyword:
            if keyword in title:
                hwnds.append((hwnd, title))
        elif "微信开发者工具" in title or "ioe-xcx" in title or "minium-probe" in title:
            hwnds.append((hwnd, title))
    return True


user32.EnumWindows(_enum, 0)
print("windows:", [t for _, t in hwnds])
for hwnd, title in hwnds:
    user32.ShowWindow(hwnd, SW_RESTORE)
    ok = user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOSIZE | SWP_NOMOVE | SWP_SHOWWINDOW)
    user32.SetForegroundWindow(hwnd)
    print("topmost", ok, title)
    time.sleep(0.4)

time.sleep(1.5)
img = ImageGrab.grab(all_screens=True)
img.save(r"F:\XCX\xcx\bz-main-vue3\tests\miniprogram\screen.png")
print("saved", img.size)
