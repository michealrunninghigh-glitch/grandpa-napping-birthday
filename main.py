#!/usr/bin/env python3
"""Grandpa Napping Through His Own Birthday Surprise.

Pure-standard-library raster illustration, 1024x1024, deterministic.
Writes /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
FB = bytearray(W * H * 3)

# ---------------------------------------------------------------- colours
INK        = (74, 44, 38)      # warm dark-brown outline
WALL       = (250, 226, 188)
WALL_DARK  = (242, 210, 166)
FLOOR      = (166, 104, 62)
FLOOR_DARK = (132, 78, 45)
RUG        = (178, 74, 74)
RUG_EDGE   = (226, 176, 110)
RED        = (222, 62, 66)
GOLD       = (246, 184, 64)
TEAL       = (38, 166, 160)
PINK       = (244, 132, 166)
PURPLE     = (128, 92, 178)
BLUE       = (72, 122, 196)
GREEN      = (96, 178, 96)
WHITE      = (255, 252, 244)
CREAM      = (255, 240, 210)
SKIN       = (250, 199, 160)
SKIN_DARK  = (232, 168, 124)
SKIN_DEEP  = (196, 128, 88)
HAIR_WHITE = (246, 246, 240)
HAIR_BROWN = (96, 58, 36)
HAIR_BLACK = (52, 40, 38)
CHAIR      = (156, 52, 58)
CHAIR_DARK = (116, 36, 44)
CHAIR_LITE = (186, 78, 80)
SWEATER    = (44, 128, 132)
SWEATER_D  = (32, 100, 106)
SHADOW     = (214, 178, 140)
SHADOW_F   = (140, 86, 52)
CAKE_PINK  = (248, 156, 182)
CAKE_CREAM = (255, 238, 204)
CHOC       = (112, 62, 44)
CHERRY     = (204, 34, 52)
CAT        = (244, 152, 72)
CAT_DARK   = (206, 108, 44)
FLAME      = (255, 176, 48)
FLAME_CORE = (255, 232, 150)


# ---------------------------------------------------------------- raster core
def span(y, x0, x1, colour):
    """Fill one horizontal run with a bytearray slice (fast path)."""
    if y < 0 or y >= H:
        return
    if x0 > x1:
        x0, x1 = x1, x0
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x0 > x1:
        return
    start = (y * W + x0) * 3
    FB[start:start + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)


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


def polygon(points, colour):
    """Scanline polygon fill."""
    pts = [(float(x), float(y)) for x, y in points]
    ys = [p[1] for p in pts]
    y_lo, y_hi = int(math.floor(min(ys))), int(math.ceil(max(ys)))
    n = len(pts)
    for y in range(y_lo, y_hi + 1):
        nodes = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(math.ceil(nodes[i])), int(math.floor(nodes[i + 1])), colour)


def polygon_out(points, fill, outline=INK, width=5):
    polygon(points, fill)
    pts = list(points) + [points[0]]
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, outline)


def triangle(p0, p1, p2, colour):
    polygon([p0, p1, p2], colour)


def thick_line(x0, y0, x1, y1, width, colour):
    """Line drawn by stamping filled circles along its length."""
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / max(1.0, width * 0.35)))
    r = max(1, int(width) // 2)
    for i in range(steps + 1):
        t = i / float(steps)
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, colour)


def polyline(points, width, colour):
    for i in range(len(points) - 1):
        thick_line(points[i][0], points[i][1],
                   points[i + 1][0], points[i + 1][1], width, colour)


def arc(cx, cy, r, a0, a1, width, colour):
    """Arc from angle a0 to a1 (radians, screen coords, y down)."""
    steps = max(4, int(abs(a1 - a0) * r / 3))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / float(steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev is not None:
            thick_line(prev[0], prev[1], p[0], p[1], width, colour)
        prev = p


def ring(cx, cy, r, width, colour):
    arc(cx, cy, r, 0.0, math.tau, width, colour)


def curve(p0, p1, p2, width, colour, steps=40):
    """Quadratic Bezier stroke."""
    prev = None
    for i in range(steps + 1):
        t = i / float(steps)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        if prev is not None:
            thick_line(prev[0], prev[1], x, y, width, colour)
        prev = (x, y)


def rounded_rect(x0, y0, x1, y1, rad, colour):
    rect(x0 + rad, y0, x1 - rad, y1, colour)
    rect(x0, y0 + rad, x1, y1 - rad, colour)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        circle(cx, cy, rad, colour)


def rounded_rect_out(x0, y0, x1, y1, rad, fill, outline=INK, width=5):
    rounded_rect(x0, y0, x1, y1, rad, outline)
    rounded_rect(x0 + width, y0 + width, x1 - width, y1 - width,
                 max(2, rad - width), fill)


# ---------------------------------------------------------------- PNG output
def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def save_png(path):
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)                       # filter type 0
        raw += FB[y * row:(y + 1) * row]
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------- background
def balloon(cx, cy, rx, ry, colour, string_to):
    # wavy string first so the balloon body covers its top
    pts = []
    for i in range(13):
        t = i / 12.0
        pts.append((cx + (string_to[0] - cx) * t + 16 * math.sin(t * 9.0),
                    cy + ry + (string_to[1] - cy - ry) * t))
    polyline(pts, 3, INK)
    triangle((cx - 11, cy + ry - 2), (cx + 11, cy + ry - 2),
             (cx, cy + ry + 20), colour)
    ellipse_out(cx, cy, rx, ry, colour, INK, 5)
    # glossy highlight, upper-left
    ellipse(cx - rx * 0.36, cy - ry * 0.38, rx * 0.20, ry * 0.30, WHITE)
    ellipse(cx - rx * 0.36, cy - ry * 0.38, rx * 0.11, ry * 0.18,
            (255, 255, 255))
    circle(cx + rx * 0.30, cy + ry * 0.42, 7, WHITE)


def bunting(y_edge, sag, colours, phase=0):
    """One sagging string of triangular flags across the wall."""
    def pt(t):
        return (-20 + 1064 * t, y_edge + sag * 4 * t * (1 - t))
    pts = [pt(i / 48.0) for i in range(49)]
    polyline(pts, 4, INK)
    flags = 11
    for i in range(flags):
        t0 = 0.035 + 0.93 * i / flags
        t1 = 0.035 + 0.93 * (i + 0.82) / flags
        x0, yy0 = pt(t0)
        x1, yy1 = pt(t1)
        tip = ((x0 + x1) / 2, max(yy0, yy1) + 62)
        polygon_out([(x0, yy0), (x1, yy1), tip],
                    colours[(i + phase) % len(colours)], INK, 4)


def confetti(count, seed, y_lo, y_hi, size=7):
    cols = [RED, GOLD, TEAL, PINK, PURPLE, BLUE, GREEN]
    state = seed
    for _ in range(count):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        x = 24 + state % 976
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        y = y_lo + state % max(1, y_hi - y_lo)
        c = cols[state % len(cols)]
        if state % 3 == 0:
            circle(x, y, size - 2, c)
        else:
            polygon([(x - size, y), (x + size, y - size // 2),
                     (x + size // 2, y + size), (x - size // 2, y + size // 2)], c)


def background():
    # warm wall with gentle horizontal banding
    for band in range(16):
        t = band / 15.0
        c = tuple(int(WALL[i] + (WALL_DARK[i] - WALL[i]) * t) for i in range(3))
        rect(0, band * 48, W - 1, band * 48 + 47, c)
    rect(0, 744, W - 1, 768, (236, 196, 150))          # skirting board
    thick_line(0, 744, W - 1, 744, 4, INK)
    # wooden floor, lower quarter
    rect(0, 769, W - 1, H - 1, FLOOR)
    for i, y in enumerate(range(800, 1024, 44)):
        thick_line(0, y, W - 1, y, 4, FLOOR_DARK)
        for x in range((i * 173) % 340, 1024, 340):
            thick_line(x, y - 42, x, y, 4, FLOOR_DARK)
    # rug under chair and table
    ellipse_out(512, 912, 448, 104, RUG, INK, 5)
    ellipse(512, 912, 408, 84, RUG_EDGE)
    ellipse(512, 912, 372, 68, RUG)
    # two strings of bunting
    bunting(26, 74, [RED, GOLD, TEAL, PINK, PURPLE], phase=0)
    bunting(108, 58, [TEAL, PINK, GOLD, BLUE, RED], phase=2)
    # balloon bunches, both sides
    balloon(108, 238, 72, 88, RED, (196, 560))
    balloon(196, 176, 60, 74, GOLD, (210, 560))
    balloon(66, 386, 56, 68, TEAL, (190, 570))
    balloon(916, 238, 72, 88, TEAL, (828, 560))
    balloon(828, 176, 60, 74, RED, (814, 560))
    balloon(958, 386, 56, 68, GOLD, (834, 570))
    confetti(46, 1234567, 150, 700, 7)
    # soft ground shadows (drawn before furniture and people)
    ellipse(512, 856, 300, 42, SHADOW_F)
    ellipse(212, 880, 118, 26, SHADOW_F)
    ellipse(812, 880, 118, 26, SHADOW_F)


# ---------------------------------------------------------------- grandpa
def draw_z(cx, cy, size):
    """Bold Z: dark outline pass, then pale fill pass."""
    x0, x1 = cx - size * 0.42, cx + size * 0.42
    y0, y1 = cy - size * 0.5, cy + size * 0.5
    for width, colour in ((max(10, size // 4), (38, 64, 128)),
                          (max(6, size // 6), (214, 236, 255))):
        thick_line(x0, y0, x1, y0, width, colour)
        thick_line(x1, y0, x0, y1, width, colour)
        thick_line(x0, y1, x1, y1, width, colour)


def grandpa():
    # ---- big armchair
    ellipse_out(512, 524, 228, 288, CHAIR, INK, 6)          # tall back
    ellipse(512, 524, 192, 250, CHAIR_LITE)
    ellipse(512, 540, 158, 214, CHAIR)
    for x in (408, 512, 616):                               # button tufts
        for y in (392, 512, 632):
            circle(x, y, 9, CHAIR_DARK)
    rounded_rect_out(330, 742, 694, 842, 34, CHAIR_DARK, INK, 6)   # base
    ellipse_out(512, 756, 214, 58, CHAIR_LITE, INK, 5)      # seat cushion
    rect(368, 838, 404, 884, HAIR_BROWN)                    # feet
    rect(620, 838, 656, 884, HAIR_BROWN)

    # ---- legs and slippers, peeking either side of the table
    polygon_out([(404, 716), (486, 716), (478, 838), (396, 838)],
                (92, 96, 128), INK, 5)
    polygon_out([(538, 716), (620, 716), (628, 838), (546, 838)],
                (92, 96, 128), INK, 5)
    ellipse_out(428, 852, 58, 24, (150, 84, 52), INK, 5)    # slippers
    ellipse_out(596, 852, 58, 24, (150, 84, 52), INK, 5)
    ellipse(428, 842, 40, 14, (196, 124, 78))
    ellipse(596, 842, 40, 14, (196, 124, 78))

    # ---- round belly in a teal cardigan
    ellipse_out(512, 636, 158, 142, SWEATER, INK, 6)
    polygon([(512, 522), (452, 640), (512, 762), (572, 640)], CREAM)  # shirt
    thick_line(452, 640, 512, 762, 6, SWEATER_D)
    thick_line(572, 640, 512, 762, 6, SWEATER_D)
    for y in (584, 640, 696):                               # cardigan buttons
        circle_out(474, y, 9, GOLD, INK, 3)
        circle_out(550, y, 9, GOLD, INK, 3)
    arc(512, 636, 118, math.radians(24), math.radians(156), 7, SWEATER_D)

    # ---- arms: left arm resting toward the armrest, right arm dangling
    curve((392, 576), (382, 640), (404, 684), 58, SWEATER)  # left sleeve
    curve((632, 576), (694, 628), (700, 706), 58, SWEATER)  # right sleeve

    # ---- armrests in front of the sleeves
    ellipse_out(322, 676, 82, 58, CHAIR, INK, 6)
    ellipse(322, 664, 62, 38, CHAIR_LITE)
    ellipse_out(702, 676, 82, 58, CHAIR, INK, 6)
    ellipse(702, 664, 62, 38, CHAIR_LITE)
    # left hand resting on the armrest beside his belly, clear of the candles
    circle_out(400, 694, 28, SKIN, INK, 5)
    for dx in (-15, 0, 15):
        thick_line(400 + dx, 680, 400 + dx, 704, 5, SKIN_DARK)
    # dangling right hand over the armrest, fingers limp
    circle_out(706, 716, 29, SKIN, INK, 5)
    for dx, ln in ((-20, 44), (-7, 56), (7, 52), (20, 40)):
        thick_line(706 + dx, 736, 706 + dx, 736 + ln, 13, SKIN)
        circle(706 + dx, 738 + ln, 7, SKIN)

    # ---- head, tilted to his right (viewer's left)
    circle_out(376, 428, 26, SKIN, INK, 5)                  # ears
    circle_out(566, 408, 26, SKIN, INK, 5)
    circle_out(470, 404, 98, SKIN, INK, 6)                  # face
    ellipse(470, 470, 92, 66, SKIN)                         # jaw into beard
    # white side hair tufts
    for cx, cy, r in ((392, 344, 34), (420, 320, 30), (548, 330, 32),
                      (566, 362, 28), (386, 382, 26)):
        circle(cx, cy, r, HAIR_WHITE)
    arc(470, 404, 98, math.radians(196), math.radians(344), 6, INK)
    # big white beard
    ellipse_out(468, 506, 90, 84, HAIR_WHITE, INK, 5)
    for cx, cy in ((404, 548), (452, 578), (512, 566), (540, 522)):
        circle(cx, cy, 26, HAIR_WHITE)
    ellipse(468, 470, 74, 40, HAIR_WHITE)                   # moustache shelf
    # nose, cheeks
    ellipse_out(468, 448, 24, 30, SKIN_DARK, INK, 4)
    circle(408, 448, 20, (248, 168, 152))
    circle(534, 436, 20, (248, 168, 152))
    # open sleeping mouth inside the beard
    ellipse_out(452, 522, 19, 26, (122, 52, 52), INK, 4)
    ellipse(452, 538, 13, 10, PINK)                         # tongue
    thick_line(424, 492, 452, 502, 10, HAIR_WHITE)          # moustache wings
    thick_line(512, 486, 478, 500, 10, HAIR_WHITE)
    # bushy white eyebrows and peacefully closed eyes
    thick_line(396, 382, 448, 372, 15, HAIR_WHITE)
    thick_line(492, 366, 546, 374, 15, HAIR_WHITE)
    arc(422, 398, 24, math.radians(18), math.radians(162), 7, INK)
    arc(520, 392, 24, math.radians(18), math.radians(162), 7, INK)
    # glasses slipped right down to the tip of his nose: small lenses with a
    # pale skin-tinted fill (not white) so cheeks and blush still show through
    circle_out(424, 464, 29, (252, 216, 182), INK, 6)
    circle_out(518, 458, 29, (252, 216, 182), INK, 6)
    circle(408, 478, 11, (248, 168, 152))                   # blush through lens
    circle(534, 472, 11, (248, 168, 152))
    thick_line(453, 462, 489, 460, 7, INK)                  # bridge
    thick_line(395, 460, 372, 434, 6, INK)                  # temples to ears
    thick_line(547, 454, 568, 418, 6, INK)

    # ---- party hat, worn at a drunken tilt
    polygon_out([(402, 338), (540, 306), (408, 196)], PURPLE, INK, 5)
    thick_line(430, 300, 512, 282, 16, GOLD)                # stripes
    thick_line(424, 262, 478, 248, 15, TEAL)
    thick_line(420, 228, 450, 218, 13, PINK)
    for cx, cy in ((462, 322), (496, 306), (448, 282), (438, 244)):
        circle(cx, cy, 8, WHITE)                            # polka dots
    thick_line(402, 338, 540, 306, 14, GOLD)                # hat band
    circle_out(406, 192, 24, PINK, INK, 5)                  # pom-pom
    circle(398, 184, 8, WHITE)

    # ---- three growing Z's drifting up from his head
    draw_z(622, 344, 42)
    draw_z(684, 272, 60)
    draw_z(762, 182, 84)


# ---------------------------------------------------------------- family
def wide_eye(cx, cy, look_dx):
    ellipse_out(cx, cy, 15, 18, WHITE, INK, 4)
    circle(cx + look_dx, cy - 2, 7, INK)
    circle(cx + look_dx + 3, cy - 5, 2, WHITE)


def shhh_finger(x, y_top, y_hand, skin):
    """Vertical finger pressed to the lips, with a dark outline pass."""
    thick_line(x, y_top, x, y_hand, 19, INK)
    thick_line(x, y_top, x, y_hand, 12, skin)
    circle_out(x, y_hand + 8, 21, skin, INK, 4)


def woman():
    # legs and shoes
    polygon_out([(176, 776), (212, 776), (210, 858), (178, 858)], SKIN, INK, 4)
    polygon_out([(232, 776), (268, 776), (272, 858), (238, 858)], SKIN, INK, 4)
    ellipse_out(188, 868, 34, 15, RED, INK, 4)
    ellipse_out(258, 868, 34, 15, RED, INK, 4)
    # leaning dress (shoulders tipped toward grandpa)
    polygon_out([(178, 512), (282, 498), (306, 800), (128, 800)],
                (206, 84, 132), INK, 5)
    polygon([(178, 512), (282, 498), (292, 640), (150, 640)], (224, 108, 152))
    for cx, cy in ((196, 690), (252, 724), (176, 756), (272, 664)):
        circle(cx, cy, 10, (248, 196, 214))                 # dress polka dots
    thick_line(158, 648, 294, 640, 14, GOLD)                # belt
    polygon([(206, 506), (256, 502), (232, 548)], CREAM)   # collar
    # raised arm holding an un-pulled party popper
    curve((186, 540), (128, 512), (108, 452), 34, (206, 84, 132))
    circle_out(106, 446, 20, SKIN, INK, 4)
    polygon_out([(88, 452), (126, 438), (104, 372)], GOLD, INK, 4)
    thick_line(96, 420, 116, 414, 10, RED)
    thick_line(100, 396, 112, 392, 9, TEAL)
    for dx, dy, c in ((-34, -52, RED), (0, -66, TEAL), (36, -50, PURPLE),
                      (-52, -22, GOLD), (54, -18, PINK)):
        thick_line(104, 372, 104 + dx, 372 + dy, 6, c)      # confetti burst
        circle(104 + dx, 372 + dy, 8, c)
    # arm coming up to her mouth
    curve((272, 536), (292, 560), (262, 540), 34, (206, 84, 132))
    # head
    circle_out(228, 366, 27, HAIR_BLACK, INK, 4)            # bun
    circle_out(224, 436, 62, SKIN, INK, 5)
    arc(224, 436, 62, math.radians(180), math.radians(356), 30, HAIR_BLACK)
    ellipse(224, 392, 58, 30, HAIR_BLACK)                   # hair cap
    circle(168, 452, 15, HAIR_BLACK)                        # side locks
    circle(282, 446, 15, HAIR_BLACK)
    circle(186, 472, 14, (248, 168, 152))                   # cheeks
    circle(268, 466, 14, (248, 168, 152))
    arc(202, 414, 17, math.radians(196), math.radians(330), 6, INK)  # brows up
    arc(250, 410, 17, math.radians(210), math.radians(344), 6, INK)
    wide_eye(204, 440, 6)                                   # glancing at grandpa
    wide_eye(252, 436, 6)
    ellipse_out(232, 464, 8, 11, SKIN_DARK, INK, 3)         # nose
    ellipse_out(244, 488, 11, 14, (150, 64, 72), INK, 3)    # stifled giggle
    shhh_finger(262, 462, 512, SKIN)


def man():
    # legs and shoes
    polygon_out([(776, 700), (824, 700), (822, 856), (778, 856)],
                (70, 76, 104), INK, 5)
    polygon_out([(836, 700), (884, 700), (890, 856), (844, 856)],
                (70, 76, 104), INK, 5)
    ellipse_out(792, 868, 38, 16, HAIR_BROWN, INK, 4)
    ellipse_out(872, 868, 38, 16, HAIR_BROWN, INK, 4)
    # torso leaning in toward grandpa
    polygon_out([(752, 512), (872, 528), (892, 716), (764, 716)], BLUE, INK, 5)
    polygon([(752, 512), (872, 528), (880, 620), (758, 612)], (96, 146, 214))
    thick_line(812, 524, 820, 712, 6, (52, 92, 152))        # shirt placket
    for y in (566, 612, 658):
        circle(815 + (y - 566) // 22, y, 6, WHITE)
    polygon([(782, 516), (812, 546), (842, 522), (812, 506)], CREAM)  # collar
    # raised arm holding up a small gift box
    curve((862, 556), (918, 530), (930, 462), 36, BLUE)
    rounded_rect_out(898, 392, 966, 448, 8, TEAL, INK, 5)   # gift box
    rect(924, 392, 940, 448, GOLD)                          # ribbon cross
    rect(898, 414, 966, 426, GOLD)
    arc(920, 388, 15, math.radians(180), math.radians(360), 7, RED)   # bow
    arc(944, 388, 15, math.radians(180), math.radians(360), 7, RED)
    circle_out(932, 454, 21, SKIN_DEEP, INK, 4)             # hand under the box
    # arm coming up to his mouth
    curve((760, 552), (734, 578), (762, 540), 36, BLUE)
    # head
    circle_out(806, 432, 64, (226, 168, 120), INK, 5)
    ellipse(806, 486, 52, 34, HAIR_BROWN)                   # short beard
    ellipse(806, 470, 44, 26, (226, 168, 120))
    arc(806, 432, 64, math.radians(186), math.radians(354), 34, HAIR_BROWN)
    ellipse(806, 386, 60, 30, HAIR_BROWN)                   # hair cap
    circle(742, 440, 16, (226, 168, 120))                   # ears
    circle(870, 440, 16, (226, 168, 120))
    circle(764, 466, 14, (240, 156, 132))
    circle(850, 466, 14, (240, 156, 132))
    arc(778, 408, 18, math.radians(196), math.radians(330), 7, INK)
    arc(830, 408, 18, math.radians(210), math.radians(344), 7, INK)
    wide_eye(780, 434, -6)                                  # glancing at grandpa
    wide_eye(832, 434, -6)
    ellipse_out(804, 460, 9, 12, SKIN_DEEP, INK, 3)
    ellipse_out(788, 486, 12, 15, (150, 64, 72), INK, 3)    # held-back laugh
    shhh_finger(772, 458, 510, (226, 168, 120))


# ---------------------------------------------------------------- cake & cat
def candle(x, colour):
    rounded_rect_out(x - 9, 678, x + 9, 740, 6, colour, INK, 3)
    thick_line(x - 8, 700, x + 8, 688, 6, WHITE)            # candy stripes
    thick_line(x - 8, 724, x + 8, 712, 6, WHITE)
    thick_line(x, 678, x, 664, 4, INK)                      # wick
    ellipse_out(x, 644, 13, 22, FLAME, INK, 3)              # flame
    ellipse(x, 650, 6, 12, FLAME_CORE)


def cake():
    # table with a cloth front
    polygon_out([(286, 902), (768, 902), (736, 992), (318, 992)], CREAM, INK, 5)
    for x in range(340, 740, 56):                           # cloth scallops
        arc(x, 946, 26, math.radians(0), math.radians(180), 5, PINK)
    ellipse_out(528, 900, 316, 44, (196, 128, 80), INK, 5)  # tabletop
    ellipse(528, 894, 292, 36, (220, 156, 104))
    # plate
    ellipse_out(512, 908, 198, 30, (210, 226, 238), INK, 5)
    ellipse(512, 902, 168, 22, WHITE)
    # bottom layer
    rounded_rect_out(366, 812, 658, 904, 18, CAKE_PINK, INK, 6)
    ellipse(512, 816, 146, 24, CAKE_CREAM)                   # icing top
    for x, ln in ((392, 34), (446, 48), (512, 38), (578, 50), (632, 32)):
        ellipse(x, 816 + ln // 2, 17, ln // 2 + 8, CAKE_CREAM)   # icing drips
    # top layer
    rounded_rect_out(404, 734, 620, 822, 16, (255, 206, 128), INK, 6)
    ellipse(512, 738, 108, 20, CHOC)                         # chocolate top
    for x, ln in ((432, 30), (486, 44), (546, 34), (596, 42)):
        ellipse(x, 738 + ln // 2, 15, ln // 2 + 8, CHOC)
    # sprinkles on both layers
    cols = [RED, TEAL, PURPLE, BLUE, GREEN, GOLD]
    state = 987654
    for i in range(42):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        if i < 22:
            x, y = 392 + state % 240, 844 + (state >> 8) % 44
        else:
            x, y = 428 + state % 168, 766 + (state >> 8) % 40
        thick_line(x, y, x + 12, y - 5, 5, cols[i % len(cols)])
    # cherries around the top rim
    for x in (424, 468, 556, 600):
        circle_out(x, 730, 15, CHERRY, INK, 4)
        circle(x - 5, 724, 4, WHITE)
        curve((x, 716), (x + 8, 704), (x + 16, 702), 4, GREEN)
    # five lit candles
    for x, c in zip((440, 476, 512, 548, 584),
                    (TEAL, PINK, GOLD, PURPLE, RED)):
        candle(x, c)


def cat():
    """Second-look gag: the cat is already helping itself to the cake."""
    # tail curling around the table edge
    curve((788, 884), (848, 884), (846, 820), 24, CAT)
    thick_line(838, 848, 852, 842, 10, CAT_DARK)
    thick_line(832, 876, 848, 874, 10, CAT_DARK)
    # body sitting on the table, right of the cake
    ellipse_out(744, 858, 64, 54, CAT, INK, 5)
    ellipse(736, 872, 40, 34, (252, 206, 160))               # belly patch
    for x in (706, 736, 766):                               # back stripes
        thick_line(x, 814, x - 6, 838, 8, CAT_DARK)
    ellipse_out(706, 904, 30, 14, CAT, INK, 4)               # hind paws
    ellipse_out(782, 904, 30, 14, CAT, INK, 4)
    # reaching paw, pressed well into the bottom layer's right edge
    curve((700, 842), (662, 840), (634, 854), 26, CAT)
    circle_out(628, 858, 19, CAT, INK, 4)
    circle(612, 850, 6, WHITE)                              # dab of cream on paw tip
    circle(620, 842, 5, WHITE)
    circle(614, 866, 4, WHITE)
    # head, turned toward the cake
    triangle((692, 756), (706, 706), (728, 748), CAT)       # ears
    triangle((752, 744), (782, 708), (786, 760), CAT)
    polygon_out([(692, 756), (706, 706), (728, 748)], CAT, INK, 4)
    polygon_out([(752, 744), (782, 708), (786, 760)], CAT, INK, 4)
    triangle((700, 744), (707, 722), (718, 742), PINK)      # inner ears
    triangle((762, 738), (778, 722), (780, 748), PINK)
    circle_out(738, 786, 50, CAT, INK, 5)
    for dx in (-22, 0, 22):                                 # forehead stripes
        thick_line(738 + dx, 742, 738 + dx, 760, 7, CAT_DARK)
    ellipse(714, 812, 26, 18, (252, 206, 160))               # muzzle
    wide_eye(716, 784, -5)                                  # eyes on the cake
    wide_eye(756, 784, -5)
    triangle((700, 800), (716, 800), (708, 812), PINK)      # nose
    ellipse_out(688, 822, 14, 8, PINK, INK, 3)               # tongue licking out
    for dy in (-8, 2, 12):                                  # whiskers
        thick_line(694, 806 + dy, 648, 800 + dy * 2, 3, INK)
        thick_line(772, 806 + dy, 812, 798 + dy * 2, 3, INK)
    # tiny party hat
    polygon_out([(726, 748), (772, 740), (758, 688)], TEAL, INK, 4)
    thick_line(736, 724, 766, 718, 9, GOLD)
    circle_out(759, 684, 13, GOLD, INK, 4)


def gifts():
    # wrapped present on the floor, lower left
    rounded_rect_out(84, 916, 196, 992, 8, TEAL, INK, 5)
    rect(130, 916, 150, 992, GOLD)
    rect(84, 946, 196, 962, GOLD)
    arc(124, 912, 20, math.radians(180), math.radians(360), 8, RED)
    arc(158, 912, 20, math.radians(180), math.radians(360), 8, RED)
    # small present lower right
    rounded_rect_out(856, 930, 946, 992, 8, PURPLE, INK, 5)
    rect(892, 930, 910, 992, PINK)
    arc(900, 926, 16, math.radians(180), math.radians(360), 7, GOLD)


# ---------------------------------------------------------------- main
def main():
    background()
    grandpa()
    woman()
    man()
    cake()
    cat()
    gifts()
    save_png("/output/entry.png")


if __name__ == "__main__":
    main()
