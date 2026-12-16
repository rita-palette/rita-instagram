#!/usr/bin/env python3
"""文字だけの告知画像（1080x1350, JPEG）を作る。
使い方: python3 scripts/make_card.py OUT.jpg "小見出し" "大見出し1行目|2行目" "本文1|本文2|..." "下部の帯"
"""
import sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
W, H = 1080, 1350
BG = (255, 250, 243)
INK = (58, 52, 64)
DOTS = [(240, 128, 128), (247, 191, 84), (120, 196, 160), (110, 160, 220), (186, 140, 214)]


def f(size):
    return ImageFont.truetype(FONT, size)


def center(d, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)


def main(out, kicker, title, body, band):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # パレットの色の丸
    for i, c in enumerate(DOTS):
        x = W / 2 + (i - 2) * 70
        d.ellipse((x - 22, 150, x + 22, 194), fill=c)
    center(d, 260, kicker, f(44), (150, 140, 155))
    y = 360
    for line in title.split("|"):
        center(d, y, line, f(92), INK)
        y += 120
    y += 50
    for line in body.split("|"):
        center(d, y, line, f(46), INK)
        y += 78
    d.rectangle((0, H - 190, W, H), fill=INK)
    center(d, H - 130, band, f(50), (255, 255, 255))
    im.save(out, "JPEG", quality=92)


if __name__ == "__main__":
    main(*sys.argv[1:6])
