#!/usr/bin/env python3
"""Clearly Innocent — a deterministic, hand-rendered kitchen scene.

A big orange tabby sits bolt upright with its paws neatly together,
staring pointedly at nothing in the opposite direction, beside a mug
that has very recently fallen over all by itself.  Everything is drawn
procedurally with Pillow at 2048x2048 and downscaled to 1024x1024:
layered gradients, thousands of seeded fur strokes, wood grain, tile,
glossy coffee, steam, soft shadows and a final grain pass.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersample factor (2048 -> 1024)
W = 1024 * SS
rng = random.Random(20261223)


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def pts(seq):
    return [(s(x), s(y)) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, top, bottom, y0=0, y1=1024):
    d = ImageDraw.Draw(img)
    for y in range(int(s(y0)), int(s(y1))):
        t = (y - s(y0)) / max(1, s(y1) - s(y0))
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, t))
    return img


def soft_ellipse(base, bb, color, blur=18, alpha=255):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*bb), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(s(blur)))
    base.alpha_composite(layer)


def blob(draw, cx, cy, rx, ry, wobble, phase, fill, outline=None, width=1):
    seq = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = 1 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(7 * a + phase * 2)
        seq.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    draw.polygon(pts(seq), fill=fill, outline=outline, width=int(s(width)) if outline else 1)
    return seq


# ---------------------------------------------------------------- kitchen
def kitchen(img):
    vgrad(img, (250, 226, 190), (232, 190, 150), 0, 660)
    d = ImageDraw.Draw(img, "RGBA")

    # sunlit window, upper left
    d.rounded_rectangle(box(56, 48, 348, 430), radius=s(18), fill=(255, 248, 224), outline=(150, 104, 70), width=int(s(10)))
    for i in range(26):  # sky / garden gradient inside panes
        t = i / 25
        d.rectangle(box(72, 64 + i * 13.4, 332, 78 + i * 13.4), fill=lerp((255, 238, 178), (168, 205, 165), t))
    d.ellipse(box(96, 84, 196, 184), fill=(255, 224, 130))            # morning sun
    soft_ellipse(img, (70, 60, 230, 210), (255, 230, 150), blur=30, alpha=110)
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r in [(120, 330, 62), (210, 356, 78), (300, 332, 58), (250, 300, 46)]:  # garden blobs
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(126, 176, 118, 220))
    for _ in range(240):  # leaves / sparkle in the garden
        x, y = rng.uniform(76, 328), rng.uniform(250, 408)
        d.ellipse(box(x, y, x + rng.uniform(3, 9), y + rng.uniform(2, 6)),
                  fill=rng.choice([(96, 152, 92, 200), (178, 214, 140, 200), (255, 240, 170, 180)]))
    d.rectangle(box(194, 56, 210, 422), fill=(150, 104, 70))
    d.rectangle(box(64, 228, 340, 244), fill=(150, 104, 70))
    # checked curtain, top of window
    for i in range(9):
        x = 62 + i * 32
        d.polygon(pts([(x, 52), (x + 34, 52), (x + 26, 128), (x + 8, 128)]),
                  fill=(214, 92, 78) if i % 2 else (246, 226, 200))
    d.rectangle(box(52, 44, 352, 60), fill=(120, 78, 52))

    # tiled backsplash (glazed teal, clearly readable behind the mug)
    for row in range(4):
        for col in range(13):
            x = 356 + col * 54 + (27 if row % 2 else 0)
            y = 448 + row * 52
            shade = rng.randint(-8, 8)
            d.rounded_rectangle(box(x, y, x + 48, y + 46), radius=s(3),
                                fill=(172 + shade, 208 + shade, 194 + shade),
                                outline=(138, 174, 160), width=int(s(2)))

    # shelf with jars, upper right
    d.rounded_rectangle(box(610, 238, 982, 262), radius=s(8), fill=(146, 96, 60))
    d.rectangle(box(610, 254, 982, 264), fill=(112, 70, 42))
    for x in (646, 918):
        d.polygon(pts([(x, 264), (x + 16, 264), (x + 16, 306)]), fill=(112, 70, 42))
    jars = [(640, 150, 706, 238, (240, 214, 170), (196, 92, 70)),
            (724, 128, 800, 238, (226, 236, 224), (96, 140, 110)),
            (818, 158, 880, 238, (248, 228, 190), (214, 150, 70))]
    for x0, y0, x1, y1, body, lid in jars:
        d.rounded_rectangle(box(x0, y0, x1, y1), radius=s(14), fill=body, outline=(170, 140, 110), width=int(s(3)))
        d.rounded_rectangle(box(x0 - 4, y0 - 18, x1 + 4, y0 + 8), radius=s(8), fill=lid)
        for _ in range(46):  # contents speckle
            x, y = rng.uniform(x0 + 8, x1 - 8), rng.uniform(y0 + 22, y1 - 10)
            d.ellipse(box(x, y, x + 5, y + 4), fill=(150, 110, 76, 150))
        d.rounded_rectangle(box(x0 + 10, y0 + 18, x0 + 24, y1 - 16), radius=s(7), fill=(255, 255, 255, 110))
    # potted plant on the shelf
    d.polygon(pts([(902, 196), (962, 196), (950, 240), (914, 240)]), fill=(198, 104, 74))
    d.rectangle(box(898, 184, 966, 200), fill=(172, 84, 58))
    for i in range(15):
        a = math.radians(-160 + i * 11 + rng.uniform(-5, 5))
        x1, y1 = 932 + 74 * math.cos(a), 188 + 74 * math.sin(a)
        d.line(pts([(932, 190), (x1, y1)]), fill=(84, 138, 84), width=int(s(5)))
        d.ellipse(box(x1 - 15, y1 - 9, x1 + 15, y1 + 9), fill=rng.choice([(104, 166, 96), (78, 140, 82), (140, 190, 116)]))
    # hanging utensils
    for x, col in [(560, (190, 196, 200)), (596, (214, 150, 92))]:
        d.line(pts([(x, 120), (x, 196)]), fill=(120, 90, 64), width=int(s(4)))
        d.ellipse(box(x - 17, 196, x + 17, 248), fill=col, outline=(140, 140, 146), width=int(s(3)))
    # small framed picture
    d.rounded_rectangle(box(428, 84, 548, 206), radius=s(8), fill=(252, 244, 222), outline=(146, 96, 60), width=int(s(9)))
    d.ellipse(box(462, 108, 514, 160), fill=(244, 176, 92))
    d.polygon(pts([(440, 196), (488, 146), (536, 196)]), fill=(120, 170, 120))

    # warm light shaft from the window
    shaft = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shaft)
    sd.polygon(pts([(80, 90), (340, 90), (760, 700), (300, 700)]), fill=(255, 232, 170, 52))
    img.alpha_composite(shaft.filter(ImageFilter.GaussianBlur(s(46))))


def table(img):
    d = ImageDraw.Draw(img, "RGBA")
    # tabletop in perspective + front face
    d.polygon(pts([(0, 648), (1024, 648), (1024, 926), (0, 926)]), fill=(176, 118, 74))
    d.polygon(pts([(0, 926), (1024, 926), (1024, 1024), (0, 1024)]), fill=(128, 82, 50))
    d.rectangle(box(0, 920, 1024, 934), fill=(96, 60, 36))
    # plank seams converging slightly
    for i, x in enumerate(range(-80, 1120, 168)):
        d.line(pts([(x, 648), (x - 60, 926)]), fill=(140, 90, 54, 200), width=int(s(4)))
    d.line(pts([(0, 648), (1024, 648)]), fill=(214, 158, 104), width=int(s(6)))
    # wood grain: long wavy seeded strokes
    for _ in range(300):
        y = rng.uniform(656, 918)
        x = rng.uniform(-40, 900)
        length = rng.uniform(90, 340)
        amp = rng.uniform(0.8, 2.6)
        dark = rng.random() < 0.62
        col = (138, 88, 52, rng.randint(38, 88)) if dark else (214, 160, 106, rng.randint(32, 72))
        seq = [(x + length * t / 24, y + amp * math.sin(t * 0.9 + x)) for t in range(25)]
        d.line(pts(seq), fill=col, width=int(s(rng.uniform(1.2, 2.8))))
    for _ in range(9):  # knots
        x, y = rng.uniform(40, 980), rng.uniform(680, 900)
        for r in (16, 11, 6):
            d.ellipse(box(x - r * 1.7, y - r * 0.55, x + r * 1.7, y + r * 0.55),
                      outline=(120, 76, 44, 170), width=int(s(2.4)))
    # front-face grain
    for _ in range(90):
        y = rng.uniform(940, 1016)
        x = rng.uniform(0, 820)
        d.line(pts([(x, y), (x + rng.uniform(80, 240), y + rng.uniform(-3, 3))]),
               fill=(104, 66, 40, rng.randint(70, 140)), width=int(s(2)))
    # pool of morning light on the boards
    soft_ellipse(img, (40, 640, 720, 940), (255, 226, 160), blur=60, alpha=70)


# ------------------------------------------------------------------- cat
FUR = (238, 154, 74)
FUR_D = (206, 112, 46)
FUR_DD = (170, 84, 34)
CREAM = (255, 238, 214)


def fur_strokes(img, mask, count, length=(10, 26), angle=math.pi / 2, spread=0.55):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(count):
        x, y = rng.uniform(120, 640), rng.uniform(150, 920)
        a = angle + rng.uniform(-spread, spread)
        ln = rng.uniform(*length)
        col = rng.choice([(255, 190, 120, 52), (222, 128, 58, 52),
                          (255, 214, 160, 46), (196, 102, 42, 46)])
        d.line(pts([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))]),
               fill=col, width=int(s(rng.uniform(1.6, 3.0))))
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", img.size, 0), mask))
    img.alpha_composite(layer)


def cat(img):
    # ground shadow
    soft_ellipse(img, (150, 820, 610, 946), (70, 38, 20), blur=26, alpha=150)
    d = ImageDraw.Draw(img, "RGBA")

    # tail curled around the right side, tip pointing at the mug
    tail = [(520, 872), (610, 880), (676, 852), (692, 812)]
    for wdt, col in [(64, FUR_D), (52, FUR)]:
        d.line(pts(tail), fill=col, width=int(s(wdt)), joint="curve")
        for x, y in tail:
            d.ellipse(box(x - wdt / 2, y - wdt / 2, x + wdt / 2, y + wdt / 2), fill=col)
    for t in (0.18, 0.42, 0.66, 0.88):  # tail rings
        i = t * (len(tail) - 1)
        j = int(i)
        x = tail[j][0] + (tail[min(j + 1, 3)][0] - tail[j][0]) * (i - j)
        y = tail[j][1] + (tail[min(j + 1, 3)][1] - tail[j][1]) * (i - j)
        d.arc(box(x - 30, y - 30, x + 30, y + 30), start=300, end=120, fill=FUR_DD, width=int(s(11)))

    # sitting body: haunches + upright torso
    d.ellipse(box(168, 612, 588, 924), fill=FUR)                       # haunches
    d.polygon(pts([(238, 900), (262, 520), (330, 452), (452, 452), (512, 530), (530, 900)]), fill=FUR)
    d.ellipse(box(238, 440, 530, 700), fill=FUR)
    # cream chest bib
    d.polygon(pts([(316, 520), (452, 520), (478, 780), (428, 908), (340, 908), (292, 760)]), fill=CREAM)
    d.ellipse(box(300, 486, 468, 640), fill=CREAM)
    # haunch stripes
    for side in (-1, 1):
        for i in range(4):
            x = 384 + side * (128 + i * 10)
            y = 660 + i * 52
            d.arc(box(x - 62, y - 26, x + 62, y + 40), start=200 if side < 0 else -20,
                  end=340 if side < 0 else 160, fill=FUR_D, width=int(s(13)))
    # front legs, paws neatly together (the alibi pose)
    for x0 in (322, 398):
        d.rounded_rectangle(box(x0, 640, x0 + 62, 902), radius=s(30), fill=FUR)
        d.rounded_rectangle(box(x0 + 8, 652, x0 + 26, 880), radius=s(9), fill=(255, 196, 132, 160))
        for i in range(3):
            d.arc(box(x0 + 2, 676 + i * 56, x0 + 60, 716 + i * 56), start=15, end=165, fill=FUR_D, width=int(s(9)))
    for x0 in (310, 392):  # paws
        d.ellipse(box(x0, 862, x0 + 88, 922), fill=(255, 226, 196))
        for dx in (28, 52):
            d.line(pts([(x0 + dx, 884), (x0 + dx, 910)]), fill=(196, 140, 100), width=int(s(4)))
    # side feet peeking out
    for x0 in (196, 486):
        d.ellipse(box(x0, 852, x0 + 104, 918), fill=FUR)
        for dx in (34, 58):
            d.line(pts([(x0 + dx, 878), (x0 + dx, 904)]), fill=FUR_DD, width=int(s(4)))

    # ears (up, alert, definitely not guilty)
    for (bx, tip, ix) in [((238, 330), (222, 138), 262), ((530, 330), (552, 138), 506)]:
        d.polygon(pts([bx, tip, (bx[0] + (140 if bx[0] < 384 else -140), 300)]), fill=FUR)
        d.polygon(pts([(bx[0] + (26 if bx[0] < 384 else -26), 316),
                       (tip[0] + (14 if bx[0] < 384 else -14), 188),
                       (ix + (46 if bx[0] < 384 else -46), 292)]), fill=(250, 178, 168))
        for _ in range(8):  # soft inner-ear fur
            x = bx[0] + rng.uniform(18, 52) * (1 if bx[0] < 384 else -1)
            y = rng.uniform(250, 316)
            d.line(pts([(x, y), (x + rng.uniform(-5, 5), y - rng.uniform(10, 22))]),
                   fill=(255, 226, 196, 90), width=int(s(3)))

    # head
    d.ellipse(box(196, 238, 572, 588), fill=FUR)
    d.ellipse(box(226, 268, 542, 540), fill=(246, 170, 92))
    # cheek fluff
    for side in (-1, 1):
        for i in range(5):
            x = 384 + side * 168
            y = 430 + i * 26
            d.polygon(pts([(x, y), (x + side * 44, y + 16), (x, y + 34)]), fill=FUR)
    # forehead tabby M stripes
    for dx, ln in [(-84, 62), (-42, 84), (0, 92), (42, 84), (84, 62)]:
        d.line(pts([(384 + dx, 262), (384 + dx * 0.82, 262 + ln)]), fill=FUR_D, width=int(s(15)))
    for side in (-1, 1):  # cheek stripes
        for i in range(3):
            y = 446 + i * 34
            d.line(pts([(384 + side * 176, y), (384 + side * 116, y + 12)]), fill=FUR_D, width=int(s(11)))

    # cream muzzle
    d.ellipse(box(292, 452, 476, 578), fill=CREAM)
    d.ellipse(box(316, 430, 452, 540), fill=(255, 246, 228))

    # ---- THE FACE: huge innocent eyes, looking pointedly AWAY (left)
    for cx in (300, 468):
        d.ellipse(box(cx - 62, 338, cx + 62, 470), fill=(255, 252, 244))          # sclera
        d.ellipse(box(cx - 50, 350, cx + 50, 458), fill=(96, 176, 96))            # iris
        d.ellipse(box(cx - 50, 350, cx + 50, 458), outline=(52, 116, 62), width=int(s(6)))
        for a in range(0, 360, 15):  # iris rays
            r0, r1 = 20, 47
            d.line(pts([(cx - 16 + r0 * math.cos(math.radians(a)), 404 + r0 * math.sin(math.radians(a))),
                        (cx - 16 + r1 * math.cos(math.radians(a)), 404 + r1 * math.sin(math.radians(a)))]),
                   fill=(140, 214, 130, 170), width=int(s(3)))
        d.ellipse(box(cx - 16 - 21, 404 - 34, cx - 16 + 21, 404 + 34), fill=(24, 22, 26))  # pupil, glancing left
        d.ellipse(box(cx - 38, 362, cx - 12, 392), fill=(255, 255, 255))          # big highlight
        d.ellipse(box(cx + 6, 424, cx + 24, 442), fill=(255, 255, 255, 220))      # small highlight
        d.arc(box(cx - 64, 330, cx + 64, 474), start=180, end=360, fill=FUR_DD, width=int(s(9)))  # upper lid
        d.arc(box(cx - 58, 352, cx + 58, 472), start=25, end=155, fill=(214, 140, 84), width=int(s(5)))
    # raised innocent brows
    for cx in (300, 468):
        d.arc(box(cx - 58, 288, cx + 58, 356), start=195, end=345, fill=FUR_DD, width=int(s(10)))

    # nose + tiny flat "who, me?" mouth
    d.polygon(pts([(362, 482), (406, 482), (384, 508)]), fill=(240, 128, 138))
    d.line(pts([(384, 508), (384, 522)]), fill=(170, 96, 88), width=int(s(5)))
    d.arc(box(348, 506, 384, 540), start=20, end=150, fill=(170, 96, 88), width=int(s(6)))
    d.arc(box(384, 506, 420, 540), start=30, end=160, fill=(170, 96, 88), width=int(s(6)))
    # freckle dots + whiskers
    for side in (-1, 1):
        for i in range(6):
            x = 384 + side * rng.uniform(34, 74)
            y = rng.uniform(486, 516)
            d.ellipse(box(x, y, x + 5, y + 5), fill=(206, 150, 110))
        for i, dy in enumerate((-16, 2, 20)):
            x0 = 384 + side * 62
            d.line(pts([(x0, 500 + dy), (x0 + side * 168, 486 + dy * 2.1)]),
                   fill=(255, 250, 240, 225), width=int(s(4)))
    # blush of innocence
    soft_ellipse(img, (222, 452, 316, 520), (250, 160, 140), blur=16, alpha=80)
    soft_ellipse(img, (452, 452, 546, 520), (250, 160, 140), blur=16, alpha=80)

    # fur texture over body + head (masked so the kitchen stays clean)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(168, 612, 588, 924), fill=255)
    md.ellipse(box(196, 238, 572, 588), fill=255)
    md.polygon(pts([(238, 900), (262, 520), (330, 452), (452, 452), (512, 530), (530, 900)]), fill=255)
    # keep the face clear
    md.ellipse(box(232, 330, 536, 580), fill=0)
    fur_strokes(img, mask, 5200)
    # rim light from the window, left side
    soft_ellipse(img, (150, 240, 330, 760), (255, 232, 170), blur=42, alpha=64)


# ------------------------------------------------------------------- mug
def mug_and_spill(img):
    soft_ellipse(img, (596, 724, 958, 860), (70, 38, 20), blur=22, alpha=140)
    d = ImageDraw.Draw(img, "RGBA")

    # glossy coffee puddle spreading toward the viewer
    blob(d, 796, 842, 208, 78, 0.16, 0.7, (92, 52, 30))
    blob(d, 780, 834, 188, 66, 0.16, 0.7, (116, 66, 36))
    blob(d, 742, 820, 130, 44, 0.18, 2.1, (140, 84, 46))
    blob(d, 652, 876, 92, 34, 0.2, 4.0, (108, 62, 34))
    blob(d, 918, 792, 64, 30, 0.2, 1.2, (108, 62, 34))
    for x, y, rx, ry in [(700, 812, 66, 13), (828, 856, 84, 15), (640, 866, 40, 9), (900, 780, 34, 8)]:
        d.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=(226, 178, 128, 150))  # window reflections
    for _ in range(160):  # crema speckle
        x, y = rng.gauss(790, 120), rng.gauss(840, 42)
        if 580 < x < 1000 and 760 < y < 926:
            d.ellipse(box(x, y, x + rng.uniform(3, 8), y + 3), fill=(196, 140, 92, rng.randint(70, 170)))
    # stray droplets
    for x, y, r in [(576, 812, 13), (606, 858, 9), (560, 884, 7), (966, 852, 10), (700, 756, 8), (640, 782, 6)]:
        d.ellipse(box(x - r, y - r * 0.55, x + r, y + r * 0.55), fill=(104, 60, 34))
        d.ellipse(box(x - r * 0.4, y - r * 0.3, x + r * 0.1, y), fill=(226, 178, 128, 180))
    # drip over the table edge
    d.polygon(pts([(748, 918), (796, 918), (788, 986), (772, 1006), (756, 986)]), fill=(96, 56, 32))
    d.ellipse(box(758, 982, 788, 1016), fill=(96, 56, 32))
    d.line(pts([(764, 928), (764, 984)]), fill=(226, 178, 128, 170), width=int(s(5)))

    # one small incriminating paw print in the spill
    px, py = 618, 824
    d.ellipse(box(px - 17, py - 6, px + 17, py + 20), fill=(64, 36, 20, 235))
    for dx, dy in [(-24, -14), (-8, -22), (9, -22), (24, -13)]:
        d.ellipse(box(px + dx - 8, py + dy - 10, px + dx + 8, py + dy + 8), fill=(64, 36, 20, 235))

    # tipped mug lying on its side, mouth toward lower-right
    # handle loop (upper side)
    d.arc(box(648, 566, 776, 690), start=180, end=360, fill=(196, 64, 60), width=int(s(26)))
    d.arc(box(648, 566, 776, 690), start=180, end=360, fill=(226, 96, 88), width=int(s(12)))
    # body: horizontal cylinder with banded shading
    body = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle(box(628, 612, 872, 782), radius=s(38), fill=(214, 74, 68))
    for i in range(34):
        t = i / 33
        y = 612 + t * 170
        col = lerp((246, 130, 116), (158, 44, 44), abs(t - 0.32) * 1.5)
        bd.rectangle(box(628, y, 872, y + 6), fill=col + (120,))
    # white polka dots + stripe (now sideways, as evidence tends to be)
    for row, y in enumerate((648, 700, 752)):
        for x in range(664 + (row % 2) * 34, 850, 68):
            bd.ellipse(box(x - 15, y - 15, x + 15, y + 15), fill=(255, 240, 222, 235))
    bd.rectangle(box(812, 612, 838, 782), fill=(255, 240, 222, 220))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(628, 612, 872, 782), radius=s(38), fill=255)
    body.putalpha(Image.composite(body.getchannel("A"), Image.new("L", img.size, 0), mask))
    img.alpha_composite(body)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(628, 612, 872, 782), radius=s(38), outline=(140, 40, 40), width=int(s(5)))
    # base of the mug (left end)
    d.ellipse(box(600, 618, 672, 776), fill=(186, 58, 54), outline=(140, 40, 40), width=int(s(5)))
    d.ellipse(box(618, 642, 656, 752), fill=(226, 120, 108))
    # open mouth (right end) with coffee still inside
    d.ellipse(box(824, 604, 922, 790), fill=(255, 244, 228), outline=(140, 40, 40), width=int(s(6)))
    d.ellipse(box(842, 624, 906, 770), fill=(74, 42, 24))
    d.ellipse(box(852, 640, 898, 716), fill=(104, 62, 34))
    d.ellipse(box(858, 646, 884, 678), fill=(226, 178, 128, 190))
    # last trickle from lip to puddle
    d.polygon(pts([(884, 758), (904, 752), (892, 840), (868, 840)]), fill=(96, 56, 32, 240))
    d.ellipse(box(848, 828, 912, 852), fill=(96, 56, 32, 240))
    d.line(pts([(891, 766), (884, 828)]), fill=(226, 178, 128, 150), width=int(s(4)))
    # ceramic gloss
    soft_ellipse(img, (648, 618, 860, 676), (255, 255, 255), blur=14, alpha=90)

    # steam wisps rising off the fresh spill
    steam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam)
    for cx, ph, hgt in [(736, 0.0, 190), (816, 2.2, 230), (884, 4.1, 160)]:
        seq = [(cx + 26 * math.sin(ph + t * 4.4), 806 - hgt * t) for t in [i / 40 for i in range(41)]]
        sd.line(pts(seq), fill=(255, 252, 246, 135), width=int(s(12)))
    img.alpha_composite(steam.filter(ImageFilter.GaussianBlur(s(11))))


def finish(img):
    # warm vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -300, 1284, 1180), fill=(0, 0, 0, 0))
    inv = Image.new("RGBA", img.size, (58, 30, 16, 120))
    inv.putalpha(Image.composite(Image.new("L", img.size, 0),
                                 Image.new("L", img.size, 120),
                                 vig.getchannel("A").point(lambda a: 255 - a) if False else _vig_mask()))
    img.alpha_composite(inv.filter(ImageFilter.GaussianBlur(s(90))))
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    # fine deterministic grain: real rendered detail, not flat vector
    px = out.load()
    grng = random.Random(777)
    for y in range(1024):
        for x in range(1024):
            n = grng.randint(-6, 6)
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    # Adaptive 256-colour palette: keeps the grainy, hand-rendered finish
    # while landing comfortably inside the 1 MiB gate.
    return out.quantize(colors=256, method=Image.MEDIANCUT)


def _vig_mask():
    m = Image.new("L", (W, W), 0)
    ImageDraw.Draw(m).ellipse(box(-240, -280, 1264, 1160), fill=255)
    return m.filter(ImageFilter.GaussianBlur(s(70)))


def main():
    img = Image.new("RGBA", (W, W), (250, 226, 190, 255))
    kitchen(img)
    table(img)
    mug_and_spill(img)   # spill under the cat's shadow line, mug beside it
    cat(img)
    # redraw the paw print + nearest droplets over any overlap
    d = ImageDraw.Draw(img, "RGBA")
    px, py = 618, 824
    d.ellipse(box(px - 17, py - 6, px + 17, py + 20), fill=(64, 36, 20, 235))
    for dx, dy in [(-24, -14), (-8, -22), (9, -22), (24, -13)]:
        d.ellipse(box(px + dx - 8, py + dy - 10, px + dx + 8, py + dy + 8), fill=(64, 36, 20, 235))
    out = finish(img)
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dest_dir, exist_ok=True)
    out.save(os.path.join(dest_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
