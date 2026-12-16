#!/usr/bin/env python3
"""童趣版 App 图标候选 —— 给小学生成长档案用。

设计取向：高饱和、圆润、有手绘感、图形简单到缩到 40pt 也认得出。
刻意避开「白卡片 + 灰线 + 墨条」这套办公感语言。
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

S = 1024
FONT_B = "/usr/share/fonts/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/noto/NotoSansCJK-Regular.ttc"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons_kid")


def F(n, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, n)


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    img.convert("RGB").save(p, optimize=True)
    print(p)
    return p


# 童趣配色
SKY    = (126, 200, 255)
SKY_D  = (86, 178, 245)
YELLOW = (255, 213, 79)
ORANGE = (255, 152, 76)
CORAL  = (255, 111, 97)
MINT   = (110, 231, 183)
GREEN  = (76, 196, 121)
PURPLE = (167, 139, 250)
PINK   = (255, 138, 190)
CREAM  = (255, 250, 240)
INK    = (61, 52, 45)


def shadow_round(d, box, r, fill, sh=(0, 4), blur_alpha=40):
    """带一点点底部阴影的圆角块，制造"贴纸"感"""
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0+sh[0], y0+sh[1], x1+sh[0], y1+sh[1]), radius=r,
                        fill=tuple(int(c*0.82) for c in fill))
    d.rounded_rectangle(box, radius=r, fill=fill)


# --------------------------------------------------------------- 1 笑脸小书
def k1():
    """蓝色底 + 一本打开的绘本，书页上有个笑脸。最直接的"小朋友"信号。"""
    img = Image.new("RGB", (S, S), SKY); d = ImageDraw.Draw(img)
    # 背景几颗星星点点
    for (x, y, r, c) in [(160,170,18,(255,255,255)),(870,220,14,(255,255,255)),
                         (120,860,12,(255,255,255)),(920,830,16,(255,255,255))]:
        d.ellipse((x-r, y-r, x+r, y+r), fill=c)

    # 书：两个对称的圆角页
    cx, cy = S//2, 520
    spread = 250
    top, bot = cy-170, cy+230
    d.rounded_rectangle((cx-spread-40, top-20, cx-20, bot+20), radius=70, fill=(255,255,255))
    d.rounded_rectangle((cx+20, top-20, cx+spread+40, bot+20), radius=70, fill=(255,255,255))
    # 中缝
    d.rectangle((cx-22, top-10, cx+22, bot+10), fill=(210, 226, 240))
    # 左页的彩色行
    for i, c in enumerate([CORAL, YELLOW, MINT]):
        y = top + 40 + i*70
        d.rounded_rectangle((cx-spread-6, y, cx-30-6, y+26), radius=13, fill=c)
    # 右页：笑脸
    fx, fy, fr = cx+130, cy+10, 78
    d.ellipse((fx-fr, fy-fr, fx+fr, fy+fr), fill=YELLOW)
    d.ellipse((fx-30, fy-24, fx-12, fy-6), fill=INK)
    d.ellipse((fx+12, fy-24, fx+30, fy-6), fill=INK)
    d.arc((fx-42, fy-6, fx+42, fy+56), start=20, end=160, fill=INK, width=10)

    # 底部：五角星奖章
    star(img, d, S//2, bot-10, 62, ORANGE)
    return save(img, "1-笑脸绘本.png")


def star(img, d, cx, cy, r, fill, outline=None):
    pts = []
    for i in range(10):
        ang = -math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*0.44
        pts.append((cx+rr*math.cos(ang), cy+rr*math.sin(ang)))
    d.polygon(pts, fill=fill, outline=outline)


# --------------------------------------------------------------- 2 彩色小人
def k2():
    """黄底 + 一个圆头小人的身体是三根彩色蜡笔条。像小学的彩色铅笔盒。"""
    img = Image.new("RGB", (S, S), YELLOW); d = ImageDraw.Draw(img)
    # 圆头
    cx, cy, r = S//2, 330, 150
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255,255,255))
    d.ellipse((cx-52, cy-30, cx-18, cy+4), fill=INK)
    d.ellipse((cx+18, cy-30, cx+52, cy+4), fill=INK)
    d.arc((cx-58, cy+10, cx+58, cy+90), start=15, end=165, fill=INK, width=12)
    # 三根彩条当身体
    bars = [(cx-190, CORAL), (cx-60, MINT), (cx+70, PURPLE)]
    for x, c in bars:
        d.rounded_rectangle((x, cy+180, x+120, cy+560), radius=60, fill=c)
    return save(img, "2-彩色小人.png")


# --------------------------------------------------------------- 3 星星成绩单
def k3():
    """紫底 + 一张卷起来的成绩单，上面三颗星。童趣但不幼稚。"""
    img = Image.new("RGB", (S, S), PURPLE); d = ImageDraw.Draw(img)
    # 纸
    shadow_round(d, (200, 180, 824, 840), 60, (255, 252, 245))
    # 三条横线
    for i, (y, w) in enumerate([(340, 440), (440, 360), (540, 480)]):
        d.rounded_rectangle((260, y, 260+w, y+30), radius=15, fill=(226, 220, 210))
    # 三颗星
    for i, c in enumerate([CORAL, YELLOW, MINT]):
        star(img, d, 300+i*150, 690, 62, c)
    return save(img, "3-星星成绩单.png")


# --------------------------------------------------------------- 4 彩虹弧
def k4():
    """米白底 + 一道彩虹 + 底下一个小房子。温暖的"上学路"意象。"""
    img = Image.new("RGB", (S, S), CREAM); d = ImageDraw.Draw(img)
    cx, cy = S//2, 720
    bands = [(430, CORAL), (350, ORANGE), (270, YELLOW), (190, MINT), (110, SKY)]
    for r, c in bands:
        d.arc((cx-r, cy-r, cx+r, cy+r), start=180, end=360, fill=c, width=82)
    # 小房子
    d.rounded_rectangle((cx-130, cy-70, cx+130, cy+150), radius=24, fill=(255,255,255))
    d.polygon([(cx-170, cy-70), (cx+170, cy-70), (cx, cy-230)], fill=CORAL)
    d.rounded_rectangle((cx-46, cy+20, cx+46, cy+150), radius=16, fill=YELLOW)
    return save(img, "4-彩虹小屋.png")


# --------------------------------------------------------------- 5 圆脸大头
def k5():
    """珊瑚底 + 一个大大的圆脸（简笔卡通），头顶一撮呆毛。最"一年级"。"""
    img = Image.new("RGB", (S, S), CORAL); d = ImageDraw.Draw(img)
    cx, cy, r = S//2, 540, 300
    # 呆毛
    d.arc((cx-70, cy-r-70, cx+70, cy-r+40), start=200, end=340, fill=INK, width=16)
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255, 248, 230))
    # 腮红
    d.ellipse((cx-250, cy+40, cx-160, cy+130), fill=(255, 180, 175))
    d.ellipse((cx+160, cy+40, cx+250, cy+130), fill=(255, 180, 175))
    # 眼睛
    d.ellipse((cx-120, cy-70, cx-50, cy+10), fill=INK)
    d.ellipse((cx+50, cy-70, cx+120, cy+10), fill=INK)
    # 笑
    d.arc((cx-130, cy+20, cx+130, cy+200), start=10, end=170, fill=INK, width=18)
    return save(img, "5-大笑脸.png")


# --------------------------------------------------------------- 6 蜡笔 + 名字
def k6():
    """绿底 + 一支斜着的彩色蜡笔 + 「成长」二字。有童趣又说明了用途。"""
    img = Image.new("RGB", (S, S), MINT); d = ImageDraw.Draw(img)
    # 蜡笔主体（用旋转图层画）
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    bx0, by0 = 480, 250
    ld.rounded_rectangle((bx0, by0, bx0+180, by0+560), radius=40, fill=ORANGE+(255,))
    ld.polygon([(bx0, by0+30), (bx0+90, by0-110), (bx0+180, by0+30)], fill=CORAL+(255,))
    ld.rounded_rectangle((bx0+20, by0+380, bx0+160, by0+560), radius=30, fill=YELLOW+(255,))
    layer = layer.rotate(-18, resample=Image.BICUBIC, center=(240, 520))
    img.paste(layer, (0, 0), layer)
    d.text((S//2, 830), "成长档案", font=F(150), fill=(34, 88, 60), anchor="mm")
    return save(img, "6-蜡笔成长.png")


# --------------------------------------------------------------- 7 糖果格
def k7():
    """每个格子一块糖色 —— 童趣版的"九宫格档案"。先前 B 版的彩色化。"""
    img = Image.new("RGB", (S, S), CREAM); d = ImageDraw.Draw(img)
    colors = [CORAL, YELLOW, MINT, SKY, PINK, PURPLE, ORANGE, GREEN, YELLOW]
    m, gap = 150, 26
    w = (S-2*m-gap*2)//3
    for i, c in enumerate(colors):
        x = m + (i % 3)*(w+gap); y = m + (i//3)*(w+gap)
        d.rounded_rectangle((x, y, x+w, y+w), radius=48, fill=c)
        # 每个格子里一个小白点（"一个孩子"）
        ccx, ccy, rr = x+w//2, y+w//2, w//5
        d.ellipse((ccx-rr, ccy-rr*1.2, ccx+rr, ccy+rr*0.8), fill=(255,255,255))
        d.arc((ccx-rr*1.6, ccy+rr*0.2, ccx+rr*1.6, ccy+rr*1.8), start=200, end=340,
              fill=(255,255,255), width=14)
    return save(img, "7-糖果格.png")


if __name__ == "__main__":
    import sys
    fns = {"1": k1, "2": k2, "3": k3, "4": k4, "5": k5, "6": k6, "7": k7}
    for k in (sys.argv[1:] or list(fns)):
        fns[k]()