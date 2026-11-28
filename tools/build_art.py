#!/usr/bin/env python3
"""Sprites pixel d'Ovalis. Toutes les créatures passent par normalize() — voir docs/STYLE-CREATURES.md."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
CANVAS = 96
CONTENT_H = 72
FEET_Y = 90
OUTLINE = (42, 16, 12, 255)
PERSON_H = 56


def darken(c, k=0.62):
    return tuple(max(0, int(v * k)) for v in c[:3]) + (255,)


def lighten(c, k=0.28):
    return tuple(min(255, int(v + (255 - v) * k)) for v in c[:3]) + (255,)


def tones(base):
    return {"shadow": darken(base), "base": tuple(base[:3]) + (255,), "light": lighten(base), "spec": lighten(base, 0.55)}


class Pix:
    def __init__(self, w=CANVAS, h=CANVAS):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        col = tuple(c[:3]) + (c[3] if len(c) > 3 else 255,)
        if col[3]:
            self.px[x, y] = col

    def ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.put(x, y, c)

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.put(xx, yy, c)

    def tri(self, pts, c):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]

        def side(a, b, p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

        for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
            for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
                p = (x + 0.5, y + 0.5)
                s = [side(pts[i], pts[(i + 1) % 3], p) for i in range(3)]
                if all(v >= 0 for v in s) or all(v <= 0 for v in s):
                    self.put(x, y, c)

    def eye(self, x, y, iris):
        self.ellipse(x, y, 4.2, 4.8, (255, 248, 240, 255))
        self.ellipse(x + 0.3, y + 0.4, 2.4, 2.7, tuple(iris[:3]) + (255,))
        self.ellipse(x + 0.5, y + 0.6, 1.3, 1.5, (22, 14, 12, 255))
        self.put(x - 1, y - 2, (255, 255, 255, 255))

    def blob(self, cx, cy, rx, ry, base):
        t = tones(base)
        self.ellipse(cx + 1, cy + 1, rx, ry, t["shadow"])
        self.ellipse(cx, cy, rx, ry, t["base"])
        self.ellipse(cx - rx * 0.28, cy - ry * 0.32, rx * 0.58, ry * 0.5, t["light"])
        if rx > 6:
            self.ellipse(cx - rx * 0.35, cy - ry * 0.42, max(1.4, rx * 0.2), max(1.2, ry * 0.16), t["spec"])


def outline(im):
    px = im.load()
    w, h = im.size
    add = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] < 128:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] >= 128:
                        add.append((x, y))
                        break
    for x, y in add:
        px[x, y] = OUTLINE
    return im


def harden(im):
    rgba = im.convert("RGBA")
    q = rgba.convert("RGB").quantize(colors=28, method=Image.Quantize.MEDIANCUT).convert("RGBA")
    src, dst = rgba.load(), q.load()
    w, h = q.size
    for y in range(h):
        for x in range(w):
            if src[x, y][3] < 40:
                dst[x, y] = (0, 0, 0, 0)
            else:
                r, g, b, _ = dst[x, y]
                dst[x, y] = (r, g, b, 255)
    return q


def normalize(im, content_h=CONTENT_H):
    im = im.convert("RGBA")
    bb = im.getbbox()
    if not bb:
        return Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    im = im.crop(bb)
    ratio = content_h / im.size[1]
    nw = max(1, int(round(im.size[0] * ratio)))
    im = harden(im.resize((nw, content_h), Image.Resampling.NEAREST))
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.paste(im, ((CANVAS - nw) // 2, max(0, FEET_Y - content_h)), im)
    return canvas


def flame(p, x, y, s=1):
    p.ellipse(x, y, 5 * s, 9 * s, (220, 70, 20, 255))
    p.ellipse(x, y - 3 * s, 3.5 * s, 6 * s, (255, 170, 40, 255))
    p.ellipse(x, y - 6 * s, 2 * s, 3 * s, (255, 236, 160, 255))


def solarix(back=False):
    p = Pix()
    p.blob(34, 62, 14, 16, (210, 60, 28))
    flame(p, 24, 46, 1.15)
    p.blob(50, 58, 20, 18, (220, 64, 32))
    p.ellipse(50, 64, 11, 8, (255, 186, 140, 255))
    p.ellipse(40, 74, 6, 4, (160, 48, 28, 255))
    p.ellipse(62, 74, 6, 4, (160, 48, 28, 255))
    p.put(39, 76, (255, 220, 190, 255))
    p.put(63, 76, (255, 220, 190, 255))
    if back:
        p.tri([(38, 46), (24, 10), (48, 40)], (196, 48, 28, 255))
        p.tri([(62, 46), (80, 8), (52, 40)], (196, 48, 28, 255))
        flame(p, 28, 14, 0.8)
        flame(p, 74, 12, 0.8)
        p.ellipse(48, 48, 8, 6, (255, 150, 90, 255))
    else:
        p.blob(48, 34, 16, 15, (220, 64, 32))
        p.tri([(34, 36), (22, 8), (44, 30)], (200, 52, 30, 255))
        p.tri([(62, 36), (76, 6), (54, 30)], (200, 52, 30, 255))
        p.tri([(32, 30), (26, 14), (40, 28)], (255, 176, 140, 255))
        p.tri([(64, 30), (70, 12), (56, 28)], (255, 176, 140, 255))
        flame(p, 26, 12, 0.7)
        flame(p, 72, 10, 0.75)
        p.ellipse(48, 30, 4, 5, (255, 196, 60, 255))
        p.ellipse(48, 28, 2, 3, (255, 236, 160, 255))
        p.eye(40, 34, (90, 40, 20))
        p.eye(56, 34, (90, 40, 20))
        p.ellipse(50, 42, 3, 2, (90, 30, 24, 255))
    return outline(p.im)


def nimbleu(back=False):
    p = Pix()
    gill = (36, 140, 200)
    p.blob(48, 60, 20, 16, (72, 200, 206))
    p.ellipse(48, 66, 10, 7, (210, 236, 240, 255))
    p.ellipse(48, 68, 5, 4, (255, 255, 255, 255))
    for dx, dy, rot in ((-14, 4, -0.4), (-16, 12, 0.2), (14, 4, 0.4), (16, 12, -0.2)):
        p.ellipse(48 + dx, 42 + dy, 8, 4, tones(gill)["base"])
        p.ellipse(48 + dx, 40 + dy, 4, 2, tones(gill)["light"])
    p.blob(48, 32, 14, 13, (80, 206, 214))
    p.ellipse(48, 20, 7, 10, tones(gill)["base"])
    p.ellipse(46, 16, 3, 5, tones(gill)["light"])
    p.ellipse(36, 74, 5, 4, (40, 120, 140, 255))
    p.ellipse(60, 74, 5, 4, (40, 120, 140, 255))
    p.ellipse(22, 64, 8, 5, (56, 170, 190, 255))
    if not back:
        p.eye(42, 32, (20, 70, 140))
        p.eye(56, 32, (20, 70, 140))
        p.ellipse(50, 40, 3, 1, (40, 90, 110, 255))
    return outline(p.im)


def verdelin(back=False):
    p = Pix()
    leaf = (46, 130, 52)
    p.blob(48, 62, 22, 16, (110, 186, 70))
    p.ellipse(48, 66, 12, 8, (210, 230, 150, 255))
    spines = [(-10, -8), (0, -12), (10, -8), (-16, 0), (16, 0), (-8, 4), (8, 4), (0, 2), (-4, -4), (4, -2)]
    for i, (dx, dy) in enumerate(spines):
        col = tones(leaf)["base"] if i % 2 == 0 else tones(leaf)["light"]
        p.tri([(48 + dx, 40 + dy - 8), (48 + dx - 5, 50 + dy), (48 + dx + 5, 50 + dy)], col)
    p.ellipse(48, 18, 5, 7, (230, 120, 156, 255))
    p.ellipse(48, 16, 3, 4, (255, 180, 200, 255))
    p.ellipse(34, 36, 4, 5, (90, 160, 60, 255))
    p.ellipse(62, 36, 4, 5, (90, 160, 60, 255))
    p.ellipse(36, 76, 5, 4, (70, 120, 48, 255))
    p.ellipse(60, 76, 5, 4, (70, 120, 48, 255))
    if not back:
        p.eye(42, 46, (40, 70, 30))
        p.eye(56, 46, (40, 70, 30))
        p.ellipse(49, 52, 3, 2, (80, 50, 40, 255))
    return outline(p.im)


def quadruped(base, belly, accent, back, face):
    p = Pix()
    t = tones(base)
    p.blob(48, 60, 24, 18, base)
    p.ellipse(48, 64, 13, 9, tones(belly)["base"])
    p.ellipse(36, 76, 6, 4, t["shadow"])
    p.ellipse(60, 76, 6, 4, t["shadow"])
    p.blob(48, 36, 15, 14, base)
    p.ellipse(32, 26, 5, 6, t["base"])
    p.ellipse(64, 26, 5, 6, t["base"])
    p.ellipse(32, 28, 2, 3, tones(belly)["light"])
    p.ellipse(64, 28, 2, 3, tones(belly)["light"])
    face(p, t, accent, back)
    return outline(p.im)


def grounin(back=False):
    def face(p, t, accent, back):
        p.ellipse(56, 40, 7, 5, (244, 200, 176, 255))
        p.put(54, 40, (110, 60, 48, 255))
        p.put(58, 40, (110, 60, 48, 255))
        p.ellipse(24, 64, 5, 3, t["shadow"])
        if not back:
            p.eye(40, 34, (70, 42, 30))
            p.eye(52, 34, (70, 42, 30))
    return quadruped((196, 124, 80), (244, 214, 186), (255, 250, 245), back, face)


def mouettine(back=False):
    p = Pix()
    wing = tones((90, 154, 200))
    p.ellipse(26, 50, 13, 7, wing["base"])
    p.ellipse(22, 48, 5, 3, wing["light"])
    p.ellipse(70, 50, 13, 7, wing["base"])
    p.ellipse(74, 48, 5, 3, wing["light"])
    p.blob(48, 58, 16, 15, (240, 246, 250))
    p.ellipse(48, 62, 8, 6, (255, 255, 255, 255))
    p.blob(48, 34, 12, 11, (240, 246, 250))
    p.ellipse(48, 20, 3, 6, (250, 200, 70, 255))
    if not back:
        p.tri([(46, 36), (66, 40), (48, 44)], (240, 186, 50, 255))
        p.eye(42, 32, (36, 70, 130))
        p.eye(55, 32, (36, 70, 130))
    p.ellipse(40, 76, 4, 3, (230, 150, 40, 255))
    p.ellipse(56, 76, 4, 3, (230, 150, 40, 255))
    return outline(p.im)


def taupion(back=False):
    p = Pix()
    t = tones((146, 100, 66))
    p.blob(48, 58, 22, 18, (146, 100, 66))
    p.ellipse(48, 64, 12, 8, (214, 176, 140, 255))
    p.ellipse(24, 66, 11, 6, t["shadow"])
    p.ellipse(72, 66, 11, 6, t["shadow"])
    for x in (18, 22, 26, 70, 74, 78):
        p.put(x, 62, (70, 46, 32, 255))
    p.blob(48, 36, 15, 13, (146, 100, 66))
    p.ellipse(34, 24, 4, 3, t["shadow"])
    p.ellipse(62, 24, 4, 3, t["shadow"])
    if not back:
        p.ellipse(58, 40, 6, 4, (236, 140, 150, 255))
        p.eye(40, 34, (50, 30, 20))
        p.eye(50, 34, (50, 30, 20))
    p.ellipse(36, 76, 6, 4, (90, 60, 40, 255))
    p.ellipse(60, 76, 6, 4, (90, 60, 40, 255))
    return outline(p.im)


def lampyrin(back=False):
    p = Pix()
    body = tones((64, 112, 30))
    shell = tones((190, 210, 56))
    p.blob(48, 60, 22, 15, (64, 112, 30))
    p.ellipse(48, 52, 16, 11, shell["base"])
    p.ellipse(44, 48, 7, 5, (255, 240, 140, 255))
    p.ellipse(40, 46, 3, 2, (255, 255, 220, 255))
    p.rect(47, 46, 2, 12, (36, 64, 18, 255))
    p.blob(48, 34, 10, 9, (64, 112, 30))
    if not back:
        p.eye(43, 33, (24, 40, 16))
        p.eye(54, 33, (24, 40, 16))
    p.put(36, 22, body["shadow"])
    p.put(34, 18, shell["spec"])
    p.put(60, 22, body["shadow"])
    p.put(62, 18, shell["spec"])
    for x in (30, 40, 48, 56, 66):
        p.ellipse(x, 74, 3, 2, body["shadow"])
    return outline(p.im)


def petaline(back=False):
    p = Pix()
    import math
    stem = tones((52, 138, 70))
    pet = tones((236, 150, 182))
    p.ellipse(48, 66, 7, 12, stem["base"])
    p.ellipse(34, 62, 9, 4, stem["base"])
    p.ellipse(62, 62, 9, 4, stem["light"])
    p.ellipse(38, 78, 5, 3, stem["shadow"])
    p.ellipse(58, 78, 5, 3, stem["shadow"])
    for i in range(6):
        ang = i * math.pi / 3 - math.pi / 2
        p.ellipse(48 + math.cos(ang) * 12, 36 + math.sin(ang) * 11, 8, 9, pet["base"] if i % 2 == 0 else pet["light"])
    p.ellipse(48, 36, 8, 8, (255, 230, 210, 255))
    if not back:
        p.eye(44, 35, (130, 50, 80))
        p.eye(53, 35, (130, 50, 80))
    return outline(p.im)


def rocadon(back=False):
    p = Pix()
    p.blob(48, 64, 22, 12, (120, 122, 132))
    p.blob(48, 48, 18, 14, (156, 158, 168))
    p.ellipse(40, 44, 7, 5, (190, 192, 200, 255))
    p.tri([(58, 26), (70, 46), (50, 42)], (96, 206, 210, 255))
    p.tri([(60, 30), (66, 42), (54, 40)], (200, 240, 242, 255))
    if not back:
        p.eye(42, 48, (50, 54, 72))
        p.eye(55, 48, (50, 54, 72))
        p.ellipse(49, 55, 3, 2, (70, 66, 74, 255))
    for x, y in ((44, 42), (45, 44), (46, 46)):
        p.put(x, y, (70, 72, 84, 255))
    p.ellipse(34, 76, 6, 4, (90, 92, 102, 255))
    p.ellipse(62, 76, 6, 4, (90, 92, 102, 255))
    return outline(p.im)


def nebulette(back=False):
    p = Pix()
    g = tones((190, 166, 224))
    p.ellipse(34, 74, 8, 5, (190, 166, 224, 150))
    p.ellipse(48, 78, 7, 4, (190, 166, 224, 110))
    p.ellipse(62, 74, 8, 5, (190, 166, 224, 150))
    p.blob(48, 50, 18, 20, (190, 166, 224))
    p.tri([(34, 38), (26, 14), (44, 32)], g["base"])
    p.tri([(62, 38), (72, 14), (52, 32)], g["base"])
    p.tri([(32, 34), (28, 18), (40, 32)], (236, 220, 250, 255))
    if not back:
        p.eye(41, 48, (110, 70, 170))
        p.eye(56, 48, (110, 70, 170))
    p.ellipse(26, 58, 7, 3, g["shadow"])
    return outline(p.im)


def piquorin(back=False):
    p = Pix()
    sp = tones((150, 210, 72))
    p.blob(32, 58, 12, 12, (96, 64, 176))
    p.blob(50, 54, 14, 14, (124, 86, 206))
    p.blob(66, 58, 11, 11, (168, 130, 220))
    p.ellipse(52, 58, 7, 5, (220, 200, 240, 255))
    for cx, cy in ((28, 46), (40, 40), (52, 38), (64, 44), (36, 52), (58, 50)):
        p.tri([(cx, cy - 8), (cx - 4, cy), (cx + 4, cy)], sp["base"])
        p.put(cx, cy - 5, sp["spec"])
    if not back:
        p.eye(58, 54, (48, 24, 70))
        p.eye(68, 56, (48, 24, 70))
    return outline(p.im)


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


def eye_spots(im):
    px = im.load()
    w, h = im.size
    dark = [(x, y) for y in range(10, int(h * 0.7)) for x in range(w) if px[x, y][3] > 200 and sum(px[x, y][:3]) < 200 and px[x, y][2] < 80]
    if len(dark) < 6:
        return [[40, 40], [56, 40]]
    mid = (min(p[0] for p in dark) + max(p[0] for p in dark)) / 2
    def cen(pts):
        return [sum(p[0] for p in pts) // len(pts), sum(p[1] for p in pts) // len(pts)] if pts else [48, 40]
    return [cen([p for p in dark if p[0] <= mid]), cen([p for p in dark if p[0] > mid])]


def make_creatures():
    dest = OUT / "creatures"
    dest.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, fn in CREATURES.items():
        front, back = normalize(fn(False)), normalize(fn(True))
        front.save(dest / f"{name}-front.png")
        back.save(dest / f"{name}-back.png")
        meta[name] = {"eyes": eye_spots(front)}
    js = ROOT / "js" / "render" / "sprite-meta.js"
    js.write_text("/** Généré par tools/build_art.py */\nexport const SPRITE_META = " + json.dumps(meta) + ";\n", encoding="utf-8")


def paint_person(kind, view):
    colors = {
        "hero": dict(hair=(26, 52, 120), skin=(232, 186, 148), cloth=(32, 156, 162), pants=(186, 154, 96), shoe=(36, 64, 140), extra=(50, 60, 80)),
        "heroine": dict(hair=(124, 72, 186), skin=(236, 198, 172), cloth=(255, 248, 242), pants=(214, 140, 64), shoe=(150, 90, 40), extra=(240, 190, 60)),
        "professor": dict(hair=(196, 200, 206), skin=(226, 186, 160), cloth=(96, 158, 112), pants=(92, 70, 110), shoe=(90, 60, 46), extra=(70, 78, 96)),
        "rival": dict(hair=(236, 236, 242), skin=(214, 170, 142), cloth=(22, 22, 28), pants=(22, 22, 28), shoe=(70, 36, 120), extra=(120, 64, 170)),
    }[kind]
    p = Pix(40, 64)
    c = {k: (tuple(v) + (255,)) for k, v in colors.items()}
    ht, ct = tones(colors["hair"]), tones(colors["cloth"])
    if view == "down":
        p.ellipse(20, 16, 9, 9, c["skin"])
        p.ellipse(20, 12, 10, 8, ht["base"])
        p.ellipse(16, 10, 4, 3, ht["light"])
        p.rect(12, 26, 16, 16, ct["base"])
        p.rect(14, 28, 5, 8, ct["light"])
        p.rect(10, 30, 4, 10, ct["shadow"])
        p.rect(26, 30, 4, 10, ct["shadow"])
        p.rect(14, 42, 4, 12, c["pants"])
        p.rect(22, 42, 4, 12, tones(colors["pants"])["shadow"])
        p.rect(13, 54, 6, 4, c["shoe"])
        p.rect(22, 54, 6, 4, c["shoe"])
        p.eye(16, 16, (40, 80, 150))
        p.eye(24, 16, (40, 80, 150))
        if kind == "hero":
            p.ellipse(20, 16, 8, 3, c["extra"])
            p.rect(6, 32, 6, 8, (130, 86, 48, 255))
        if kind == "heroine":
            p.ellipse(20, 8, 8, 3, c["extra"])
            p.rect(28, 18, 3, 26, ht["base"])
            p.rect(12, 26, 16, 16, (255, 250, 246, 255))
            p.rect(12, 38, 16, 4, (230, 140, 60, 255))
        if kind == "professor":
            p.ellipse(20, 16, 9, 3, c["extra"])
            p.rect(10, 26, 20, 28, ct["base"])
            p.rect(18, 30, 4, 16, (120, 70, 90, 255))
            p.ellipse(20, 10, 11, 5, ht["light"])
        if kind == "rival":
            p.rect(11, 24, 18, 30, (18, 18, 24, 255))
            p.rect(14, 28, 12, 6, c["extra"])
            for i in range(5):
                p.put(14 + i, 6, (255, 255, 255, 255))
            p.ellipse(20, 16, 8, 3, (230, 230, 236, 255))
    elif view == "up":
        p.ellipse(20, 14, 9, 8, ht["base"])
        p.ellipse(16, 12, 4, 3, ht["light"])
        p.rect(12, 24, 16, 18, ct["base"])
        p.rect(14, 42, 4, 12, c["pants"])
        p.rect(22, 42, 4, 12, tones(colors["pants"])["shadow"])
        p.rect(13, 54, 6, 4, c["shoe"])
        p.rect(22, 54, 6, 4, c["shoe"])
        if kind == "hero":
            p.rect(8, 30, 6, 8, (130, 86, 48, 255))
        if kind == "heroine":
            p.rect(28, 16, 3, 28, ht["shadow"])
            p.ellipse(20, 8, 8, 3, c["extra"])
        if kind == "professor":
            p.rect(10, 24, 20, 28, ct["base"])
        if kind == "rival":
            p.rect(11, 22, 18, 32, (16, 16, 22, 255))
            p.rect(15, 28, 10, 5, c["extra"])
    else:
        p.ellipse(24, 16, 7, 8, c["skin"])
        p.ellipse(18, 13, 9, 8, ht["base"])
        p.ellipse(16, 11, 4, 3, ht["light"])
        p.rect(16, 26, 12, 14, ct["base"])
        p.rect(14, 32, 4, 8, ct["shadow"])
        p.rect(20, 40, 4, 14, c["pants"])
        p.rect(18, 54, 7, 4, c["shoe"])
        p.ellipse(28, 16, 2, 2, (255, 255, 255, 255))
        p.put(29, 16, (30, 50, 90, 255))
        if kind == "hero":
            p.ellipse(26, 16, 6, 2, c["extra"])
            p.rect(10, 32, 6, 8, (130, 86, 48, 255))
        if kind == "heroine":
            p.ellipse(18, 8, 7, 3, c["extra"])
            p.rect(12, 18, 3, 24, ht["base"])
        if kind == "professor":
            p.ellipse(27, 16, 5, 2, c["extra"])
            p.rect(14, 26, 16, 24, ct["base"])
        if kind == "rival":
            p.rect(16, 24, 14, 28, (16, 16, 22, 255))
            p.rect(18, 28, 8, 5, c["extra"])
            for i in range(4):
                p.put(14 + i, 8, (255, 255, 255, 255))
    im = outline(p.im)
    bb = im.getbbox()
    im = im.crop(bb)
    ratio = PERSON_H / im.size[1]
    nw = max(1, int(round(im.size[0] * ratio)))
    return im.resize((nw, PERSON_H), Image.Resampling.NEAREST)


def walk_frame(im):
    im = im.copy()
    px = im.load()
    w, h = im.size
    top = int(h * 0.72)
    snap = {(x, y): px[x, y] for y in range(top, h) for x in range(w)}
    for y in range(top, h):
        for x in range(w):
            px[x, y] = (0, 0, 0, 0)
    for (x, y), col in snap.items():
        nx = x + (1 if x < w / 2 else -1)
        if 0 <= nx < w and col[3]:
            px[nx, y] = col
    return im


def mask_of(im):
    im = im.convert("RGBA")
    m = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sp, mp = im.load(), m.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a < 128:
                continue
            if r < 60 and g < 40 and b < 40:
                continue
            hair = skin = eye = cloth = 0
            if y < h * 0.42 and (b > r + 10 or (r > 180 and g > 180 and b > 180) or (b > 90 and r > 70 and r < 160 and y < h * 0.36)):
                hair = 255
            elif r > 170 and g > 120 and b > 90 and r + 15 >= g and y < h * 0.5:
                skin = 255
            elif y < h * 0.48 and b > 70 and r < 90 and g < 140:
                eye = 255
            elif y > h * 0.32:
                cloth = 255
            mp[x, y] = (hair, skin, eye, cloth)
    return m


def make_people():
    dest = OUT / "people"
    dest.mkdir(parents=True, exist_ok=True)
    for kind in ("hero", "heroine", "professor", "rival"):
        views = {
            "down": paint_person(kind, "down"),
            "up": paint_person(kind, "up"),
            "left": paint_person(kind, "side"),
        }
        views["right"] = views["left"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        for dire, im in views.items():
            im.save(dest / f"{kind}-{dire}-0.png")
            walk_frame(im).save(dest / f"{kind}-{dire}-1.png")
            mask_of(im).save(dest / f"{kind}-{dire}-mask.png")


def make_tiles():
    dest = OUT / "tiles"
    dest.mkdir(parents=True, exist_ok=True)
    names = []

    def T(fn):
        p = Pix(16, 16)
        fn(p)
        names.append(p.im)

    def grass(p, alt=0):
        p.rect(0, 0, 16, 16, (96, 170, 66, 255) if alt == 0 else (78, 154, 54, 255))
        p.put(2, 3, (140, 200, 90, 255))
        p.put(3, 3, (140, 200, 90, 255))
        p.put(11, 9, (50, 110, 40, 255))
        p.put(7, 12, (120, 180, 70, 255))

    T(lambda p: grass(p, 0))
    T(lambda p: grass(p, 1))
    def flowers(p):
        grass(p, 0)
        for x, y, c in ((2, 4, (240, 110, 150)), (7, 8, (255, 220, 80)), (12, 3, (255, 255, 255)), (5, 12, (170, 130, 230))):
            p.put(x, y, c + (255,))
            p.put(x, y + 1, (40, 120, 48, 255))
    T(flowers)
    def path(p):
        p.rect(0, 0, 16, 16, (198, 176, 138, 255))
        p.rect(1, 2, 6, 4, (168, 146, 110, 255))
        p.rect(8, 9, 6, 4, (154, 132, 98, 255))
        p.put(2, 3, (226, 210, 180, 255))
        p.put(10, 10, (226, 210, 180, 255))
    T(path)
    def tall(p):
        p.rect(0, 0, 16, 16, (48, 118, 46, 255))
        for i in range(5):
            p.rect(1 + i * 3, 1, 1, 14, (24, 86, 34, 255))
            p.put(1 + i * 3, 1, (160, 210, 80, 255))
    T(tall)
    def water(p):
        p.rect(0, 0, 16, 16, (46, 128, 198, 255))
        p.rect(1, 5, 8, 1, (186, 224, 246, 255))
        p.rect(6, 11, 8, 1, (20, 86, 156, 255))
    T(water)
    def tree(p):
        p.rect(7, 10, 3, 6, (112, 74, 42, 255))
        p.ellipse(8, 7, 7, 6, (34, 112, 48, 255))
        p.ellipse(6, 6, 3, 2, (78, 156, 70, 255))
    T(tree)
    def roof(color):
        def draw(p, color=color):
            t = tones(color)
            p.rect(0, 3, 16, 13, t["base"])
            for x in range(0, 16, 4):
                p.rect(x, 3, 1, 13, t["shadow"])
            p.rect(0, 2, 16, 2, t["light"])
        return draw
    T(roof((196, 64, 52)))
    T(roof((52, 96, 186)))
    def wall(p):
        p.rect(0, 0, 16, 16, (214, 198, 168, 255))
        p.rect(2, 3, 5, 4, (120, 176, 210, 255))
        p.rect(9, 3, 5, 4, (120, 176, 210, 255))
        p.rect(0, 14, 16, 2, (150, 120, 86, 255))
        p.put(3, 4, (230, 246, 255, 255))
    T(wall)
    def door(color):
        def draw(p, color=color):
            p.rect(0, 0, 16, 16, (190, 172, 136, 255))
            p.rect(3, 2, 10, 14, color + (255,))
            p.rect(4, 3, 8, 5, darken(color, 0.7))
            p.put(11, 9, (230, 200, 90, 255))
        return draw
    T(door((122, 74, 42)))
    T(door((48, 82, 156)))
    def floor(a):
        def draw(p, a=a):
            p.rect(0, 0, 16, 16, (214, 190, 146, 255) if a == 0 else (196, 172, 128, 255))
            p.rect(0, 0, 16, 1, (150, 120, 86, 255))
        return draw
    T(floor(0))
    T(floor(1))
    def counter(p):
        p.rect(0, 0, 16, 16, (156, 112, 70, 255))
        p.rect(0, 0, 16, 4, (110, 74, 44, 255))
    T(counter)
    def sign(p):
        grass(p)
        p.rect(7, 8, 2, 8, (110, 72, 40, 255))
        p.rect(2, 3, 12, 6, (240, 228, 196, 255))
        p.rect(2, 3, 12, 1, (70, 50, 32, 255))
    T(sign)
    def pc(p):
        floor(0)(p)
        p.rect(2, 4, 12, 8, (36, 48, 74, 255))
        p.rect(3, 5, 10, 4, (120, 210, 230, 255))
    T(pc)
    def bed(p):
        floor(0)(p)
        p.rect(1, 5, 14, 9, (230, 170, 190, 255))
        p.rect(2, 6, 6, 4, (255, 255, 255, 255))
    T(bed)
    def fountain(p):
        grass(p, 1)
        p.ellipse(8, 11, 7, 4, (160, 162, 170, 255))
        p.ellipse(8, 10, 5, 3, (90, 170, 214, 255))
        p.rect(7, 4, 2, 6, (190, 192, 198, 255))
        p.put(8, 3, (210, 236, 250, 255))
    T(fountain)
    sheet = Image.new("RGBA", (16 * len(names), 16), (0, 0, 0, 0))
    for i, im in enumerate(names):
        sheet.paste(im, (i * 16, 0))
    dest = OUT / "tiles"
    dest.mkdir(parents=True, exist_ok=True)
    sheet.save(dest / "tileset.png")


def sky(y, h, top, mid, bot):
    t = y / max(1, h - 1)
    a, b = (top, mid) if t < 0.45 else (mid, bot)
    k = t / 0.45 if t < 0.45 else (t - 0.45) / 0.55
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (255,)


def make_backgrounds():
    dest = OUT / "battle"
    dest.mkdir(parents=True, exist_ok=True)
    W, H = 320, 150
    skies = {
        "day": ((128, 198, 236), (190, 224, 168), (126, 178, 82)),
        "evening": ((64, 64, 130), (240, 120, 56), (96, 52, 40)),
        "night": ((14, 22, 54), (26, 38, 82), (16, 32, 44)),
    }
    for place in ("grass", "town", "water", "cave", "indoor"):
        for band in ("day", "evening", "night"):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            px = im.load()
            p = Pix(W, H)
            p.im, p.px = im, px
            if place == "cave":
                for y in range(H):
                    for x in range(W):
                        px[x, y] = (32, 30, 40, 255)
                p.ellipse(40, 18, 36, 16, (16, 14, 22, 255))
                p.ellipse(250, 14, 48, 18, (16, 14, 22, 255))
            elif place == "indoor":
                for y in range(H):
                    for x in range(W):
                        px[x, y] = (214, 198, 164, 255) if ((x // 16 + y // 16) % 2 == 0) else (196, 178, 146, 255)
            else:
                top, mid, bot = skies[band]
                for y in range(H):
                    c = sky(y, H, top, mid, bot)
                    for x in range(W):
                        px[x, y] = c
                if band == "day":
                    p.ellipse(220, 34, 14, 14, (255, 236, 150, 255))
                elif band == "evening":
                    p.ellipse(64, 46, 16, 16, (255, 190, 80, 255))
                else:
                    p.ellipse(240, 26, 8, 8, (230, 236, 255, 255))
                mcol = (96, 124, 164, 255) if band == "day" else ((130, 74, 96, 255) if band == "evening" else (28, 34, 64, 255))
                p.tri([(0, 78), (48, 42), (110, 78)], mcol)
                p.tri([(80, 78), (160, 30), (240, 78)], darken(mcol, 0.85))
                p.tri([(200, 78), (270, 46), (340, 78)], mcol)
                tree = (36, 112, 52, 255) if band != "night" else (16, 42, 28, 255)
                for x in (12, 48, 250, 292):
                    p.rect(x + 8, 70, 4, 18, (96, 64, 40, 255))
                    p.ellipse(x + 10, 62, 16, 14, tree)
                    p.ellipse(x + 6, 58, 6, 5, lighten(tree, 0.25))
            ground = {
                "day": (90, 162, 66, 255),
                "evening": (74, 116, 50, 255),
                "night": (28, 52, 34, 255),
            }[band]
            if place == "water":
                ground = (48, 120, 96, 255)
            if place == "cave":
                ground = (62, 58, 68, 255)
            if place == "indoor":
                ground = (176, 150, 112, 255)
            p.rect(0, 84, W, H - 84, ground)
            if place != "indoor":
                for x in range(0, W, 6):
                    p.put(x, 96 + (x % 5), lighten(ground, 0.2))
            dirt = (112, 78, 48, 255) if band != "night" else (48, 36, 30, 255)
            p.ellipse(78, 120, 64, 16, dirt)
            p.ellipse(78, 116, 58, 12, lighten(ground, 0.06))
            p.ellipse(242, 102, 58, 16, dirt)
            p.ellipse(242, 98, 52, 12, lighten(ground, 0.08))
            if place == "water":
                p.rect(0, 128, W, 22, (36, 110, 180, 255))
                p.rect(20, 134, 36, 2, (180, 220, 245, 255))
            if band == "night" and place != "indoor":
                for x, y in ((24, 36), (110, 22), (180, 48), (300, 30), (150, 70)):
                    p.put(x, y, (230, 255, 140, 255))
            im.save(dest / f"{place}-{band}.png")


def main():
    make_creatures()
    make_people()
    make_tiles()
    make_backgrounds()
    print("ok", OUT)


if __name__ == "__main__":
    main()
