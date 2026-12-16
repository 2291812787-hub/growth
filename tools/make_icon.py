#!/usr/bin/env python3
"""生成 1024x1024 的 App 图标。

配色取自网页本身：背景 #f7f6f3，卡片白，编号圆圈 #2f6b9f（页面上那个蓝），
文字 #24211d。图形是一张「档案卡」：三行横线 + 左上角圆点，
对应首页那个 3 列卡片网格。
"""
import os
from PIL import Image, ImageDraw, ImageFont

S = 1024
BG = (247, 246, 243)
INK = (36, 33, 29)
BLUE = (47, 107, 159)
CARD = (255, 255, 255)
LINE = (236, 231, 222)

img = Image.new("RGB", (S, S), BG)
d = ImageDraw.Draw(img)

# 卡片：居中、留边
pad = 150
card = (pad, pad, S - pad, S - pad)
d.rounded_rectangle(card, radius=90, fill=CARD, outline=LINE, width=6)

# 左上角编号圆
cx, cy, r = pad + 120, pad + 130, 62
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLUE)
font = None
for p in ("/usr/share/fonts/noto/NotoSansCJK-Bold.ttc",):
    if os.path.exists(p):
        font = ImageFont.truetype(p, 84)
        break
if font:
    d.text((cx, cy - 4), "1", font=font, fill=(255, 255, 255), anchor="mm")

# 三条「记录」横线，长度递减 —— 读起来像一份档案
x0 = pad + 82
ys = [pad + 270, pad + 400, pad + 530]
widths = [S - 2 * pad - 164, S - 2 * pad - 240, S - 2 * pad - 330]
for y, w in zip(ys, widths):
    d.rounded_rectangle((x0, y, x0 + w, y + 28), radius=14, fill=INK)
    # 下面一条浅色副行
    d.rounded_rectangle((x0, y + 52, x0 + int(w * 0.55), y + 52 + 18),
                        radius=9, fill=LINE)

img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "..", "Resources/Assets.xcassets/AppIcon.appiconset/icon-1024.png"))
print("icon written")