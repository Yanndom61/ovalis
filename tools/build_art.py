#!/usr/bin/env python3
"""Sprites pixel façon Nintendo DS : aplats, 4 tons, contour net. Voir docs/STYLE-CREATURES.md."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
CW, CH = 96, 96
OUTLINE = (36, 18, 14, 255)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4)) + (255,)


def mix(c, t, toward):
    return tuple(int(c[i] * (1 - t) + toward[i] * t) for i in range(3)) + (255,)


def ramp(base):
    b = base if len(base) == 4 else base + (255,)
    return (
        mix(b, 0.58, (28, 12, 10)),
        mix(b, 0.34, (28, 12, 10)),
        b,
        mix(b, 0.40, (255, 255, 255)),
        mix(b, 0.68, (255, 255, 255)),
    )


class Pix:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and c[3]:
            self.px[x, y] = c

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.put(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                    self.put(x, y, c)

    def disc(self, cx, cy, rx, ry, base):
        colors = ramp(base)
        self.ellipse(cx, cy, rx + 1.15, ry + 1.15, OUTLINE)
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx = (x + 0.5 - cx) / rx
                ny = (y + 0.5 - cy) / ry
                d = nx * nx + ny * ny
                if d > 1:
                    continue
                z = math.sqrt(max(0.0, 1 - d))
                nd = -nx * 0.62 + -ny * 0.78 + z * 0.45
                if nd > 0.82:
                    col = colors[4]
                elif nd > 0.42:
                    col = colors[3]
                elif nd > 0.02:
                    col = colors[2]
                elif nd > -0.38:
                    col = colors[1]
                else:
                    col = colors[0]
                self.put(x, y, col)
        # reflet dur, en haut à gauche
        self.ellipse(cx - rx * 0.32, cy - ry * 0.38, max(1.2, rx * 0.16), max(1.0, ry * 0.12), colors[4])

    def poly(self, pts, c):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]

        def side(a, b, p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

        for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
            for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
                p = (x + 0.5, y + 0.5)
                s = [side(pts[i], pts[(i + 1) % len(pts)], p) for i in range(len(pts))]
                if all(v >= 0 for v in s) or all(v <= 0 for v in s):
                    self.put(x, y, c)

    def shade_poly(self, pts, base):
        colors = ramp(base)
        # contour : on gonfle un peu en dessinant d'abord le polygone en contour via un disque n'est pas pratique.
        self.poly(pts, OUTLINE)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        y0, y1 = min(ys), max(ys)

        def side(a, b, p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

        for y in range(int(y0), int(y1) + 1):
            for x in range(int(min(xs)), int(max(xs)) + 1):
                p = (x + 0.5, y + 0.5)
                s = [side(pts[i], pts[(i + 1) % len(pts)], p) for i in range(len(pts))]
                if not (all(v >= 0 for v in s) or all(v <= 0 for v in s)):
                    continue
                t = 0 if y1 == y0 else (y - y0) / (y1 - y0)
                # lumière en haut
                if t < 0.22:
                    col = colors[3]
                elif t < 0.55:
                    col = colors[2]
                elif t < 0.8:
                    col = colors[1]
                else:
                    col = colors[0]
                self.put(x, y, col)

    def eye(self, x, y, iris, scale=1.0):
        s = scale
        self.ellipse(x, y, 4.6 * s, 5.2 * s, (255, 250, 245, 255))
        self.ellipse(x, y, 4.6 * s, 5.2 * s, OUTLINE)  # will be filled over
        self.disc(x, y, 4.2 * s, 4.8 * s, (255, 250, 245, 255))
        self.ellipse(x + 0.4 * s, y + 0.5 * s, 2.3 * s, 2.7 * s, iris)
        self.ellipse(x + 0.5 * s, y + 0.7 * s, 1.25 * s, 1.45 * s, (18, 10, 10, 255))
        self.ellipse(x - 1.5 * s, y - 1.7 * s, 1.15 * s, 1.15 * s, (255, 255, 255, 255))
        # paupière
        self.ellipse(x, y - 3.6 * s, 4.4 * s, 1.3 * s, OUTLINE)

    def ring(self, cx, cy, r, col, width=1.4):
        for y in range(int(cy - r - 2), int(cy + r + 3)):
            for x in range(int(cx - r - 2), int(cx + r + 3)):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if r - width <= d <= r + 0.4:
                    self.put(x, y, col)

    def line(self, x0, y0, x1, y1, c, w=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(steps):
            t = i / max(1, steps - 1)
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            self.ellipse(x, y, w, w, c)


def shadow(p, cx, y, rx=16):
    p.ellipse(cx, y, rx, 4.2, (20, 24, 28, 90))


def flame(p, cx, cy, s=1.0):
    p.shade_poly(
        [(cx, cy - 16 * s), (cx - 8 * s, cy + 6 * s), (cx + 8 * s, cy + 6 * s)],
        hex_rgb("#ff7a18"),
    )
    p.shade_poly(
        [(cx, cy - 10 * s), (cx - 4 * s, cy + 4 * s), (cx + 4 * s, cy + 4 * s)],
        hex_rgb("#ffe14a"),
    )


def leaf(p, cx, cy, s=1.0, rot=0):
    ang = math.radians(rot)
    def r(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
    p.shade_poly([r(0, -12 * s), r(-5 * s, 4 * s), r(5 * s, 4 * s)], hex_rgb("#2f8a32"))
    p.line(*r(0, -8 * s), *r(0, 3 * s), hex_rgb("#1c5a20"), 0.7)


def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


# --- créatures -----------------------------------------------------------------

def solarix(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 18)
    # queue attachée, pointe en flamme
    p.disc(70, 72, 12, 9, hex_rgb("#c42822"))
    p.shade_poly([(62, 74), (84, 58), (92, 78), (70, 82)], hex_rgb("#e23a2e"))
    p.shade_poly([(86, 48), (78, 66), (96, 64)], hex_rgb("#ff6a1a"))
    p.shade_poly([(88, 40), (82, 56), (94, 54)], hex_rgb("#ffe14a"))
    p.disc(46, 70, 22, 18, hex_rgb("#e23a2e"))
    p.disc(32, 86, 7, 5, hex_rgb("#c42e24"))
    p.disc(60, 86, 7, 5, hex_rgb("#c42e24"))
    if front:
        p.disc(46, 78, 13, 10, hex_rgb("#f6d2a8"))
        p.disc(44, 42, 20, 16, hex_rgb("#ef4a38"))
        # oreilles plantées dans la tête, braise au bout
        p.shade_poly([(30, 40), (18, 12), (40, 32)], hex_rgb("#e23a2e"))
        p.shade_poly([(58, 38), (74, 10), (50, 30)], hex_rgb("#e23a2e"))
        p.shade_poly([(26, 28), (20, 12), (34, 26)], hex_rgb("#ffb15a"))
        p.shade_poly([(62, 26), (70, 12), (54, 26)], hex_rgb("#ffb15a"))
        p.shade_poly([(22, 16), (18, 8), (28, 16)], hex_rgb("#ff5a1a"))
        p.shade_poly([(68, 14), (74, 6), (62, 16)], hex_rgb("#ff5a1a"))
        p.shade_poly([(20, 10), (18, 6), (24, 12)], hex_rgb("#ffe14a"))
        p.shade_poly([(70, 8), (74, 4), (66, 12)], hex_rgb("#ffe14a"))
        p.disc(28, 48, 5, 3.5, hex_rgb("#ff8a78"))
        p.disc(60, 48, 5, 3.5, hex_rgb("#ff8a78"))
        p.shade_poly([(44, 24), (40, 32), (48, 32)], hex_rgb("#ffe9a0"))
        p.eye(34, 42, hex_rgb("#3a2418"), 1.05)
        p.eye(54, 42, hex_rgb("#3a2418"), 1.05)
        p.ellipse(44, 50, 2.2, 1.4, hex_rgb("#5a241c"))
    else:
        p.disc(46, 74, 12, 9, hex_rgb("#b4231c"))
        p.disc(46, 38, 16, 13, hex_rgb("#c42822"))
        p.shade_poly([(34, 36), (24, 14), (44, 30)], hex_rgb("#e23a2e"))
        p.shade_poly([(58, 34), (72, 12), (50, 28)], hex_rgb("#e23a2e"))
        p.shade_poly([(28, 20), (24, 12), (34, 22)], hex_rgb("#ff5a1a"))
        p.shade_poly([(66, 18), (72, 10), (60, 20)], hex_rgb("#ff5a1a"))
        p.shade_poly([(58, 34), (78, 18), (86, 48), (64, 58)], hex_rgb("#ff6a1a"))
        p.shade_poly([(74, 16), (84, 8), (88, 28)], hex_rgb("#ffe14a"))
    return p.im


def nimbleu(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 18)
    p.disc(76, 74, 12, 7, hex_rgb("#1a7e88"))
    p.disc(88, 70, 5, 4, hex_rgb("#9af0e8"))
    p.disc(48, 72, 24, 16, hex_rgb("#2aa8b0"))
    p.disc(48, 78, 14, 9, hex_rgb("#e8fff8"))
    p.disc(32, 86, 6, 4.5, hex_rgb("#1c7f88"))
    p.disc(62, 86, 6, 4.5, hex_rgb("#1c7f88"))
    if front:
        p.disc(48, 44, 22, 15, hex_rgb("#3ec4c4"))
        # branchies en franges
        for side in (-1, 1):
            for i, dy in enumerate((-8, 0, 8)):
                p.shade_poly(
                    [(48 + side * 16, 42 + dy), (48 + side * 30, 36 + dy), (48 + side * 28, 46 + dy), (48 + side * 16, 48 + dy)],
                    hex_rgb("#ff8fb0" if i != 1 else "#ffd6e4"),
                )
        p.shade_poly([(48, 16), (36, 36), (60, 36)], hex_rgb("#7ee0ea"))
        p.eye(38, 44, hex_rgb("#16324a"), 1.1)
        p.eye(58, 44, hex_rgb("#16324a"), 1.1)
        p.ellipse(48, 52, 4.2, 2.2, hex_rgb("#0e4a52"))
        p.disc(48, 80, 5.2, 5.2, hex_rgb("#f4fbff"))
        p.ellipse(46, 78, 1.5, 1.5, (255, 255, 255, 255))
    else:
        p.disc(48, 42, 18, 14, hex_rgb("#1f8f96"))
        for side in (-1, 1):
            p.shade_poly([(48 + side * 10, 40), (48 + side * 26, 30), (48 + side * 22, 48)], hex_rgb("#ff8fb0"))
        p.disc(48, 36, 8, 6, hex_rgb("#7ee0ea"))
        p.disc(48, 78, 4, 4, hex_rgb("#f4fbff"))
    return p.im


def verdelin(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 18)
    # masse de feuilles, comme un hérisson
    for ang in range(0, 360, 18):
        rad = math.radians(ang - 90)
        leaf(p, 48 + math.cos(rad) * 24, 60 + math.sin(rad) * 20, 1.2, ang)
    p.disc(48, 62, 20, 18, hex_rgb("#3aaa45"))
    p.disc(48, 70, 12, 10, hex_rgb("#e7f6c8"))
    p.disc(34, 84, 6, 5, hex_rgb("#2d7a32"))
    p.disc(62, 84, 6, 5, hex_rgb("#2d7a32"))
    if front:
        p.disc(48, 46, 14, 12, hex_rgb("#46c056"))
        p.disc(48, 22, 6.5, 7, hex_rgb("#f48ab0"))
        p.shade_poly([(48, 10), (42, 22), (54, 22)], hex_rgb("#ffb4cc"))
        p.disc(48, 18, 2.6, 2.6, hex_rgb("#fff0f4"))
        p.eye(41, 46, hex_rgb("#204018"), 0.9)
        p.eye(55, 46, hex_rgb("#204018"), 0.9)
        p.ellipse(48, 52, 2.2, 1.3, hex_rgb("#245028"))
    else:
        p.disc(48, 48, 16, 14, hex_rgb("#2d8a38"))
        for x, y in ((36, 30), (48, 24), (60, 30), (30, 46), (66, 46)):
            leaf(p, x, y, 0.85, -90)
        p.disc(48, 18, 5, 6, hex_rgb("#f48ab0"))
    return p.im


def grounin(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 18)
    p.disc(72, 72, 8, 6, hex_rgb("#c47a48"))  # queue
    p.disc(48, 66, 26, 22, hex_rgb("#d4925a"))
    p.disc(48, 74, 16, 12, hex_rgb("#f0c090"))
    p.disc(30, 84, 8, 6, hex_rgb("#a86840"))
    p.disc(66, 84, 8, 6, hex_rgb("#a86840"))
    p.disc(48, 40, 20, 16, hex_rgb("#e0a06a"))
    # groin
    p.disc(48, 52, 12, 8, hex_rgb("#f0b48a"))
    p.ellipse(43, 52, 1.6, 2.0, hex_rgb("#6a4030"))
    p.ellipse(53, 52, 1.6, 2.0, hex_rgb("#6a4030"))
    # défenses
    p.shade_poly([(36, 50), (30, 64), (38, 56)], hex_rgb("#f4efe4"))
    p.shade_poly([(60, 50), (66, 64), (58, 56)], hex_rgb("#f4efe4"))
    # oreilles
    p.shade_poly([(30, 32), (24, 16), (38, 30)], hex_rgb("#e0a06a"))
    p.shade_poly([(66, 32), (72, 16), (58, 30)], hex_rgb("#e0a06a"))
    if front:
        p.eye(36, 36, hex_rgb("#3a2418"), 0.85)
        p.eye(60, 36, hex_rgb("#3a2418"), 0.85)
        p.line(30, 32, 40, 34, OUTLINE, 0.8)
        p.line(66, 32, 56, 34, OUTLINE, 0.8)
    else:
        p.disc(48, 36, 10, 7, hex_rgb("#b87448"))
    return p.im


def mouettine(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90)
    # ailes
    p.shade_poly([(20, 58), (4, 40), (28, 50)], hex_rgb("#3aa0d8"))
    p.shade_poly([(76, 58), (92, 40), (68, 50)], hex_rgb("#3aa0d8"))
    p.disc(18, 52, 8, 4, hex_rgb("#e8f6ff"))
    p.disc(78, 52, 8, 4, hex_rgb("#e8f6ff"))
    p.disc(48, 64, 18, 16, hex_rgb("#f7fbff"))
    p.disc(48, 70, 10, 8, hex_rgb("#d8e8f4"))
    # pattes
    p.line(40, 78, 36, 88, hex_rgb("#f0a040"), 1.2)
    p.line(56, 78, 60, 88, hex_rgb("#f0a040"), 1.2)
    p.disc(48, 40, 14, 12, hex_rgb("#fffef8"))
    # bec
    p.shade_poly([(48, 46), (40, 52), (56, 52)], hex_rgb("#f0a020"))
    # huppe
    p.shade_poly([(48, 18), (42, 32), (54, 32)], hex_rgb("#ffe14a"))
    if front:
        p.eye(40, 38, hex_rgb("#1a3050"), 0.9)
        p.eye(56, 38, hex_rgb("#1a3050"), 0.9)
    else:
        p.disc(48, 38, 8, 5, hex_rgb("#d0e4f4"))
        p.shade_poly([(48, 22), (40, 36), (56, 36)], hex_rgb("#3aa0d8"))
    return p.im


def taupion(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 18)
    p.disc(48, 70, 28, 16, hex_rgb("#8a6248"))
    p.disc(48, 74, 16, 8, hex_rgb("#c49a78"))
    # griffes
    for x in (24, 34, 62, 72):
        p.shade_poly([(x, 78), (x - 3, 90), (x + 3, 90)], hex_rgb("#f0e0c8"))
    p.disc(48, 46, 18, 14, hex_rgb("#a07858"))
    p.disc(48, 54, 10, 7, hex_rgb("#f0a0b0"))  # nez
    p.ellipse(45, 54, 1.2, 1.6, hex_rgb("#6a3040"))
    p.ellipse(51, 54, 1.2, 1.6, hex_rgb("#6a3040"))
    if front:
        p.eye(36, 42, hex_rgb("#2a1810"), 0.55)
        p.eye(60, 42, hex_rgb("#2a1810"), 0.55)
    else:
        p.disc(48, 48, 12, 8, hex_rgb("#6a4838"))
    return p.im


def lampyrin(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90)
    # pattes
    for x in (30, 40, 56, 66):
        p.line(x, 70, x - 4, 88, hex_rgb("#2a2418"), 1.1)
    # abdomen lumineux
    p.disc(48, 72, 14, 12, hex_rgb("#d6f25a"))
    p.ellipse(48, 70, 6, 4, hex_rgb("#f8ffb0"))
    # carapace
    p.disc(48, 48, 20, 16, hex_rgb("#3c4a28"))
    p.line(48, 34, 48, 62, hex_rgb("#243018"), 1.0)
    p.disc(48, 44, 8, 4, hex_rgb("#6a8440"))
    # tête
    p.disc(48, 30, 10, 8, hex_rgb("#2a3420"))
    p.line(40, 24, 34, 12, hex_rgb("#1c2414"), 0.8)
    p.line(56, 24, 62, 12, hex_rgb("#1c2414"), 0.8)
    if front:
        p.eye(42, 30, hex_rgb("#e8ff70"), 0.7)
        p.eye(54, 30, hex_rgb("#e8ff70"), 0.7)
    else:
        p.disc(48, 46, 12, 8, hex_rgb("#243018"))
        p.disc(48, 74, 8, 6, hex_rgb("#f4ff9a"))
    return p.im


def petaline(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90)
    # tige et feuilles
    p.line(48, 50, 48, 88, hex_rgb("#2f8a32"), 2.2)
    leaf(p, 34, 70, 0.9, -40)
    leaf(p, 64, 74, 0.9, 40)
    # pétales
    for ang in range(0, 360, 45):
        rad = math.radians(ang - 90)
        p.disc(48 + math.cos(rad) * 14, 36 + math.sin(rad) * 12, 8, 6, hex_rgb("#ff8ab0"))
    p.disc(48, 36, 10, 9, hex_rgb("#ffe07a"))
    if front:
        p.eye(44, 36, hex_rgb("#5a2840"), 0.7)
        p.eye(52, 36, hex_rgb("#5a2840"), 0.7)
        p.ellipse(48, 40, 1.6, 1.0, hex_rgb("#a04060"))
    else:
        p.disc(48, 36, 8, 7, hex_rgb("#ffb0c8"))
    return p.im


def rocadon(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 20)
    p.disc(48, 78, 26, 12, hex_rgb("#8a9098"))
    p.disc(30, 84, 10, 7, hex_rgb("#6a7078"))
    p.disc(66, 84, 10, 7, hex_rgb("#6a7078"))
    # bras
    p.disc(22, 62, 8, 10, hex_rgb("#9aa0a8"))
    p.disc(74, 62, 8, 10, hex_rgb("#9aa0a8"))
    p.disc(48, 58, 22, 18, hex_rgb("#b0b6be"))
    # mousse
    p.disc(40, 64, 6, 3, hex_rgb("#4a9a48"))
    # tête
    p.disc(48, 34, 16, 13, hex_rgb("#c4c8d0"))
    # cristal
    p.shade_poly([(48, 8), (40, 26), (56, 26)], hex_rgb("#7ec8ff"))
    p.shade_poly([(48, 12), (44, 24), (52, 24)], hex_rgb("#e8f8ff"))
    if front:
        p.eye(40, 34, hex_rgb("#2a3038"), 0.8)
        p.eye(56, 34, hex_rgb("#2a3038"), 0.8)
        p.line(42, 42, 54, 42, hex_rgb("#5a6068"), 0.9)
    else:
        p.disc(48, 36, 10, 7, hex_rgb("#8a9098"))
        p.shade_poly([(48, 10), (42, 28), (54, 28)], hex_rgb("#7ec8ff"))
    return p.im


def nebulette(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90, 14)
    # corps qui se dissout
    p.disc(48, 66, 18, 16, hex_rgb("#d8e4f4"))
    p.ellipse(48, 78, 14, 8, (200, 214, 230, 120))
    p.ellipse(40, 84, 4, 3, (220, 230, 240, 80))
    p.ellipse(58, 82, 5, 3, (220, 230, 240, 80))
    # queue de brume
    p.disc(74, 60, 10, 5, (210, 220, 235, 160))
    p.disc(48, 40, 16, 14, hex_rgb("#eef4ff"))
    # oreilles de chat
    p.shade_poly([(34, 34), (28, 16), (42, 30)], hex_rgb("#f4f8ff"))
    p.shade_poly([(62, 34), (68, 16), (54, 30)], hex_rgb("#f4f8ff"))
    p.shade_poly([(34, 32), (30, 20), (40, 30)], hex_rgb("#c8b0d8"))
    p.shade_poly([(62, 32), (66, 20), (56, 30)], hex_rgb("#c8b0d8"))
    if front:
        p.eye(40, 40, hex_rgb("#5a3a78"), 1.05)
        p.eye(56, 40, hex_rgb("#5a3a78"), 1.05)
        p.ellipse(48, 48, 1.8, 1.2, hex_rgb("#6a5880"))
    else:
        p.disc(48, 40, 9, 6, hex_rgb("#d0d8ea"))
    return p.im


def piquorin(front=True):
    p = Pix(CW, CH)
    shadow(p, 48, 90)
    for ang in range(0, 360, 24):
        rad = math.radians(ang - 90)
        x = 48 + math.cos(rad) * 22
        y = 58 + math.sin(rad) * 18
        p.shade_poly([(x, y), (x + math.cos(rad) * 10, y + math.sin(rad) * 10 - 2), (x + 4, y + 4)], hex_rgb("#f0c24a"))
    p.disc(48, 62, 20, 18, hex_rgb("#f2c14a"))
    p.disc(48, 70, 12, 10, hex_rgb("#fff0c0"))
    p.disc(34, 82, 6, 5, hex_rgb("#d49a30"))
    p.disc(62, 82, 6, 5, hex_rgb("#d49a30"))
    p.disc(48, 40, 14, 12, hex_rgb("#ffd56a"))
    if front:
        p.eye(41, 40, hex_rgb("#3a2810"), 0.85)
        p.eye(55, 40, hex_rgb("#3a2810"), 0.85)
        p.ellipse(48, 48, 2.6, 1.6, hex_rgb("#a06020"))
    else:
        p.disc(48, 42, 8, 6, hex_rgb("#e0a830"))
    return p.im


CREATURES = {
    "solarix": solarix,
    "nimbleu": nimbleu,
    "verdelin": verdelin,
    "grounin": grounin,
    "mouettine": mouettine,
    "taupion": taupion,
    "lampyrin": lampyrin,
    "petaline": petaline,
    "rocadon": rocadon,
    "nebulette": nebulette,
    "piquorin": piquorin,
}


# --- personnages ---------------------------------------------------------------

class Person:
    def __init__(self):
        self.art = Pix(64, 80)
        self.mask = Pix(64, 80)

    def skin(self, cx, cy, rx, ry):
        self.art.disc(cx, cy, rx, ry, hex_rgb("#f0c4a0"))
        self.mask.ellipse(cx, cy, rx, ry, (0, 255, 0, 255))

    def hair(self, kind, cx, cy, rx, ry, extra=None):
        self.art.disc(cx, cy, rx, ry, hex_rgb("#3a4a88"))
        self.mask.ellipse(cx, cy, rx, ry, (255, 0, 0, 255))
        if extra:
            extra(self)

    def eye(self, x, y):
        self.art.eye(x, y, hex_rgb("#2a4a78"), 0.72)
        self.mask.ellipse(x, y, 3.2, 3.6, (0, 0, 255, 255))


def _legs(p, step, pants):
    dx = 3 if step else -3
    p.art.disc(26 + dx, 70, 5, 8, pants)
    p.art.disc(38 - dx, 70, 5, 8, pants)
    p.art.disc(24 + dx, 78, 6, 3, hex_rgb("#2a241c"))
    p.art.disc(40 - dx, 78, 6, 3, hex_rgb("#2a241c"))


def _body_front(p, step, cloth, hair_fn, face, extras):
    p.art.ellipse(32, 78, 14, 3.5, (20, 24, 28, 80))
    _legs(p, step, hex_rgb("#2c3a55"))
    p.art.disc(32, 52, 14, 16, cloth)
    # bras
    p.art.disc(16, 54, 5, 8, cloth)
    p.art.disc(48, 54, 5, 8, cloth)
    p.skin(32, 30, 12, 11)
    hair_fn(p)
    if face:
        p.eye(26, 30)
        p.eye(38, 30)
        p.art.ellipse(32, 36, 1.3, 1.0, hex_rgb("#c48a78"))
    extras(p)


def hero(step, facing):
    p = Person()
    cloth = hex_rgb("#1f9a8c")
    if facing == "down":
        def hair(pp):
            pp.art.disc(32, 22, 13, 8, hex_rgb("#24366e"))
            pp.mask.ellipse(32, 22, 13, 8, (255, 0, 0, 255))
            # mèches
            pp.art.shade_poly([(20, 24), (16, 36), (28, 28)], hex_rgb("#24366e"))
            pp.art.shade_poly([(44, 24), (50, 36), (36, 28)], hex_rgb("#24366e"))
            pp.mask.ellipse(20, 30, 5, 6, (255, 0, 0, 255))
            pp.mask.ellipse(44, 30, 5, 6, (255, 0, 0, 255))

        def extras(pp):
            # lunettes sur le front
            pp.art.ring(26, 20, 5, hex_rgb("#e6c36a"), 1.3)
            pp.art.ring(38, 20, 5, hex_rgb("#e6c36a"), 1.3)
            pp.art.line(31, 20, 33, 20, hex_rgb("#e6c36a"), 0.8)
            pp.art.ellipse(26, 20, 3.2, 3.2, (120, 190, 210, 180))
            pp.art.ellipse(38, 20, 3.2, 3.2, (120, 190, 210, 180))
            # sacoche
            pp.art.disc(48, 60, 7, 8, hex_rgb("#8a5a32"))
            pp.art.line(44, 52, 50, 54, hex_rgb("#5a3a22"), 1.0)
            # poche du sweat
            pp.art.disc(32, 58, 6, 3, hex_rgb("#14786c"))

        _body_front(p, step, cloth, hair, True, extras)
    elif facing == "up":
        p.art.ellipse(32, 78, 14, 3.5, (20, 24, 28, 80))
        _legs(p, step, hex_rgb("#2c3a55"))
        p.art.disc(32, 52, 14, 16, cloth)
        p.art.disc(16, 54, 5, 8, cloth)
        p.art.disc(48, 54, 5, 8, cloth)
        p.art.disc(32, 28, 13, 12, hex_rgb("#24366e"))
        p.mask.ellipse(32, 28, 13, 12, (255, 0, 0, 255))
        p.art.disc(50, 58, 6, 7, hex_rgb("#8a5a32"))
    else:
        # profil gauche
        p.art.ellipse(30, 78, 12, 3.2, (20, 24, 28, 80))
        dx = 3 if step else -2
        p.art.disc(26 + dx, 70, 5, 8, hex_rgb("#2c3a55"))
        p.art.disc(34 - dx, 68, 5, 7, hex_rgb("#2c3a55"))
        p.art.disc(28, 52, 12, 15, cloth)
        p.art.disc(18, 56, 4, 7, cloth)
        p.skin(30, 30, 10, 11)
        p.art.disc(28, 22, 11, 8, hex_rgb("#24366e"))
        p.mask.ellipse(28, 22, 11, 8, (255, 0, 0, 255))
        p.art.shade_poly([(20, 26), (14, 40), (26, 32)], hex_rgb("#24366e"))
        p.mask.ellipse(18, 32, 5, 6, (255, 0, 0, 255))
        p.eye(24, 30)
        p.art.ring(22, 20, 4.5, hex_rgb("#e6c36a"), 1.2)
        p.art.disc(40, 60, 6, 7, hex_rgb("#8a5a32"))
    return p


def heroine(step, facing):
    p = Person()
    cloth = hex_rgb("#f7f4ef")
    orange = hex_rgb("#f08a3c")
    if facing == "down":
        def hair(pp):
            pp.art.disc(34, 24, 12, 8, hex_rgb("#7a4ea8"))
            pp.mask.ellipse(34, 24, 12, 8, (255, 0, 0, 255))
            # tresse
            for i, yy in enumerate(range(32, 58, 5)):
                pp.art.disc(46, yy, 3.2, 3.2, hex_rgb("#6a3e98"))
                pp.mask.ellipse(46, yy, 3.2, 3.2, (255, 0, 0, 255))
            pp.art.disc(46, 58, 2.2, 2.2, hex_rgb("#f0c84a"))

        def extras(pp):
            pp.art.disc(32, 16, 11, 5, hex_rgb("#f0c84a"))  # béret
            pp.art.disc(40, 14, 2, 2, hex_rgb("#e07a28"))
            # manches orange
            pp.art.disc(16, 54, 5.2, 8, orange)
            pp.art.disc(48, 54, 5.2, 8, orange)
            pp.art.line(24, 48, 40, 48, hex_rgb("#e07a28"), 1.0)

        _body_front(p, step, cloth, hair, True, extras)
    elif facing == "up":
        p.art.ellipse(32, 78, 14, 3.5, (20, 24, 28, 80))
        _legs(p, step, hex_rgb("#2c3a55"))
        p.art.disc(32, 52, 14, 16, cloth)
        p.art.disc(16, 54, 5, 8, orange)
        p.art.disc(48, 54, 5, 8, orange)
        p.art.disc(32, 26, 13, 12, hex_rgb("#7a4ea8"))
        p.mask.ellipse(32, 26, 13, 12, (255, 0, 0, 255))
        for yy in range(34, 60, 5):
            p.art.disc(46, yy, 3, 3, hex_rgb("#6a3e98"))
            p.mask.ellipse(46, yy, 3, 3, (255, 0, 0, 255))
        p.art.disc(32, 14, 11, 5, hex_rgb("#f0c84a"))
    else:
        p.art.ellipse(30, 78, 12, 3.2, (20, 24, 28, 80))
        dx = 3 if step else -2
        p.art.disc(26 + dx, 70, 5, 8, hex_rgb("#2c3a55"))
        p.art.disc(34 - dx, 68, 5, 7, hex_rgb("#2c3a55"))
        p.art.disc(28, 52, 12, 15, cloth)
        p.art.disc(16, 56, 4.5, 7, orange)
        p.skin(30, 30, 10, 11)
        p.art.disc(28, 22, 11, 8, hex_rgb("#7a4ea8"))
        p.mask.ellipse(28, 22, 11, 8, (255, 0, 0, 255))
        for yy in range(32, 56, 5):
            p.art.disc(40, yy, 2.8, 2.8, hex_rgb("#6a3e98"))
            p.mask.ellipse(40, yy, 2.8, 2.8, (255, 0, 0, 255))
        p.art.disc(28, 16, 9, 4, hex_rgb("#f0c84a"))
        p.eye(24, 30)
    return p


def professor(step, facing):
    p = Person()
    cloth = hex_rgb("#2f8a4a")
    if facing == "down":
        def hair(pp):
            pp.art.disc(32, 24, 14, 9, hex_rgb("#d5d8e0"))
            pp.mask.ellipse(32, 24, 14, 9, (255, 0, 0, 255))
            pp.art.disc(20, 32, 4, 7, hex_rgb("#c8ccd4"))
            pp.art.disc(44, 32, 4, 7, hex_rgb("#c8ccd4"))
            pp.mask.ellipse(20, 32, 4, 7, (255, 0, 0, 255))
            pp.mask.ellipse(44, 32, 4, 7, (255, 0, 0, 255))

        def extras(pp):
            pp.art.ring(26, 30, 6.2, hex_rgb("#3a4048"), 1.15)
            pp.art.ring(38, 30, 6.2, hex_rgb("#3a4048"), 1.15)
            pp.art.line(32, 30, 34, 30, hex_rgb("#3a4048"), 0.7)
            # col de blouse
            pp.art.shade_poly([(24, 44), (32, 52), (40, 44)], hex_rgb("#f4f7f2"))

        _body_front(p, step, cloth, hair, True, extras)
    elif facing == "up":
        p.art.ellipse(32, 78, 14, 3.5, (20, 24, 28, 80))
        _legs(p, step, hex_rgb("#2c3a55"))
        p.art.disc(32, 52, 14, 16, cloth)
        p.art.disc(16, 54, 5, 8, cloth)
        p.art.disc(48, 54, 5, 8, cloth)
        p.art.disc(32, 26, 14, 12, hex_rgb("#d5d8e0"))
        p.mask.ellipse(32, 26, 14, 12, (255, 0, 0, 255))
    else:
        p.art.ellipse(30, 78, 12, 3.2, (20, 24, 28, 80))
        dx = 3 if step else -2
        p.art.disc(26 + dx, 70, 5, 8, hex_rgb("#2c3a55"))
        p.art.disc(34 - dx, 68, 5, 7, hex_rgb("#2c3a55"))
        p.art.disc(28, 52, 12, 15, cloth)
        p.skin(30, 30, 10, 11)
        p.art.disc(28, 22, 12, 9, hex_rgb("#d5d8e0"))
        p.mask.ellipse(28, 22, 12, 9, (255, 0, 0, 255))
        p.eye(24, 30)
        p.art.ring(22, 30, 5.5, hex_rgb("#3a4048"), 1.1)
    return p


def rival(step, facing):
    p = Person()
    cloth = hex_rgb("#2a2e38")
    if facing == "down":
        def hair(pp):
            pp.art.disc(32, 20, 13, 7, hex_rgb("#f4f6fb"))
            pp.mask.ellipse(32, 20, 13, 7, (255, 0, 0, 255))
            for x in (18, 26, 32, 40, 48):
                pp.art.shade_poly([(x, 18), (x - 3, 6), (x + 3, 8)], hex_rgb("#f7f8fc"))
                pp.mask.ellipse(x, 12, 3, 6, (255, 0, 0, 255))

        def extras(pp):
            pp.art.disc(32, 46, 12, 4, hex_rgb("#7a3ec0"))
            pp.art.shade_poly([(22, 48), (18, 64), (28, 52)], hex_rgb("#7a3ec0"))
            pp.art.line(24, 50, 40, 50, hex_rgb("#c8a0e8"), 0.7)

        _body_front(p, step, cloth, hair, True, extras)
    elif facing == "up":
        p.art.ellipse(32, 78, 14, 3.5, (20, 24, 28, 80))
        _legs(p, step, hex_rgb("#1c2030"))
        p.art.disc(32, 52, 14, 16, cloth)
        p.art.disc(16, 54, 5, 8, cloth)
        p.art.disc(48, 54, 5, 8, cloth)
        p.art.disc(32, 46, 8, 3, hex_rgb("#7a3ec0"))
        p.art.disc(32, 22, 13, 10, hex_rgb("#f4f6fb"))
        p.mask.ellipse(32, 22, 13, 10, (255, 0, 0, 255))
        for x in (20, 32, 44):
            p.art.shade_poly([(x, 16), (x - 2, 4), (x + 3, 8)], hex_rgb("#f7f8fc"))
            p.mask.ellipse(x, 10, 3, 5, (255, 0, 0, 255))
    else:
        p.art.ellipse(30, 78, 12, 3.2, (20, 24, 28, 80))
        dx = 3 if step else -2
        p.art.disc(26 + dx, 70, 5, 8, hex_rgb("#1c2030"))
        p.art.disc(34 - dx, 68, 5, 7, hex_rgb("#1c2030"))
        p.art.disc(28, 52, 12, 15, cloth)
        p.skin(30, 30, 10, 11)
        p.art.disc(28, 20, 11, 8, hex_rgb("#f4f6fb"))
        p.mask.ellipse(28, 20, 11, 8, (255, 0, 0, 255))
        for x in (20, 28, 36):
            p.art.shade_poly([(x, 16), (x - 2, 4), (x + 2, 8)], hex_rgb("#f7f8fc"))
            p.mask.ellipse(x, 10, 2.5, 5, (255, 0, 0, 255))
        p.art.disc(24, 46, 8, 3.5, hex_rgb("#7a3ec0"))
        p.eye(24, 30)
    return p


CASTS = {"hero": hero, "heroine": heroine, "professor": professor, "rival": rival}


def flip(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


# --- tuiles --------------------------------------------------------------------

def tile_grass(var=0):
    t = Pix(32, 32)
    base = hex_rgb("#4ea043" if var else "#58ae48")
    dark = hex_rgb("#3d8a36")
    light = hex_rgb("#7cc86a")
    t.rect(0, 0, 32, 32, base)
    for i in range(8):
        x = (i * 7 + var * 3) % 28
        y = (i * 5 + 4) % 26
        t.line(x, y + 6, x + 1, y, light, 0.6)
        t.line(x + 3, y + 7, x + 2, y + 1, dark, 0.5)
    t.rect(0, 30, 32, 2, dark)
    return t.im


def tile_flowers():
    t = Pix(32, 32)
    t.im.paste(tile_grass(1), (0, 0))
    # bord de bois (petite barrière)
    t.rect(0, 26, 32, 3, hex_rgb("#a87840"))
    t.rect(0, 26, 32, 1, hex_rgb("#e0b070"))
    for x, col in ((6, "#f06078"), (14, "#ffe06a"), (22, "#f0f4ff"), (27, "#ff90b0")):
        t.ellipse(x, 16, 3, 3, hex_rgb(col))
        t.ellipse(x - 1, 15, 1, 1, (255, 255, 255, 255))
        t.line(x, 19, x, 25, hex_rgb("#2f7a32"), 0.6)
    return t.im


def tile_path():
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#d8b072"))
    stones = [(4, 4), (16, 6), (26, 8), (8, 16), (20, 18), (6, 26), (22, 24)]
    for x, y in stones:
        t.ellipse(x, y, 5, 4, hex_rgb("#e8c890"))
        t.ellipse(x - 1, y - 1, 2, 1.2, hex_rgb("#f4e0b8"))
        t.ring(x, y, 4.2, hex_rgb("#a88448"), 0.7)
    t.rect(0, 0, 2, 32, hex_rgb("#b88a48"))
    t.rect(30, 0, 2, 32, hex_rgb("#8a6430"))
    return t.im


def tile_tall():
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#2f6a30"))
    t.rect(0, 22, 32, 10, hex_rgb("#245828"))
    for i in range(10):
        x = 2 + i * 3
        h = 14 + (i % 3) * 4
        t.line(x, 30, x + (i % 2), 30 - h, hex_rgb("#8ed45a"), 0.9)
        t.line(x + 1, 30, x + 1, 18, hex_rgb("#3e8a38"), 0.6)
    return t.im


def tile_water(frame=0):
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#3aa0d0"))
    t.rect(0, 0, 32, 8, hex_rgb("#68c4e4"))
    shift = 4 if frame else 0
    for y in (10, 18, 26):
        for x in range(-8, 32, 10):
            t.ellipse(x + shift, y, 4, 1.2, hex_rgb("#e8f8ff"))
    t.ellipse(8 + shift, 6, 3, 1.4, (255, 255, 255, 180))
    return t.im


def tile_tree():
    t = Pix(32, 48)
    t.rect(14, 30, 5, 16, hex_rgb("#6a4428"))
    t.rect(15, 32, 2, 12, hex_rgb("#c09058"))
    t.disc(16, 20, 13, 12, hex_rgb("#217a32"))
    t.disc(11, 16, 7, 6, hex_rgb("#3ea84a"))
    t.disc(20, 14, 5, 4, hex_rgb("#8ed85e"))
    t.ellipse(9, 12, 2, 1.3, (255, 255, 255, 210))
    t.ellipse(22, 22, 3, 2, hex_rgb("#145c22"))
    return t.im


def tile_roof(color):
    t = Pix(32, 32)
    c = hex_rgb(color)
    dark = ramp(c)[0]
    light = ramp(c)[3]
    t.rect(0, 0, 32, 32, c)
    for y in range(4, 32, 6):
        t.rect(0, y, 32, 2, dark)
        t.rect(0, y, 32, 1, light)
    t.rect(0, 0, 32, 3, light)
    t.rect(28, 0, 4, 32, dark)
    return t.im


def tile_wall():
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#f0e0c4"))
    t.rect(0, 0, 32, 3, hex_rgb("#d8c4a4"))
    t.rect(0, 29, 32, 3, hex_rgb("#c8b090"))
    # fenêtre
    t.rect(8, 8, 16, 14, hex_rgb("#8fd0e8"))
    t.rect(8, 8, 16, 2, hex_rgb("#f4fcff"))
    t.line(16, 8, 16, 22, hex_rgb("#f0e0c4"), 1.0)
    t.line(8, 15, 24, 15, hex_rgb("#f0e0c4"), 1.0)
    t.rect(7, 7, 18, 1, hex_rgb("#6a5038"))
    t.rect(7, 22, 18, 1, hex_rgb("#6a5038"))
    return t.im


def tile_door(blue=False):
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#e6d2b0"))
    col = hex_rgb("#3a6ea8" if blue else "#8a4e2c")
    t.rect(7, 4, 18, 26, col)
    light = ramp(col)[3]
    t.rect(9, 6, 6, 10, light)
    t.rect(17, 6, 6, 10, light)
    t.rect(9, 18, 14, 8, ramp(col)[1])
    t.ellipse(20, 18, 1.4, 1.4, hex_rgb("#f0d080"))
    t.rect(6, 28, 20, 3, hex_rgb("#6a5038"))
    return t.im


def tile_floor(alt=False):
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#e7d3a4" if not alt else "#d8c090"))
    for y in range(0, 32, 8):
        t.rect(0, y, 32, 1, hex_rgb("#b89868"))
    t.line(16, 0, 16, 8, hex_rgb("#b89868"), 0.6)
    t.line(8, 8, 8, 16, hex_rgb("#b89868"), 0.6)
    return t.im


def tile_counter():
    t = Pix(32, 32)
    t.rect(0, 0, 32, 32, hex_rgb("#c49a62"))
    t.rect(0, 0, 32, 8, hex_rgb("#f0d8a8"))
    t.rect(0, 8, 32, 2, hex_rgb("#8a6240"))
    return t.im


def tile_sign():
    t = Pix(32, 32)
    t.im.paste(tile_grass(0), (0, 0))
    t.rect(14, 14, 4, 16, hex_rgb("#6a4428"))
    t.rect(4, 6, 24, 12, hex_rgb("#f4e2b8"))
    t.rect(4, 6, 24, 2, hex_rgb("#fff6e0"))
    t.rect(6, 6, 1, 12, OUTLINE)
    t.rect(27, 6, 1, 12, OUTLINE)
    return t.im


def tile_pc():
    t = Pix(32, 32)
    t.im.paste(tile_floor(0), (0, 0))
    t.rect(6, 8, 20, 16, hex_rgb("#d8dde6"))
    t.rect(8, 10, 16, 8, hex_rgb("#67d0ff"))
    t.ellipse(16, 12, 2, 1, (255, 255, 255, 220))
    t.rect(12, 24, 8, 4, hex_rgb("#8a9098"))
    return t.im


def tile_bed():
    t = Pix(32, 32)
    t.im.paste(tile_floor(1), (0, 0))
    t.rect(4, 8, 24, 18, hex_rgb("#f4f7fb"))
    t.rect(4, 8, 24, 6, hex_rgb("#8fd0c8"))
    t.rect(4, 20, 24, 4, hex_rgb("#6aa8b0"))
    return t.im


def tile_fountain():
    t = Pix(32, 32)
    t.im.paste(tile_grass(0), (0, 0))
    t.ellipse(16, 20, 12, 7, hex_rgb("#d8d0c4"))
    t.ellipse(16, 18, 8, 4, hex_rgb("#6ec8e4"))
    t.ellipse(16, 10, 3, 6, hex_rgb("#c8ccd0"))
    t.ellipse(16, 8, 1.4, 2, hex_rgb("#e8f8ff"))
    return t.im


def build_tiles():
    sheet = Image.new("RGBA", (32 * 20, 80), (0, 0, 0, 0))
    tiles = [
        tile_grass(0), tile_grass(1), tile_flowers(), tile_path(), tile_tall(),
        tile_water(0), None, tile_roof("#d64545"), tile_roof("#3a6ea8"), tile_wall(),
        tile_door(False), tile_door(True), tile_floor(False), tile_floor(True),
        tile_counter(), tile_sign(), tile_pc(), tile_bed(), tile_fountain(), tile_water(1),
    ]
    for i, im in enumerate(tiles):
        if im is None:
            continue
        sheet.paste(im, (i * 32, 0), im)
    tree = tile_tree()
    sheet.paste(tree, (6 * 32, 32), tree)
    save(sheet, OUT / "tiles" / "tileset.png")


# --- fonds de combat -----------------------------------------------------------

def battle_bg(place, band):
    w, h = 640, 360
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    dr = ImageDraw.Draw(im)
    skies = {
        "day": ((120, 196, 240), (198, 228, 255)),
        "evening": ((255, 122, 64), (255, 196, 120)),
        "night": ((12, 18, 48), (28, 36, 78)),
    }
    top, bot = skies[band]
    for y in range(int(h * 0.62)):
        t = y / (h * 0.62)
        col = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        dr.line([(0, y), (w, y)], fill=col)
    # collines
    hill = (70, 130, 70) if band == "day" else ((120, 70, 40) if band == "evening" else (24, 40, 48))
    hill2 = tuple(min(255, c + 30) for c in hill)
    dr.polygon([(0, 210), (80, 150), (180, 190), (300, 140), (440, 188), (560, 150), (640, 200), (640, 360), (0, 360)], fill=hill)
    dr.polygon([(0, 250), (120, 200), (260, 240), (400, 190), (520, 230), (640, 210), (640, 360), (0, 360)], fill=hill2)
    ground = {
        "grass": (78, 146, 58),
        "town": (146, 132, 96),
        "water": (46, 118, 158),
        "cave": (62, 56, 68),
        "indoor": (196, 170, 130),
    }[place]
    dr.rectangle([0, 200, w, h], fill=ground)
    if place == "grass":
        dr.rectangle([0, 200, w, 214], fill=(118, 176, 78))
        for x in range(0, w, 18):
            dr.polygon([(x, 230), (x + 5, 214), (x + 10, 230)], fill=(48, 120, 42))
            dr.polygon([(x + 8, 246), (x + 12, 228), (x + 18, 246)], fill=(96, 168, 64))
        dr.ellipse([40, 250, 280, 330], fill=(96, 70, 40))
        dr.ellipse([360, 210, 600, 280], fill=(70, 120, 48))
    # arbres en volume, pas des cônes
    if place in ("grass", "town"):
        canopy = (36, 120, 48) if band != "night" else (18, 48, 30)
        light = (110, 190, 80) if band != "night" else (40, 80, 48)
        for x in (30, 100, 500, 580):
            dr.rectangle([x + 16, 188, x + 24, 236], fill=(90, 60, 36))
            dr.ellipse([x, 150, x + 48, 206], fill=canopy)
            dr.ellipse([x + 6, 146, x + 28, 176], fill=light)
    if place == "town":
        dr.rectangle([70, 150, 150, 230], fill=(220, 190, 160))
        dr.polygon([(60, 150), (110, 110), (160, 150)], fill=(180, 60, 50))
        dr.rectangle([90, 180, 114, 220], fill=(70, 120, 160))
        dr.rectangle([430, 140, 540, 230], fill=(210, 180, 150))
        dr.polygon([(420, 140), (485, 96), (550, 140)], fill=(50, 90, 150))
    if place == "water":
        dr.rectangle([0, 250, w, h], fill=(40, 130, 170))
        for y in (270, 300, 330):
            dr.arc([20, y, 300, y + 20], 200, 340, fill=(230, 248, 255), width=2)
            dr.arc([300, y + 8, 620, y + 24], 200, 340, fill=(230, 248, 255), width=2)
    if place == "cave":
        dr.rectangle([0, 0, w, h], fill=(28, 26, 36))
        dr.polygon([(0, 0), (80, 180), (0, 360)], fill=(48, 44, 58))
        dr.polygon([(w, 0), (w - 100, 160), (w, 360)], fill=(40, 38, 52))
        dr.ellipse([250, 40, 390, 120], fill=(80, 70, 60))
    if place == "indoor":
        dr.rectangle([0, 0, w, h], fill=(214, 186, 146))
        dr.rectangle([0, 0, w, 40], fill=(120, 72, 48))
        for x in range(40, w, 90):
            dr.rectangle([x, 70, x + 36, 120], fill=(150, 200, 210))
            dr.rectangle([x + 16, 70, x + 20, 120], fill=(214, 186, 146))
        dr.rectangle([0, 230, w, h], fill=(186, 150, 104))
    if band == "night" and place != "indoor":
        dr.ellipse([500, 30, 548, 78], fill=(240, 236, 200))
        dr.ellipse([512, 26, 556, 70], fill=(12, 18, 48))
        for fx, fy in ((80, 80), (140, 120), (400, 90), (220, 60), (340, 140)):
            dr.ellipse([fx, fy, fx + 4, fy + 4], fill=(220, 255, 120))
    if band == "evening":
        dr.ellipse([40, 50, 110, 120], fill=(255, 220, 120))
    # nuages le jour
    if band == "day" and place not in ("cave", "indoor"):
        for x in (80, 300, 480):
            dr.ellipse([x, 40, x + 70, 70], fill=(255, 255, 255))
            dr.ellipse([x + 24, 30, x + 90, 68], fill=(255, 255, 255))
    return im


def main():
    for name, fn in CREATURES.items():
        save(fn(True), OUT / "creatures" / f"{name}-front.png")
        save(fn(False), OUT / "creatures" / f"{name}-back.png")
    for cast, fn in CASTS.items():
        for facing in ("down", "up", "left"):
            for step in (0, 1):
                person = fn(step, facing)
                art = person.art.im
                mask = person.mask.im
                if facing == "left":
                    save(art, OUT / "people" / f"{cast}-left-{step}.png")
                    save(mask, OUT / "people" / f"{cast}-left-mask.png")
                    save(flip(art), OUT / "people" / f"{cast}-right-{step}.png")
                    save(flip(mask), OUT / "people" / f"{cast}-right-mask.png")
                else:
                    save(art, OUT / "people" / f"{cast}-{facing}-{step}.png")
                    save(mask, OUT / "people" / f"{cast}-{facing}-mask.png")
    build_tiles()
    for place in ("grass", "town", "water", "cave", "indoor"):
        for band in ("day", "evening", "night"):
            save(battle_bg(place, band), OUT / "battle" / f"{place}-{band}.png")
    print("ok", OUT)


if __name__ == "__main__":
    main()
