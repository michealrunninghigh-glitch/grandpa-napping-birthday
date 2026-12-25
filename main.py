#!/usr/bin/env python3
"""Grandpa Napping Through His Own Birthday Surprise (improved).

Pure-standard-library raster illustration, 1024x1024, deterministic.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Composition: grandpa huge and calm in the centre of his armchair, snoring
(Zzz rising, party hat slipping, breath bending the candle flames), while
four family members freeze mid-surprise around him -- hands over mouths,
a shushing finger, a party blower stopped at the lips. Second-glance
detail: the cat in a party hat licking the cake frosting.
"""
import math
import os
import struct
import zlib

W = H = 1024
FB = bytearray(W * H * 3)

INK = (74, 44, 38)
WALL = (252, 230, 196)
WALL_D = (247, 221, 182)
FLOOR = (172, 110, 66)
FLOOR_D = (140, 84, 48)
RUG = (186, 70, 72)
RUG_E = (232, 182, 112)
RED = (224, 62, 66)
GOLD = (248, 186, 62)
TEAL = (36, 168, 162)
PINK = (246, 134, 168)
PURPLE = (132, 94, 184)
BLUE = (70, 124, 200)
GREEN = (94, 182, 96)
WHITE = (255, 252, 244)
CREAM = (255, 242, 212)
SKIN = (251, 201, 162)
SKIN_D = (234, 170, 126)
SKIN_DEEP = (198, 130, 90)
HAIR_W = (248, 248, 242)
HAIR_BR = (98, 60, 38)
HAIR_BK = (54, 42, 40)
HAIR_GR = (206, 206, 200)
CHAIR = (164, 54, 60)
CHAIR_D = (120, 38, 46)
CHAIR_L = (194, 84, 84)
SWEATER = (42, 132, 136)
CAKE_P = (250, 158, 184)
CHOC = (114, 64, 46)
CHERRY = (206, 36, 54)
CAT = (246, 154, 74)
CAT_D = (208, 110, 46)
FLAME = (255, 178, 50)
FLAME_C = (255, 234, 154)
ZB = (86, 140, 220)


# ---------------------------------------------------------------- raster core
def span(y, x0, x1, colour):
    if y < 0 or y >= H:
        return
    if x0 > x1:
        x0, x1 = x1, x0
    x0, x1 = max(0, x0), min(W - 1, x1)
    if x0 > x1:
        return
    s = (y * W + x0) * 3
    FB[s:s + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, colour):
    for y in range(int(y0), int(y1) + 1):
        span(y, int(x0), int(x1), colour)


def ellipse(cx, cy, rx, ry, colour):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    if rx <= 0 or ry <= 0:
        return
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        span(cy + dy, cx - dx, cx + dx, colour)


def circle(cx, cy, r, colour):
    ellipse(cx, cy, r, r, colour)


def ellipse_out(cx, cy, rx, ry, fill, outline=INK, width=5):
    ellipse(cx, cy, rx, ry, outline)
    ellipse(cx, cy, rx - width, ry - width, fill)


def circle_out(cx, cy, r, fill, outline=INK, width=5):
    ellipse_out(cx, cy, r, r, fill, outline, width)


def ring(cx, cy, rx, ry, colour, width=5):
    ellipse(cx, cy, rx, ry, colour)
    ellipse(cx, cy, rx - width, ry - width, SKIN)


def polygon(points, colour):
    pts = [(float(x), float(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1):
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if y0 == y1:
                continue
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(math.ceil(nodes[i])), int(math.floor(nodes[i + 1])), colour)


def thick_line(x0, y0, x1, y1, width, colour):
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * width / 2.0, dx / length * width / 2.0
    polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
             (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], colour)
    circle(x0, y0, width / 2.0, colour)
    circle(x1, y1, width / 2.0, colour)


def polygon_out(points, fill, outline=INK, width=5):
    polygon(points, fill)
    pts = list(points) + [points[0]]
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, outline)


def arc(cx, cy, r, a0, a1, width, colour):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2.0, colour)


def rounded_rect(x0, y0, x1, y1, r, colour):
    for y in range(int(y0), int(y1) + 1):
        inset = 0
        if y < y0 + r:
            d = (y0 + r) - y
            inset = r - int(math.sqrt(max(0, r * r - d * d)))
        elif y > y1 - r:
            d = y - (y1 - r)
            inset = r - int(math.sqrt(max(0, r * r - d * d)))
        span(y, int(x0 + inset), int(x1 - inset), colour)


def rounded_rect_out(x0, y0, x1, y1, r, fill, outline=INK, width=5):
    rounded_rect(x0, y0, x1, y1, r, outline)
    rounded_rect(x0 + width, y0 + width, x1 - width, y1 - width,
                 max(2, r - width), fill)


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += FB[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------- scene parts
def background():
    rect(0, 0, W - 1, 758, WALL)
    for x in range(0, W, 128):                      # faint wallpaper stripes
        rect(x, 0, x + 56, 758, WALL_D)
    rect(0, 742, W - 1, 758, FLOOR_D)               # skirting
    rect(0, 759, W - 1, H - 1, FLOOR)
    for y in (812, 872, 938):                       # floorboards
        rect(0, y, W - 1, y + 4, FLOOR_D)
    for x in range(60, W, 190):
        rect(x, 759, x + 4, 812, FLOOR_D)
        rect(x + 90, 873, x + 94, 938, FLOOR_D)
    ellipse(512, 922, 448, 96, RUG_E)
    ellipse(512, 922, 424, 86, RUG)
    ellipse(512, 922, 330, 60, RUG_E)
    ellipse(512, 922, 306, 52, RUG)
    # one swag of bunting, high and clear of the faces
    cols = [RED, GOLD, TEAL, PINK, PURPLE, BLUE, GREEN]
    prev = None
    for i in range(15):
        t = i / 14.0
        x = -10 + t * 1044
        y = 26 + 86 * math.sin(math.pi * t)
        if prev:
            thick_line(prev[0], prev[1], x, y, 4, INK)
        prev = (x, y)
        if i < 14:
            t2 = (i + 1) / 14.0
            x2 = -10 + t2 * 1044
            y2 = 26 + 86 * math.sin(math.pi * t2)
            polygon_out([(x, y), (x2, y2), ((x + x2) / 2, max(y, y2) + 62)],
                        cols[i % len(cols)], INK, 4)


def balloon(cx, cy, rx, ry, colour, string_to):
    thick_line(cx, cy + ry, string_to[0], string_to[1], 3, INK)
    ellipse_out(cx, cy, rx, ry, colour, INK, 5)
    ellipse(cx - rx * 0.36, cy - ry * 0.34, rx * 0.2, ry * 0.3, WHITE)
    polygon([(cx - 9, cy + ry - 2), (cx + 9, cy + ry - 2), (cx, cy + ry + 14)], colour)


def balloons():
    balloon(84, 252, 62, 76, RED, (84, 398))
    balloon(176, 196, 54, 66, GOLD, (96, 398))
    balloon(940, 252, 62, 76, TEAL, (962, 400))
    balloon(848, 196, 54, 66, PINK, (950, 400))


def confetti():
    seed = 1234567
    cols = [RED, GOLD, TEAL, PINK, PURPLE, BLUE, GREEN]
    for i in range(64):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = 30 + seed % 964
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = 120 + seed % 560
        if 330 < x < 700 and 180 < y < 700:         # keep the sleeper clear
            continue
        a = (i % 8) * math.pi / 8
        dx, dy = 11 * math.cos(a), 11 * math.sin(a)
        thick_line(x - dx, y - dy, x + dx, y + dy, 6, cols[i % len(cols)])


def party_hat(cx, cy, w, h, colour, tilt=0.0, stripe=GOLD):
    tip = (cx + tilt, cy - h)
    polygon_out([(cx - w, cy), (cx + w, cy), tip], colour, INK, 5)
    for f in (0.34, 0.62):
        y = cy - h * f
        half = w * (1 - f)
        thick_line(cx - half + tilt * f, y, cx + half + tilt * f, y, 9, stripe)
    thick_line(cx - w, cy, cx + w, cy, 10, stripe)
    circle_out(tip[0], tip[1] - 6, 15, GOLD, INK, 4)


def wide_eyes(cx, cy, gap, r, look):
    for s in (-1, 1):
        circle_out(cx + s * gap, cy, r, WHITE, INK, 4)
        circle(cx + s * gap + look, cy + 2, r * 0.42, INK)
        circle(cx + s * gap + look + 3, cy - 3, r * 0.16, WHITE)


def cheeks(cx, cy, gap):
    ellipse(cx - gap, cy, 17, 11, PINK)
    ellipse(cx + gap, cy, 17, 11, PINK)


def shush_hand(cx, cy):
    thick_line(cx, cy + 16, cx, cy - 24, 21, INK)   # outlined finger: shhh
    thick_line(cx, cy + 14, cx, cy - 22, 13, SKIN)
    circle_out(cx, cy + 28, 21, SKIN, INK, 4)       # fist at the lips
    arc(cx, cy + 28, 13, math.radians(200), math.radians(340), 4, SKIN_D)


def grandma():
    # left: grey bun, glasses, both hands flying to her mouth
    polygon_out([(104, 790), (128, 452), (216, 452), (240, 790)], PURPLE, INK, 5)
    polygon([(146, 452), (198, 452), (172, 512)], CREAM)
    for yy in (560, 640, 716):
        circle(172, yy, 9, GOLD)
    ellipse(140, 812, 32, 14, INK)
    ellipse(206, 812, 32, 14, INK)
    thick_line(128, 486, 84, 404, 34, PURPLE)       # arm up to balloon strings
    circle_out(82, 398, 19, SKIN, INK, 4)
    thick_line(218, 486, 196, 420, 34, PURPLE)      # arm to mouth
    circle_out(172, 372, 64, SKIN, INK, 5)
    arc(172, 366, 62, math.radians(180), math.radians(360), 34, HAIR_GR)
    circle_out(172, 296, 27, HAIR_GR, INK, 4)       # bun
    party_hat(226, 344, 34, 78, TEAL, tilt=18)
    ring(145, 378, 24, 24, INK, 4)
    ring(199, 378, 24, 24, INK, 4)
    wide_eyes(172, 378, 27, 13, look=6)
    cheeks(172, 410, 42)
    circle_out(172, 424, 13, (146, 52, 52), INK, 4)  # little o of surprise
    circle_out(194, 428, 20, SKIN, INK, 4)          # hand over mouth


def dad():
    # right: tall, party popper raised, finger to lips
    rect(812, 716, 852, 872, (62, 76, 120))
    rect(874, 716, 914, 872, (62, 76, 120))
    ellipse(828, 884, 36, 15, INK)
    ellipse(900, 884, 36, 15, INK)
    polygon_out([(788, 724), (800, 442), (928, 442), (940, 724)], BLUE, INK, 5)
    for yy in (510, 580, 650):
        circle(864, yy, 8, WHITE)
    thick_line(918, 478, 968, 392, 36, BLUE)        # popper arm up
    circle_out(972, 384, 20, SKIN, INK, 4)
    polygon_out([(946, 380), (994, 364), (976, 306)], GOLD, INK, 4)
    thick_line(954, 356, 988, 344, 8, RED)
    for ang, col in ((-64, RED), (-36, TEAL), (-8, PINK), (18, PURPLE)):
        a = math.radians(ang)
        thick_line(976, 306, 976 + 46 * math.sin(a), 306 - 46 * math.cos(a), 7, col)
        circle(976 + 54 * math.sin(a), 306 - 54 * math.cos(a), 7, col)
    thick_line(806, 478, 832, 420, 36, BLUE)        # shush arm
    circle_out(864, 364, 66, SKIN, INK, 5)
    arc(864, 358, 64, math.radians(185), math.radians(355), 40, HAIR_BR)
    arc(864, 392, 52, math.radians(25), math.radians(155), 30, HAIR_BR)  # beard
    party_hat(820, 312, 36, 84, GOLD, tilt=-14, stripe=RED)
    wide_eyes(864, 366, 28, 16, look=-6)
    cheeks(864, 400, 44)
    shush_hand(840, 414)


def kid():
    # front-left small boy on tiptoe, blower frozen at his lips
    thick_line(238, 800, 228, 884, 24, (70, 90, 150))
    thick_line(272, 800, 288, 884, 24, (70, 90, 150))
    ellipse(222, 896, 28, 12, RED)
    ellipse(296, 896, 28, 12, RED)
    polygon_out([(206, 812), (214, 676), (298, 676), (306, 812)], GOLD, INK, 5)
    rect(210, 736, 302, 752, RED)
    circle(256, 780, 13, TEAL)
    thick_line(292, 700, 330, 646, 28, GOLD)        # arm holding blower
    circle_out(334, 642, 17, SKIN, INK, 4)
    circle_out(256, 614, 52, SKIN, INK, 5)
    arc(256, 608, 50, math.radians(190), math.radians(350), 30, HAIR_BK)
    party_hat(222, 572, 30, 70, RED, tilt=-12, stripe=WHITE)
    wide_eyes(256, 618, 22, 13, look=6)
    cheeks(256, 644, 34)
    ellipse_out(282, 652, 12, 10, (146, 52, 52), INK, 4)
    thick_line(292, 650, 344, 642, 12, TEAL)        # blower tube
    polygon_out([(344, 630), (386, 618), (386, 656), (344, 654)], PINK, INK, 4)
    thick_line(362, 626, 362, 652, 6, WHITE)


def girl():
    # front-right girl with pigtails, shushing, gift behind her back
    thick_line(752, 812, 742, 890, 22, SKIN)
    thick_line(786, 812, 798, 890, 22, SKIN)
    ellipse(736, 902, 27, 12, PURPLE)
    ellipse(804, 902, 27, 12, PURPLE)
    polygon_out([(712, 824), (736, 684), (804, 684), (828, 824)], PINK, INK, 5)
    for xx, yy in ((752, 744), (788, 772), (758, 798)):
        circle(xx, yy, 8, WHITE)
    thick_line(806, 706, 842, 748, 26, PINK)        # arm thrown wide in surprise
    circle_out(848, 752, 17, SKIN, INK, 4)
    thick_line(734, 706, 748, 652, 26, PINK)        # shush arm
    circle_out(770, 622, 52, SKIN, INK, 5)
    circle_out(714, 600, 24, HAIR_BR, INK, 4)       # pigtails
    circle_out(826, 600, 24, HAIR_BR, INK, 4)
    arc(770, 616, 50, math.radians(195), math.radians(345), 28, HAIR_BR)
    party_hat(770, 572, 30, 72, PURPLE, tilt=8, stripe=PINK)
    wide_eyes(770, 626, 22, 13, look=-6)
    cheeks(770, 652, 34)
    shush_hand(748, 656)


def chair_and_grandpa():
    cx = 512
    # armchair
    rounded_rect_out(cx - 214, 244, cx + 214, 772, 96, CHAIR, CHAIR_D, 6)
    rounded_rect(cx - 176, 282, cx + 176, 736, 78, CHAIR_L)
    # body: teal sweater, round belly
    polygon_out([(cx - 138, 796), (cx - 122, 548), (cx + 122, 548),
                 (cx + 138, 796)], SWEATER, INK, 5)
    ellipse(cx, 690, 118, 104, SWEATER)
    polygon([(cx - 46, 548), (cx + 46, 548), (cx, 648)], CREAM)
    for yy in (668, 716, 760):
        circle(cx, yy, 9, GOLD)
    # arms resting on the armrests, hands limp
    thick_line(cx - 118, 586, cx - 196, 668, 52, SWEATER)
    thick_line(cx + 118, 586, cx + 196, 668, 52, SWEATER)
    ellipse_out(cx - 196, 664, 96, 66, CHAIR, CHAIR_D, 6)
    ellipse_out(cx + 196, 664, 96, 66, CHAIR, CHAIR_D, 6)
    circle_out(cx - 206, 646, 30, SKIN, INK, 4)
    circle_out(cx + 206, 646, 30, SKIN, INK, 4)
    for s in (-1, 1):
        for f in (-14, 0, 14):
            thick_line(cx + s * 206 + f, 660, cx + s * 206 + f, 682, 5, SKIN_D)
    # head
    circle_out(cx - 118, 392, 26, SKIN, INK, 4)     # ears
    circle_out(cx + 118, 392, 26, SKIN, INK, 4)
    ellipse_out(cx, 384, 120, 114, SKIN, INK, 5)
    for s in (-1, 1):                               # white side hair puffs
        for dx, dy, r in ((104, -58, 34), (118, -14, 36), (112, 34, 32)):
            circle(cx + s * dx, 384 + dy, r, HAIR_W)
            arc(cx + s * dx, 384 + dy, r, math.radians(120 if s < 0 else -60),
                math.radians(240 if s < 0 else 60), 5, INK)
    arc(cx, 300, 74, math.radians(215), math.radians(300), 7, WHITE)  # bald shine
    party_hat(cx - 58, 288, 52, 138, PURPLE, tilt=-34, stripe=TEAL)    # slipping hat
    # bushy brows + closed crescent eyes: unmistakably asleep
    thick_line(cx - 84, 358, cx - 26, 348, 19, INK)
    thick_line(cx + 26, 348, cx + 84, 358, 19, INK)
    thick_line(cx - 84, 356, cx - 26, 346, 13, HAIR_W)
    thick_line(cx + 26, 346, cx + 84, 356, 13, HAIR_W)
    cheeks(cx, 438, 82)
    # glasses slipped down the nose (drawn before the closed eyes)
    ring(cx - 54, 424, 44, 42, INK, 6)
    ring(cx + 54, 424, 44, 42, INK, 6)
    thick_line(cx - 12, 414, cx + 12, 414, 6, INK)
    thick_line(cx - 96, 412, cx - 122, 398, 5, INK)
    thick_line(cx + 96, 412, cx + 122, 398, 5, INK)
    # closed crescent eyes inside the slipped glasses: unmistakably asleep
    arc(cx - 54, 392, 28, math.radians(25), math.radians(155), 9, INK)
    arc(cx + 54, 392, 28, math.radians(25), math.radians(155), 9, INK)
    # great white beard with snoring mouth inside
    ellipse(cx, 524, 108, 80, HAIR_W)
    for dx in (-78, -40, 0, 40, 78):
        circle(cx + dx, 578 - abs(dx) // 4, 30, HAIR_W)
    ellipse(cx - 34, 500, 40, 18, HAIR_W)           # moustache
    ellipse(cx + 34, 500, 40, 18, HAIR_W)
    ellipse_out(cx, 446, 26, 32, SKIN_D, INK, 4)    # nose over the beard
    circle(cx - 10, 464, 5, SKIN_DEEP)
    circle(cx + 10, 464, 5, SKIN_DEEP)
    ellipse_out(cx, 532, 30, 38, (128, 44, 48), INK, 4)
    ellipse(cx, 554, 20, 15, PINK)                  # tongue
    # (the bent candle flames and rising Zzz carry the snore)


def zzz():
    for x, y, s, wdt in ((638, 318, 38, 11), (688, 238, 52, 14), (742, 148, 68, 17)):
        thick_line(x, y, x + s, y, wdt, ZB)
        thick_line(x + s, y, x, y + s, wdt, ZB)
        thick_line(x, y + s, x + s, y + s, wdt, ZB)


def cake_and_cat():
    # table
    rect(492, 884, 532, 968, FLOOR_D)
    ellipse_out(512, 882, 224, 44, (196, 132, 84), INK, 5)
    ellipse(512, 874, 224, 40, (214, 152, 100))
    # bottom tier with dripping frosting
    rounded_rect_out(386, 786, 638, 876, 16, CAKE_P, INK, 5)
    rect(392, 786, 632, 812, WHITE)
    for x in range(408, 632, 36):
        circle(x, 812, 15, WHITE)
    # top tier, chocolate drip
    rounded_rect_out(428, 706, 596, 792, 14, CREAM, INK, 5)
    rect(434, 706, 590, 732, CHOC)
    for x in range(452, 596, 34):
        circle(x, 732, 14, CHOC)
    cols = [RED, TEAL, GOLD, PURPLE, BLUE]
    for i, x in enumerate(range(452, 600, 30)):     # sprinkles
        thick_line(x, 756 + (i % 3) * 10, x + 14, 750 + (i % 3) * 10, 5, cols[i % 5])
        thick_line(x, 836 + (i % 2) * 14, x + 14, 830 + (i % 2) * 14, 5, cols[(i + 2) % 5])
    # five candles, flames bent sideways by the snore
    for i, x in enumerate((462, 488, 512, 536, 562)):
        rect(x - 7, 652, x + 7, 708, cols[i % 5])
        thick_line(x - 7, 664, x + 7, 676, 5, WHITE)
        thick_line(x - 7, 686, x + 7, 698, 5, WHITE)
        polygon_out([(x - 10, 652), (x + 26, 618), (x + 12, 652)], FLAME, INK, 3)
        polygon([(x - 2, 650), (x + 16, 630), (x + 8, 650)], FLAME_C)
        circle_out(x - 18, 712, 11, CHERRY, INK, 3)
    # cat on the table edge, paw in the frosting, tongue out
    ellipse_out(682, 836, 58, 48, CAT, INK, 5)      # body
    thick_line(728, 862, 768, 800, 20, CAT)         # tail up
    circle(768, 796, 13, CAT_D)
    thick_line(640, 820, 606, 800, 22, CAT)         # paw reaching to cake
    circle_out(604, 798, 15, CAT, INK, 4)
    circle_out(668, 766, 44, CAT, INK, 5)           # head
    polygon_out([(634, 740), (640, 700), (664, 730)], CAT, INK, 4)
    polygon_out([(678, 728), (704, 700), (706, 742)], CAT, INK, 4)
    polygon([(642, 732), (645, 714), (656, 730)], PINK)
    polygon([(688, 726), (700, 712), (700, 732)], PINK)
    party_hat(690, 724, 24, 56, TEAL, tilt=14, stripe=GOLD)
    wide_eyes(668, 762, 19, 12, look=-5)
    polygon([(662, 782), (674, 782), (668, 792)], PINK)
    ellipse_out(646, 796, 13, 8, PINK, INK, 3)      # tongue licking frosting
    for dy in (-6, 4):
        thick_line(632, 786 + dy, 596, 780 + dy * 2, 3, INK)
        thick_line(704, 786 + dy, 738, 780 + dy * 2, 3, INK)
    ellipse_out(650, 884, 26, 12, CAT, INK, 4)
    ellipse_out(706, 884, 26, 12, CAT, INK, 4)
    # grandpa's slipper toes peeking out under the table
    ellipse_out(426, 932, 52, 24, RED, INK, 5)
    ellipse_out(598, 932, 52, 24, RED, INK, 5)
    circle_out(426, 916, 14, WHITE, INK, 3)
    circle_out(598, 916, 14, WHITE, INK, 3)


def gifts():
    rounded_rect_out(66, 922, 168, 996, 8, TEAL, INK, 5)
    rect(108, 922, 126, 996, GOLD)
    rect(66, 952, 168, 966, GOLD)
    arc(102, 918, 17, math.radians(180), math.radians(360), 7, RED)
    arc(132, 918, 17, math.radians(180), math.radians(360), 7, RED)


def main():
    background()
    balloons()
    confetti()
    grandma()
    dad()
    chair_and_grandpa()
    kid()
    girl()
    zzz()
    cake_and_cat()
    gifts()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
