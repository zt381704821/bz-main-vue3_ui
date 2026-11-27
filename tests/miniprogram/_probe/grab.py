# -*- coding: utf-8 -*-
from PIL import ImageGrab

path = r"F:\XCX\xcx\bz-main-vue3\tests\miniprogram\screen.png"
img = ImageGrab.grab(all_screens=True)
img.save(path)
print("saved", img.size)
