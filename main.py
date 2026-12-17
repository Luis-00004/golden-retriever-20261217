#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Editorial-cartoon entry rendered with a small fresh stdlib rasterizer.
Scene: a golden retriever sits far too politely on an exploded sofa
cushion while forensic evidence markers accuse the cushion, the paw
prints, and a suspicious clump of golden fur.  The dog wears an
"EXHIBIT A" placard and denies everything with a sideways glance.

No arguments: writes /output/entry.png (1024x1024), creating the parent
directory.  An optional argv path is accepted for local testing.
Deterministic: fixed geometry, no randomness, no network, stdlib only.
"""

import math
import os
import struct
import sys
import zlib

S = 2                 # supersample factor (render 2048, box-downscale)
OUT = 1024
W = OUT * S
H = OUT * S
BUF = bytearray(W * H * 3)

# ---------------------------------------------------------------- palette
INK = (59, 35, 24)          # warm dark-brown cartoon outline
WALL = (43, 105, 110)       # teal
WALL_LT = (58, 128, 131)
WALL_DK = (34, 84, 89)
CREAM = (246, 234, 205)
FLOOR = (176, 122, 74)
FLOOR_DK = (150, 100, 58)
RUG = (224, 196, 152)
RUG_RING = (178, 84, 52)
SOFA = (196, 80, 47)        # rust
SOFA_LT = (214, 102, 62)
SOFA_DK = (158, 60, 35)
SOFA_INK = (110, 44, 26)
GOLD = (223, 163, 60)
GOLD_LT = (240, 190, 96)
GOLD_DK = (193, 129, 42)
FUR_CREAM = (252, 240, 214)
FLUFF = (253, 252, 248)
FLUFF_SH = (203, 211, 216)
MARKER = (255, 210, 63)
MARKER_DK = (232, 172, 32)
TEAL_ACC = (31, 122, 128)


# ---------------------------------------------------------------- raster
def _span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(round(x0)))
    x1 = min(W - 1, int(round(x1)))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    BUF[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _span(y, x0 * S, x1 * S, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if -1.0 <= t <= 1.0:
            dx = rx * math.sqrt(1.0 - t * t)
            _span(y, cx - dx, cx + dx, color)


def ellipse_o(cx, cy, rx, ry, color, w=6, ink=INK):
    ellipse(cx, cy, rx, ry, ink)
    ellipse(cx, cy, rx - w, ry - w, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def poly(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, xs[i], xs[i + 1], color)


def rrect(x0, y0, x1, y1, r, color):
    for yy in range(int(y0 * S), int(y1 * S) + 1):
        y = yy / S
        inset = 0.0
        if y < y0 + r:
            d = (y0 + r) - y
            inset = r - math.sqrt(max(0.0, r * r - d * d))
        elif y > y1 - r:
            d = y - (y1 - r)
            inset = r - math.sqrt(max(0.0, r * r - d * d))
        _span(yy, (x0 + inset) * S, (x1 - inset) * S, color)


def rrect_o(x0, y0, x1, y1, r, color, w=6, ink=INK):
    rrect(x0 - w, y0 - w, x1 + w, y1 + w, r + w, ink)
    rrect(x0, y0, x1, y1, r, color)


def line(p1, p2, w, color):
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * w / 2.0, dx / length * w / 2.0
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    circle(x1, y1, w / 2.0, color)
    circle(x2, y2, w / 2.0, color)


def polyline(points, w, color):
    for i in range(len(points) - 1):
        line(points[i], points[i + 1], w, color)


def arc(cx, cy, rx, ry, a0, a1, w, color, n=24):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
            cy + ry * math.sin(a0 + (a1 - a0) * i / n))
           for i in range(n + 1)]
    polyline(pts, w, color)


def bez(p0, p1, p2, p3, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0]
                    + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1]
                    + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


# ---------------------------------------------------------------- details
def fluff(cx, cy, r):
    """One puff of white stuffing with a soft shadow rim."""
    for ox, oy, rr in ((-0.55, 0.18, 0.62), (0.0, -0.28, 0.78),
                       (0.58, 0.15, 0.6), (0.05, 0.32, 0.66)):
        circle(cx + ox * r, cy + oy * r + r * 0.10, rr * r, FLUFF_SH)
    for ox, oy, rr in ((-0.55, 0.18, 0.62), (0.0, -0.28, 0.78),
                       (0.58, 0.15, 0.6), (0.05, 0.32, 0.66)):
        circle(cx + ox * r, cy + oy * r, rr * r, FLUFF)


def paw_print(cx, cy, s, color):
    ellipse(cx, cy + 10 * s, 17 * s, 13 * s, color)
    for ox, oy in ((-24, -8), (-9, -17), (8, -17), (23, -8)):
        ellipse(cx + ox * s, cy + oy * s, 7.5 * s, 10 * s, color)


DIGITS = {
    1: [[(0.30, 0.22), (0.55, 0.02), (0.55, 0.98)],
        [(0.28, 0.98), (0.82, 0.98)]],
    2: [[(0.18, 0.24), (0.34, 0.05), (0.62, 0.04), (0.80, 0.22),
         (0.72, 0.44), (0.20, 0.96), (0.84, 0.96)]],
    3: [[(0.20, 0.10), (0.58, 0.02), (0.78, 0.20), (0.62, 0.44),
         (0.40, 0.48)],
        [(0.62, 0.44), (0.80, 0.62), (0.72, 0.88), (0.42, 0.99),
         (0.16, 0.90)]],
}

LETTERS = {
    "E": [[(0.95, 0), (0, 0), (0, 1), (0.95, 1)], [(0, 0.5), (0.8, 0.5)]],
    "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "I": [[(0.5, 0), (0.5, 1)], [(0.28, 0), (0.72, 0)],
          [(0.28, 1), (0.72, 1)]],
    "B": [[(0, 0), (0, 1)],
          [(0, 0), (0.62, 0), (0.85, 0.22), (0.62, 0.47), (0, 0.47)],
          [(0, 0.47), (0.68, 0.47), (0.92, 0.72), (0.68, 1), (0, 1)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "A": [[(0, 1), (0.5, 0), (1, 1)], [(0.24, 0.62), (0.76, 0.62)]],
}


def glyph(strokes, x, y, w, h, lw, color):
    for stroke in strokes:
        polyline([(x + px * w, y + py * h) for px, py in stroke], lw, color)


def marker(cx, cy, num, s=1.0):
    """Yellow forensic evidence tent with a big number."""
    # side face
    poly([(cx + 30 * s, cy - 40 * s), (cx + 58 * s, cy - 26 * s),
          (cx + 58 * s, cy + 36 * s), (cx + 46 * s, cy + 36 * s)],
         MARKER_DK)
    # front face
    face = [(cx - 46 * s, cy + 36 * s), (cx + 46 * s, cy + 36 * s),
            (cx + 30 * s, cy - 40 * s), (cx - 30 * s, cy - 40 * s)]
    poly(face, MARKER)
    for i in range(4):
        line(face[i], face[(i + 1) % 4], 7 * s, INK)
    line((cx + 30 * s, cy - 40 * s), (cx + 58 * s, cy - 26 * s), 7 * s, INK)
    line((cx + 58 * s, cy - 26 * s), (cx + 58 * s, cy + 36 * s), 7 * s, INK)
    glyph(DIGITS[num], cx - 22 * s, cy - 32 * s, 44 * s, 64 * s,
          13 * s, INK)


# ---------------------------------------------------------------- scene
def draw():
    # wall + floor
    rect(0, 0, 1024, 760, WALL)
    rect(0, 0, 1024, 120, WALL_LT)
    rect(0, 700, 1024, 762, CREAM)                    # baseboard
    rect(0, 762, 1024, 1024, FLOOR)
    for i, y in enumerate(range(812, 1024, 52)):
        rect(0, y, 1024, y + 5, FLOOR_DK)
    # crooked picture frames (the room has seen things)
    for cx, cy, tilt in ((150, 150, -0.10), (878, 138, 0.13)):
        ca, sa = math.cos(tilt), math.sin(tilt)
        def rot(px, py):
            return (cx + px * ca - py * sa, cy + px * sa + py * ca)
        poly([rot(-72, -56), rot(72, -56), rot(72, 56), rot(-72, 56)],
             (94, 58, 32))
        poly([rot(-58, -42), rot(58, -42), rot(58, 42), rot(-58, 42)],
             (214, 226, 205))
        ellipse(cx - 18, cy + 14, 30, 17, (120, 168, 120))
        ellipse(cx + 26, cy + 20, 26, 14, (94, 148, 104))
        circle(cx + 34, cy - 22, 12, (246, 200, 90))
    # rug
    ellipse(512, 918, 430, 96, RUG_RING)
    ellipse(512, 918, 398, 82, RUG)
    ellipse(512, 918, 300, 56, (233, 211, 170))

    # ---------------------------------------------------------- sofa
    ellipse(512, 852, 452, 42, (120, 78, 44))         # floor shadow
    rrect_o(104, 316, 920, 668, 76, SOFA, 7, SOFA_INK)          # back
    rrect_o(132, 348, 428, 620, 52, SOFA_LT, 5, SOFA_DK)        # back pads
    rrect_o(596, 348, 892, 620, 52, SOFA_LT, 5, SOFA_DK)
    rrect_o(150, 626, 874, 838, 34, SOFA_DK, 7, SOFA_INK)       # base
    rrect_o(178, 600, 404, 716, 40, SOFA_LT, 5, SOFA_DK)        # seat L
    rrect_o(620, 600, 846, 716, 40, SOFA_LT, 5, SOFA_DK)        # seat R
    # exploded centre cushion: torn fabric flaps + burst seam
    poly([(330, 716), (352, 612), (402, 668), (448, 596), (512, 656),
          (576, 596), (622, 668), (672, 612), (694, 716)], SOFA)
    poly([(352, 612), (402, 668), (448, 596), (470, 680), (392, 700)],
         SOFA_LT)
    poly([(672, 612), (622, 668), (576, 596), (554, 680), (632, 700)],
         SOFA_LT)
    polyline([(356, 700), (430, 648), (512, 692), (594, 648), (668, 700)],
             7, SOFA_INK)
    # stuffing starburst erupting around where the dog will sit
    for dy, col in ((10, FLUFF_SH), (0, FLUFF)):
        burst = []
        for i in range(36):
            a = i / 36.0 * 2 * math.pi
            rr = 1.0 if i % 2 == 0 else 0.80
            burst.append((512 + 308 * rr * math.cos(a),
                          648 + dy + 216 * rr * math.sin(a)))
        poly(burst, col)
    # torn fabric flaps flung outward
    for flap in ([(338, 596), (232, 532), (282, 672)],
                 [(686, 596), (792, 532), (742, 672)]):
        poly(flap, SOFA_LT)
        for i in range(3):
            line(flap[i], flap[(i + 1) % 3], 5, SOFA_INK)
    fluff(312, 656, 72)
    fluff(712, 656, 72)
    fluff(392, 600, 48)
    fluff(632, 600, 48)
    fluff(512, 646, 60)

    # (tail drawn later, after the sofa arms: a plume lying sideways)
    # a sofa spring has escaped the cushion entirely
    spring = []
    for i in range(41):
        t = i / 40.0
        spring.append((336 - 84 * t + 20 * math.sin(t * math.pi * 6),
                       628 - 164 * t + 8 * math.cos(t * math.pi * 6)))
    polyline(spring, 10, INK)
    polyline(spring, 5, (176, 186, 194))

    # ---------------------------------------------------------- dog body
    ellipse_o(330, 762, 98, 72, GOLD, 7)              # hind legs
    ellipse_o(694, 762, 98, 72, GOLD, 7)
    ellipse_o(512, 616, 208, 238, GOLD, 8)            # torso
    ellipse(512, 652, 128, 182, FUR_CREAM)            # chest
    # front legs: unnaturally neat, parallel, paws together
    for lx in (466, 558):
        rrect_o(lx - 37, 640, lx + 37, 828, 34, GOLD, 7)
        ellipse_o(lx, 838, 46, 30, FUR_CREAM, 6)
        line((lx - 15, 824), (lx - 15, 848), 5, INK)
        line((lx + 15, 824), (lx + 15, 848), 5, INK)
    ellipse_o(300, 838, 58, 32, FUR_CREAM, 6)         # hind paws
    ellipse_o(724, 838, 58, 32, FUR_CREAM, 6)
    # (chest kept clean so the placard and front legs read at thumbnail)

    # ---------------------------------------------------------- head
    ellipse_o(356, 392, 64, 140, GOLD_DK, 7)          # ears
    ellipse_o(668, 392, 64, 140, GOLD_DK, 7)
    ellipse(356, 408, 34, 96, GOLD)
    ellipse(668, 408, 34, 96, GOLD)
    ellipse_o(512, 348, 170, 154, GOLD, 8)            # skull
    for cx, cy, r in ((462, 206, 30), (512, 194, 34), (562, 206, 30)):
        circle(cx, cy, r, GOLD)                       # forehead tuft
    ellipse(512, 416, 122, 92, FUR_CREAM)             # cheeks
    ellipse_o(512, 436, 84, 58, (255, 246, 226), 5)   # muzzle
    ellipse_o(512, 408, 36, 25, (43, 29, 22), 4)      # nose
    circle(500, 399, 8, (255, 255, 255))
    # smug little denial smirk, kicked up on one side
    polyline(bez((512, 432), (512, 452), (528, 462), (552, 456)), 7, INK)
    polyline(bez((552, 456), (568, 452), (576, 442), (574, 430)), 7, INK)
    polyline(bez((512, 452), (498, 462), (484, 462), (474, 454)), 6, INK)
    # eyes glancing sideways, brows raised in innocence
    for ex, brow_y in ((442, 288), (582, 296)):
        ellipse_o(ex, 344, 27, 31, (255, 255, 255), 5)
        circle(ex + 13, 348, 15, (43, 29, 22))        # pupil hard right
        circle(ex + 18, 342, 5, (255, 255, 255))
        ellipse(ex, 320, 29, 17, GOLD)                # half-lidded smugness
        arc(ex, 344, 27, 31, math.pi * 1.08, math.pi * 1.92, 6, INK)
        arc(ex, brow_y + 26, 34, 26, math.pi * 1.12, math.pi * 1.88,
            9, GOLD_DK)
    # freckle dots on the muzzle
    for fx, fy in ((462, 428), (478, 442), (556, 428), (542, 442)):
        circle(fx, fy, 3.5, GOLD_DK)

    # collar + EXHIBIT A placard (oversized: must read at thumbnail)
    arc(512, 486, 104, 52, math.pi * 0.08, math.pi * 0.92, 20, TEAL_ACC)
    line((442, 508), (428, 546), 7, INK)
    line((582, 508), (596, 546), 7, INK)
    rrect_o(352, 542, 672, 634, 16, (255, 252, 240), 8)
    text = "EXHIBIT A"
    tw, gap = 26, 6
    total = len(text) * tw + (len(text) - 1) * gap
    x = 512 - total / 2
    for ch in text:
        if ch != " ":
            glyph(LETTERS[ch], x, 561, tw, 54, 10, INK)
        x += tw + gap

    # ---------------------------------------------------------- sofa arms
    rrect_o(66, 486, 212, 806, 58, SOFA, 7, SOFA_INK)
    rrect_o(812, 486, 958, 806, 58, SOFA, 7, SOFA_INK)
    ellipse_o(139, 496, 74, 40, SOFA_LT, 6, SOFA_DK)
    ellipse_o(885, 496, 74, 40, SOFA_LT, 6, SOFA_DK)
    rect(120, 838, 168, 878, (94, 58, 32))            # feet
    rect(856, 838, 904, 878, (94, 58, 32))

    # ---------------------------------------------------------- tail
    # feathered plume lying sideways along the sofa front, tip curling
    tail_pts = bez((738, 788), (818, 854), (882, 854), (922, 800), 16)
    radii = [(24 + 20 * math.sin(math.pi * i / (len(tail_pts) - 1)))
             * (1.0 - 0.30 * i / (len(tail_pts) - 1))
             for i in range(len(tail_pts))]
    for (cx, cy), r in zip(tail_pts, radii):
        circle(cx, cy, r + 6, INK)
    for (cx, cy), r in zip(tail_pts, radii):
        circle(cx, cy, r, GOLD)
    # pale feather scallops along the underside
    for (cx, cy), r in list(zip(tail_pts, radii))[1:-1:2]:
        circle(cx + r * 0.15, cy + r * 0.42, r * 0.58, GOLD_LT)
    for (cx, cy), r in list(zip(tail_pts, radii))[-4:]:
        circle(cx, cy + r * 0.2, r * 0.6, FUR_CREAM)
    # long feather strands sweeping toward the tip
    for (cx, cy), r in list(zip(tail_pts, radii))[2:-2:3]:
        polyline(bez((cx - r * 0.6, cy - r * 0.2), (cx, cy + r * 0.25),
                     (cx + r * 0.7, cy + r * 0.35), (cx + r * 1.15, cy),
                     8), 5, GOLD_DK)

    # ---------------------------------------------------------- evidence
    # (2) big dark nest of golden fur abandoned on the right cushion:
    # spiky silhouette + thick contrasting strands, readable small
    fur_dk2 = (140, 86, 24)
    nest = [(668, 692), (676, 656), (694, 678), (706, 640), (724, 666),
            (740, 634), (754, 664), (772, 642), (782, 672), (796, 660),
            (792, 692), (762, 706), (730, 710), (698, 704)]
    poly([(x, y + 6) for x, y in nest], INK)
    poly(nest, fur_dk2)
    inner = [(684, 688), (692, 664), (706, 680), (718, 654), (732, 676),
             (746, 652), (758, 676), (772, 660), (778, 688), (750, 698),
             (720, 700), (696, 696)]
    poly(inner, GOLD_DK)
    for i in range(9):
        sx = 682 + (i * 29) % 84
        sy = 656 + (i * 17) % 26
        col = GOLD_LT if i % 2 else fur_dk2
        polyline(bez((sx, sy), (sx + 16, sy - 14), (sx + 34, sy + 8),
                     (sx + 52, sy - 6), 8), 7, col)
    for sx, sy in ((700, 652), (732, 644), (764, 652)):
        polyline(bez((sx, sy), (sx + 4, sy - 14), (sx + 14, sy - 18),
                     (sx + 24, sy - 10), 8), 7, GOLD_LT)
    # (1) paw-print trail escaping through the fluff on the floor
    fluff(196, 946, 58)
    fluff(716, 958, 54)
    fluff(856, 938, 46)
    paw_print(150, 928, 1.15, (110, 76, 48))
    paw_print(248, 962, 1.0, (110, 76, 48))
    paw_print(268, 646, 0.9, (110, 76, 48))           # print in the stuffing
    fluff(512, 902, 46)                               # spill over the front
    # a few large airborne puffs only (small ones just dirty the frame)
    for cx, cy, r in ((188, 428, 28), (836, 400, 28), (300, 392, 24)):
        fluff(cx, cy, r)
    # markers last, oversized so the numbers stay crisp at thumbnail
    marker(178, 868, 1, 1.55)                         # paw prints
    marker(858, 730, 2, 1.45)                         # fur clump
    marker(222, 712, 3, 1.45)                         # burst seam


# ---------------------------------------------------------------- output
def downscale():
    out = bytearray(OUT * OUT * 3)
    src, dst = BUF, out
    row = W * 3
    for y in range(OUT):
        base = (2 * y) * row
        obase = y * OUT * 3
        for x in range(OUT):
            i = base + x * 6
            j = obase + x * 3
            dst[j] = (src[i] + src[i + 3] + src[i + row]
                      + src[i + row + 3]) >> 2
            dst[j + 1] = (src[i + 1] + src[i + 4] + src[i + row + 1]
                          + src[i + row + 4]) >> 2
            dst[j + 2] = (src[i + 2] + src[i + 5] + src[i + row + 2]
                          + src[i + row + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main(argv):
    path = argv[1] if len(argv) > 1 else "/output/entry.png"
    draw()
    write_png(path, downscale())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
