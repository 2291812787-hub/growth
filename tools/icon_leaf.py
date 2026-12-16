#!/usr/bin/env python3
"""把两个绿叶小人做成 App 图标。

原图只有 400x378 且是白底 JPEG，直接贴 1024 会糊、还会带白边。
流程：
  1. 放大（LANCZOS）+ 轻微锐化
  2. 从白底抠出主体 -> 得到 alpha（按"离白有多远"算，边缘半透明过渡）
  3. 底部被裁切的部分补齐：把最后一行的颜色往下延展一点点，
     让脚是"踩在画布下沿"的效果而不是被刀切断
  4. 分别贴在几种背景色上出图
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

SRC = "/var/minis/attachments/uploads/23883.jpg"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons_leaf")
FONT_B = "/usr/share/fonts/noto/NotoSansCJK-Bold.ttc"
S = 1024


def cutout() -> Image.Image:
    im = Image.open(SRC).convert("RGB")
    im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=115, threshold=2))

    a = np.asarray(im).astype(np.float32)
    # 离纯白的距离（用最小值通道，绿色主体离白很远，白底接近 0）
    dist = 255.0 - a.min(axis=2)
    # 0..~18 是 JPEG 白底噪声，压到 0；18..40 做半透明过渡
    alpha = np.clip((dist - 16.0) / 26.0, 0, 1)
    alpha = (alpha * 255).astype(np.uint8)

    rgba = np.dstack([a, alpha]).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    # 把边缘的白边去掉：alpha 过渡区做一点收边
    a_mask = out.getchannel("A").filter(ImageFilter.MinFilter(3))
    out.putalpha(a_mask)
    return out


def fit(subject: Image.Image, canvas: int, scale: float, offset_y: float,
        bg: Image.Image) -> Image.Image:
    """把主体按比例缩放到画布上，底部对齐（脚踩到画布底边）"""
    # 目标宽度
    tw = int(canvas * scale)
    ratio = tw / subject.width
    th = int(subject.height * ratio)
    s2 = subject.resize((tw, max(th, 1)), Image.LANCZOS)

    base = bg.copy().convert("RGBA")
    x = (canvas - tw) // 2
    y = int(canvas * offset_y)
    # 如果超出下边界，往上抬
    if y + s2.height > canvas + int(canvas * 0.02):
        y = canvas - s2.height + int(canvas * 0.02)
    y = max(y, int(-canvas * 0.02))
    base.alpha_composite(s2, (x, y))
    return base.convert("RGB")


def fill_bg(color, size=S):
    return Image.new("RGB", (size, size), color)


def gradient_bg(top_c, bot_c, size=S):
    img = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / (size - 1)
        c = tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=c)
    return img


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    img.save(p, optimize=True)
    print(p)


def main():
    subj = cutout()
    subj.save(os.path.join(OUT, "_subject.png")) if os.path.isdir(OUT) else None
    os.makedirs(OUT, exist_ok=True)
    subj.save(os.path.join(OUT, "_subject.png"))

    # L1 白底 —— 最贴近原图，最保险
    save(fit(subj, S, 0.86, 0.12, fill_bg((255, 255, 255))), "L1-白底.png")

    # L2 浅黄底 —— 呼应绿色，暖一点
    save(fit(subj, S, 0.86, 0.12, fill_bg((255, 246, 214))), "L2-浅黄底.png")

    # L3 天蓝渐变 —— 童趣、主屏上跳
    save(fit(subj, S, 0.86, 0.12, gradient_bg((214, 240, 255), (255, 214, 140))),
         "L3-天空渐变.png")

    # L4 浅绿底 —— 和角色同色系，但靠明度分离
    save(fit(subj, S, 0.86, 0.12, fill_bg((234, 248, 225))), "L4-浅绿底.png")

    # L5 白底 + 小字"成长档案"，试试加不加字更好
    bg = fill_bg((255, 255, 255))
    d = ImageDraw.Draw(bg)
    d.text((S // 2, 952), "成长档案", font=ImageFont.truetype(FONT_B, 92),
           fill=(52, 84, 40), anchor="mm")
    save(fit(subj, S, 0.74, 0.05, bg), "L5-白底带字.png")

    # L6 满幅：放大到贴边出血，不留白（iOS 圆角裁切时更"满"）
    save(fit(subj, S, 1.12, 0.06, fill_bg((255, 255, 255))), "L6-满幅白底.png")


if __name__ == "__main__":
    main()