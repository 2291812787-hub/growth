#!/usr/bin/env python3
"""生成多个候选 App 图标，供用户挑选。

配色沿用网页：背景 #f7f6f3、墨色 #24211d、蓝 #2f6b9f、绿 #2f6b4f、红 #c2453c。
每版 1024x1024，无圆角（iOS 会自己裁），无透明通道（App Store 要求）。
"""
import os
from PIL import Image, ImageDraw, ImageFont

S = 1024
BG   = (247, 246, 243)
INK  = (36, 33, 29)
BLUE = (60, 120, 172)
GREEN= (47, 107, 79)
RED  = (194, 69, 60)
CARD = (255, 255, 255)
LINE = (236, 231, 222)
FONT_PATH = "/usr/share/fonts/noto/NotoSansCJK-Bold.ttc"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons")


def F(n):
    return ImageFont.truetype(FONT_PATH, n)


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    img.convert("RGB").save(p, optimize=True)
    print(p)
    return p


# ---------------------------------------------------------------- A 档案卡
def icon_a():
    """档案卡：一个编号圆 + 三条递减的记录行。当前已用版本。"""
    img = Image.new("RGB", (S, S), BG); d = ImageDraw.Draw(img)
    pad = 150
    d.rounded_rectangle((pad, pad, S-pad, S-pad), radius=90, fill=CARD, outline=LINE, width=6)
    cx, cy, r = pad+120, pad+130, 62
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=BLUE)
    d.text((cx, cy-4), "1", font=F(84), fill=(255,255,255), anchor="mm")
    x0 = pad+82
    for y, w in zip([pad+270, pad+400, pad+530],
                    [S-2*pad-164, S-2*pad-240, S-2*pad-330]):
        d.rounded_rectangle((x0, y, x0+w, y+28), radius=14, fill=INK)
        d.rounded_rectangle((x0, y+52, x0+int(w*0.55), y+70), radius=9, fill=LINE)
    return save(img, "A-档案卡.png")


# ---------------------------------------------------------------- B 三班网格
def icon_b():
    """首页直接缩略：3 列卡片网格，左上两张打了蓝色头圆。最"就是那个网页"。"""
    img = Image.new("RGB", (S, S), BG); d = ImageDraw.Draw(img)
    m, gap, cols, rows = 168, 26, 3, 3
    w = (S - 2*m - gap*(cols-1)) // cols
    h = (S - 2*m - gap*(rows-1)) // rows
    for r in range(rows):
        for c in range(cols):
            x = m + c*(w+gap); y = m + r*(h+gap)
            d.rounded_rectangle((x, y, x+w, y+h), radius=30, fill=CARD, outline=LINE, width=5)
            # 头像圆
            cr = int(w*0.26)
            ccx, ccy = x+w//2, y+int(h*0.36)
            d.ellipse((ccx-cr, ccy-cr, ccx+cr, ccy+cr), fill=BLUE)
            # 一行浅色"名字条"
            bw = int(w*0.62)
            d.rounded_rectangle((ccx-bw//2, y+int(h*0.68), ccx+bw//2, y+int(h*0.68)+18),
                                radius=9, fill=(200, 196, 188))
    # 第一张给个高分绿条，暗示"100 分"
    x, y = m, m
    bw = int(w*0.5)
    d.rounded_rectangle((x+w//2-bw//2, y+int(h*0.84), x+w//2+bw//2, y+int(h*0.84)+20),
                        radius=10, fill=GREEN)
    return save(img, "B-三班网格.png")


# ---------------------------------------------------------------- C 一百分
def icon_c():
    """大字「档案」：墨底白字，下面一条蓝色进度。最简洁，缩到 40pt 也认得出。"""
    img = Image.new("RGB", (S, S), INK); d = ImageDraw.Draw(img)
    d.text((S//2, S//2-200), "成长", font=F(250), fill=(247, 246, 243), anchor="mm")
    d.rounded_rectangle((S//2-210, S//2-40, S//2+210, S//2-24), radius=8, fill=BLUE)
    d.text((S//2, S//2+180), "档案", font=F(250), fill=(247, 246, 243), anchor="mm")
    return save(img, "C-打字-墨底.png")


# ---------------------------------------------------------------- D 逐级柱状
def icon_d():
    """成长：蓝底上四根递增的柱子，顶上一个小圆点。抽象但一眼知道是"往上"。"""
    img = Image.new("RGB", (S, S), BLUE); d = ImageDraw.Draw(img)
    base_y = 790
    bars = [(260, 660), (430, 520), (600, 380), (770, 240)]  # (x, 顶端 y) 依次升高
    for cx, top in bars:
        d.rounded_rectangle((cx-72, top, cx+72, base_y), radius=34, fill=(247, 246, 243))
    return save(img, "D-成长柱.png")


# ---------------------------------------------------------------- E 圆环 100
def icon_e():
    """分数圆环：白底 + 蓝色进度环（约 96%）+ 中间「100」。呼应口算评分。"""
    img = Image.new("RGB", (S, S), BG); d = ImageDraw.Draw(img)
    cx = cy = S//2; r = 330; wd = 76
    d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=LINE, width=wd)
    d.arc((cx-r, cy-r, cx+r, cy+r), start=-90, end=-90+int(360*0.96),
          fill=BLUE, width=wd)
    d.text((cx, cy-70), "100", font=F(230), fill=INK, anchor="mm")
    d.text((cx, cy+130), "成长档案", font=F(96), fill=(150, 144, 138), anchor="mm")
    return save(img, "E-分数环.png")


# ---------------------------------------------------------------- F 简洁圆点
def icon_f():
    """最克制：米白底，一个蓝色大圆里嵌着白色小圆 + 三行墨条。接近 A 但更图形化。"""
    img = Image.new("RGB", (S, S), BG); d = ImageDraw.Draw(img)
    cx, cy, r = S//2, 380, 250
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=BLUE)
    d.ellipse((cx-110, cy-110, cx+110, cy+110), fill=(247, 246, 243))
    for i, w in enumerate([420, 330, 240]):
        y = 730 + i*70
        d.rounded_rectangle((cx-w//2, y, cx+w//2, y+34), radius=17, fill=INK)
    return save(img, "F-圆点简版.png")


if __name__ == "__main__":
    import sys
    fns = {"a": icon_a, "b": icon_b, "c": icon_c, "d": icon_d, "e": icon_e, "f": icon_f}
    pick = sys.argv[1:] or list(fns)
    for k in pick:
        fns[k]()