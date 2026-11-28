#!/usr/bin/env python3
"""Découpe les maquettes validées en sprites et en tuiles."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "art" / "reference"
OUT = ROOT / "assets"


def flood_nearwhite(im, thresh=236):
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    seen = np.zeros((h, w), dtype=bool)
    stack = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)]
    stack += [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    while stack:
        y, x = stack.pop()
        if y < 0 or x < 0 or y >= h or x >= w or seen[y, x]:
            continue
        p = a[y, x]
        if p[0] < thresh or p[1] < thresh or p[2] < thresh:
            continue
        seen[y, x] = True
        a[y, x, 3] = 0
        stack.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    # enlève le liseré blanc collé au fond
    for _ in range(2):
        trans = a[:, :, 3] == 0
        edge = trans.copy()
        edge[1:] |= trans[:-1]
        edge[:-1] |= trans[1:]
        edge[:, 1:] |= trans[:, :-1]
        edge[:, :-1] |= trans[:, 1:]
        bright = (a[:, :, 0] > 228) & (a[:, :, 1] > 228) & (a[:, :, 2] > 228)
        a[edge & bright & ~trans, 3] = 0
    return Image.fromarray(a)


def quantize(im, n=36):
    rgb = Image.new("RGB", im.size, (0, 0, 0))
    rgb.paste(im.convert("RGB"), mask=im.getchannel("A"))
    q = rgb.quantize(colors=n, method=Image.Quantize.MEDIANCUT).convert("RGBA")
    alpha = np.array(im.getchannel("A"))
    arr = np.array(q)
    arr[:, :, 3] = np.where(alpha > 100, 255, 0).astype(np.uint8)
    return Image.fromarray(arr)


def trim(im):
    a = np.array(im)
    ys, xs = np.where(a[:, :, 3] > 0)
    if len(xs) == 0:
        return im
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def fit(im, size=96, margin=3):
    im = trim(im)
    room = size - margin * 2
    scale = min(room / im.width, room / im.height)
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.Resampling.BOX)
    im = quantize(im, 40)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(im, ((size - nw) // 2, size - nh - margin), im)
    return canvas


def to_height(im, height):
    im = trim(im)
    scale = height / im.height
    nw = max(1, int(round(im.width * scale)))
    im = im.resize((nw, height), Image.Resampling.BOX)
    return quantize(im, 32)


def walk_shift(im, dx):
    a = np.array(im)
    y = int(a.shape[0] * 0.68)
    a[y:] = np.roll(a[y:], dx, axis=1)
    return Image.fromarray(a)


def make_back(im):
    """Cache le visage avec la couleur des cheveux, à partir du sprite validé."""
    a = np.array(im).copy()
    h, w = a.shape[:2]
    opaque = a[:, :, 3] > 0
    rgb = a[:, :, :3].astype(int)
    # cheveux : pixels foncés ou très clairs dans le haut (blanc du rival, bleu du héros)
    top = np.zeros_like(opaque)
    top[: int(h * 0.42), :] = True
    hair_zone = opaque & top
    if hair_zone.any():
        hair = np.median(rgb[hair_zone], axis=0).astype(int)
    else:
        hair = np.array([40, 40, 80])
    # peau
    skin = (
        (rgb[:, :, 0] > 170)
        & (rgb[:, :, 1] > 120)
        & (rgb[:, :, 1] < 210)
        & (rgb[:, :, 2] < 180)
        & (rgb[:, :, 0] > rgb[:, :, 2] + 30)
    )
    face = skin & (np.arange(h)[:, None] < h * 0.55)
    # yeux : pixels très sombres ou très blancs au milieu du visage
    dark = rgb.sum(2) < 180
    white = (rgb[:, :, 0] > 220) & (rgb[:, :, 1] > 220) & (rgb[:, :, 2] > 210)
    face = face | ((dark | white) & (np.arange(h)[:, None] < h * 0.48) & (np.arange(h)[:, None] > h * 0.12))
    a[face, 0] = hair[0]
    a[face, 1] = hair[1]
    a[face, 2] = hair[2]
    a[face, 3] = 255
    return Image.fromarray(a)


def sample_mask(im, hair_fn, skin_fn):
    a = np.array(im)
    rgb = a[:, :, :3].astype(int)
    opaque = a[:, :, 3] > 0
    mask = np.zeros_like(a)
    mask[opaque & hair_fn(rgb), 0] = 255
    mask[opaque & skin_fn(rgb), 1] = 255
    # yeux : petits pixels bleus ou très sombres dans le haut, non cheveux
    eye = opaque & (np.arange(a.shape[0])[:, None] < a.shape[0] * 0.45)
    eye = eye & ~hair_fn(rgb) & ~skin_fn(rgb)
    eye = eye & (rgb.sum(2) < 220)
    mask[eye, 2] = 255
    return Image.fromarray(mask)


def hair_hero(rgb):
    return (rgb[:, :, 2] > 70) & (rgb[:, :, 2] > rgb[:, :, 0] + 15) & (rgb[:, :, 0] < 120)


def hair_heroine(rgb):
    return (rgb[:, :, 2] > 90) & (rgb[:, :, 0] > 70) & (rgb[:, :, 0] < 190) & (rgb[:, :, 2] > rgb[:, :, 1])


def hair_prof(rgb):
    s = rgb.sum(2)
    return (s > 420) & (np.abs(rgb[:, :, 0] - rgb[:, :, 1]) < 25) & (rgb[:, :, 0] > 140) & (rgb[:, :, 0] < 230)


def hair_rival(rgb):
    return (rgb[:, :, 0] > 200) & (rgb[:, :, 1] > 200) & (rgb[:, :, 2] > 200)


def skin_fn(rgb):
    return (rgb[:, :, 0] > 175) & (rgb[:, :, 1] > 120) & (rgb[:, :, 1] < 215) & (rgb[:, :, 2] < 190) & (rgb[:, :, 0] > rgb[:, :, 2] + 25)


def starter_front(box):
    im = Image.open(REF / "starters.jpg").convert("RGB").crop(box)
    return fit(flood_nearwhite(im), 96, 2)


def largest_blob(mask):
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    best = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            stack = [(y, x)]
            seen[y, x] = True
            cells = []
            while stack:
                cy, cx = stack.pop()
                cells.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(cells) > len(best):
                best = cells
    out = np.zeros_like(mask, dtype=bool)
    for y, x in best:
        out[y, x] = True
    return out


def solarix_back():
    src = np.array(Image.open(REF / "maquette-combat-final.jpg").convert("RGB"))
    y0, y1, x0, x1 = 248, 452, 90, 670
    crop = src[y0:y1, x0:x1]
    r, g, b = [crop[:, :, i].astype(int) for i in range(3)]
    red = (r > 150) & (r > g + 12) & (b < 145)
    blob = largest_blob(red)
    near = blob.copy()
    for _ in range(10):
        m = near.copy()
        near[1:] |= m[:-1]
        near[:-1] |= m[1:]
        near[:, 1:] |= m[:, :-1]
        near[:, :-1] |= m[:, 1:]
    warm = (r > 145) & (r + 10 > g) & (b < 160)
    keep = blob | (near & warm)
    # retire le filet de ciel au-dessus des oreilles
    keep[:18, int(keep.shape[1] * 0.45) :] = False
    ys, xs = np.where(keep)
    rgba = np.zeros(crop.shape[:2] + (4,), np.uint8)
    rgba[:, :, :3] = crop
    rgba[:, :, 3] = np.where(keep, 255, 0)
    return fit(Image.fromarray(rgba).crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)), 96, 2)


def derived_back(front_box, cover):
    """Dos fabriqué avec les pixels du sprite validé : on couvre le visage."""
    im = fit(flood_nearwhite(Image.open(REF / "starters.jpg").convert("RGB").crop(front_box)), 96, 2)
    a = np.array(im)
    cover(a)
    return Image.fromarray(a)


def cover_face_nimbleu(a):
    rgb = a[:, :, :3].astype(int)
    h = a.shape[0]
    # visage : zone centrale haute, pixels clairs du museau et yeux
    y = np.arange(h)[:, None]
    face_band = (y > h * 0.28) & (y < h * 0.62)
    x = np.arange(a.shape[1])[None, :]
    mid = (x > a.shape[1] * 0.32) & (x < a.shape[1] * 0.68)
    dark_or_eye = (rgb.sum(2) < 280) | ((rgb[:, :, 2] > 80) & (rgb[:, :, 0] < 120))
    light_face = (rgb[:, :, 0] > 140) & (rgb[:, :, 1] > 160) & (rgb[:, :, 2] > 150)
    cover = (a[:, :, 3] > 0) & face_band & mid & (dark_or_eye | light_face)
    # couleur du corps : turquoise médiane
    body = (a[:, :, 3] > 0) & (rgb[:, :, 1] > 120) & (rgb[:, :, 2] > 100) & (rgb[:, :, 0] < 140)
    if body.any():
        col = np.median(rgb[body], axis=0).astype(np.uint8)
    else:
        col = np.array([60, 180, 190], np.uint8)
    a[cover, 0] = col[0]
    a[cover, 1] = col[1]
    a[cover, 2] = col[2]


def cover_face_verdelin(a):
    rgb = a[:, :, :3].astype(int)
    h, w = a.shape[:2]
    y = np.arange(h)[:, None]
    x = np.arange(w)[None, :]
    # museau beige au centre
    beige = (rgb[:, :, 0] > 160) & (rgb[:, :, 1] > 120) & (rgb[:, :, 2] < 140) & (rgb[:, :, 0] > rgb[:, :, 2] + 30)
    eyes = (rgb.sum(2) < 250) & (y > h * 0.35) & (y < h * 0.7) & (x > w * 0.3) & (x < w * 0.7)
    cover = (a[:, :, 3] > 0) & (beige | eyes)
    leaf = (a[:, :, 3] > 0) & (rgb[:, :, 1] > rgb[:, :, 0] + 15) & (rgb[:, :, 1] > 80)
    col = np.median(rgb[leaf], axis=0).astype(np.uint8) if leaf.any() else np.array([70, 150, 60], np.uint8)
    a[cover, 0] = col[0]
    a[cover, 1] = col[1]
    a[cover, 2] = col[2]


def crop_tile(src, box):
    im = src.crop(box).resize((48, 48), Image.Resampling.BOX)
    return im.convert("RGB").quantize(colors=24, method=Image.Quantize.MEDIANCUT).convert("RGB")


def tree_sprite(src):
    # arbre du bord gauche, pas le bouton de menu en haut à droite
    im = src.crop((0, 0, 110, 210)).convert("RGBA")
    a = np.array(im)
    # retire le vert clair d'herbe par diffusion depuis les bords si le pixel est proche du coin
    corner = a[a.shape[0] - 2, 2, :3].astype(int)
    h, w = a.shape[:2]
    seen = np.zeros((h, w), bool)
    stack = [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)] + [(h - 1, x) for x in range(w)]
    while stack:
        y, x = stack.pop()
        if y < 0 or x < 0 or y >= h or x >= w or seen[y, x]:
            continue
        if np.abs(a[y, x, :3].astype(int) - corner).sum() > 90:
            continue
        seen[y, x] = True
        a[y, x, 3] = 0
        stack.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    im = Image.fromarray(a)
    im = trim(im)
    im.thumbnail((48, 78), Image.Resampling.BOX)
    return quantize(im, 24)


def battle_scene():
    im = Image.open(REF / "maquette-combat-final.jpg").convert("RGB")
    scene = im.crop((0, 130, 1280, 430))
    small = scene.resize((640, 150), Image.Resampling.BOX)
    arr = np.array(small)
    h, w = arr.shape[:2]
    clean = arr.copy()
    patch = arr[100:140, 250:330]

    def stamp(y0, y1, x0, x1):
        ph, pw = patch.shape[:2]
        for y in range(y0, min(y1, h)):
            for x in range(x0, min(x1, w)):
                clean[y, x] = patch[(y - y0) % ph, (x - x0) % pw]

    stamp(12, 150, 20, 330)
    stamp(0, 120, 420, 570)
    # toile 640x360 : ciel en haut, scène, herbe en bas
    scene_img = Image.fromarray(clean).resize((640, 340), Image.Resampling.NEAREST)
    canvas = Image.new("RGB", (640, 360), (120, 170, 70))
    canvas.paste(scene_img, (0, 0))
    return canvas


def inpaint(img, mask, rounds):
    a = np.pad(img.astype(np.float32), ((1, 1), (1, 1), (0, 0)), mode="edge")
    m = np.pad(mask, 1, constant_values=True)
    h, w = m.shape
    for _ in range(rounds):
        acc = np.zeros_like(a)
        weight = np.zeros((h, w), np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                ys = slice(1 + dy, h - 1 + dy)
                xs = slice(1 + dx, w - 1 + dx)
                known = ~m[ys, xs]
                acc[1:-1, 1:-1] += a[ys, xs] * known[..., None]
                weight[1:-1, 1:-1] += known
        take = m & (weight > 0)
        a[take] = acc[take] / weight[take, None]
        m[take] = False
        if not m[1:-1, 1:-1].any():
            break
    return np.clip(a[1:-1, 1:-1], 0, 255).astype(np.uint8)


def grade(im, mode):
    a = np.array(im).astype(np.float32)
    if mode == "day":
        a[:, :, 0] *= 0.82
        a[:, :, 2] = np.clip(a[:, :, 2] * 1.25 + 18, 0, 255)
        a[:, :, 1] = np.clip(a[:, :, 1] * 1.05, 0, 255)
    elif mode == "night":
        a *= 0.38
        a[:, :, 2] += 28
        a[:, :, 0] *= 0.8
        rng = np.random.default_rng(4)
        for _ in range(18):
            x = int(rng.integers(20, a.shape[1] - 4))
            y = int(rng.integers(30, 160))
            a[y : y + 2, x : x + 2] = (230, 255, 140)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def main():
    fronts = {
        "solarix": (71, 30, 430, 520),
        "nimbleu": (450, 30, 820, 520),
        "verdelin": (860, 30, 1240, 520),
    }
    for name, box in fronts.items():
        save(starter_front(box), OUT / "creatures" / f"{name}-front.png")
    save(solarix_back(), OUT / "creatures" / "solarix-back.png")
    save(derived_back(fronts["nimbleu"], cover_face_nimbleu), OUT / "creatures" / "nimbleu-back.png")
    save(derived_back(fronts["verdelin"], cover_face_verdelin), OUT / "creatures" / "verdelin-back.png")

    people = Image.open(REF / "personnages.jpg")
    casts = {
        "hero": ([(70, 80, 174, 311), (215, 80, 319, 311)], hair_hero),
        "heroine": ([(688, 80, 797, 311), (829, 80, 935, 311)], hair_heroine),
        "professor": ([(71, 409, 162, 665), (213, 409, 305, 665)], hair_prof),
        "rival": ([(679, 409, 778, 665), (824, 409, 920, 665)], hair_rival),
    }
    backs = {
        "heroine": (971, 80, 1072, 311),
    }
    for cast, (boxes, hair) in casts.items():
        front = to_height(flood_nearwhite(people.crop(boxes[0]).convert("RGB")), 48)
        front2 = to_height(flood_nearwhite(people.crop(boxes[1]).convert("RGB")), 48)
        if cast in backs:
            back = to_height(flood_nearwhite(people.crop(backs[cast]).convert("RGB")), 48)
        else:
            back = to_height(make_back(flood_nearwhite(people.crop(boxes[0]).convert("RGB"))), 48)
        frames = {
            "down": (front, walk_shift(front2, 2)),
            "up": (back, walk_shift(back, -2)),
            "left": (front, walk_shift(front, 2)),
        }
        for facing, (a, b) in frames.items():
            for step, im in ((0, a), (1, b)):
                save(im, OUT / "people" / f"{cast}-{facing}-{step}.png")
                save(sample_mask(im, hair, skin_fn), OUT / "people" / f"{cast}-{facing}-mask.png")
            if facing == "left":
                for step, im in ((0, a), (1, b)):
                    flipped = im.transpose(Image.FLIP_LEFT_RIGHT)
                    save(flipped, OUT / "people" / f"{cast}-right-{step}.png")
                    save(sample_mask(flipped, hair, skin_fn), OUT / "people" / f"{cast}-right-mask.png")

    town = Image.open(REF / "maquette-ville-A.jpg").convert("RGB")
    tiles = {
        0: (40, 200, 88, 248),
        1: (320, 140, 368, 188),
        2: (80, 185, 128, 233),
        3: (1020, 240, 1068, 288),
        4: (1088, 300, 1136, 348),
        5: (740, 280, 788, 328),
        7: (150, 40, 198, 88),
        8: (480, 28, 528, 76),
        9: (110, 120, 158, 168),
        10: (185, 140, 233, 188),
        11: (900, 130, 948, 178),
        12: (1020, 240, 1068, 288),
        13: (1020, 240, 1068, 288),
        14: (160, 245, 208, 293),
        15: (80, 185, 128, 233),
        16: (40, 200, 88, 248),
        17: (100, 160, 148, 208),
        18: (710, 200, 758, 248),
        19: (800, 300, 848, 348),
    }
    sheet = Image.new("RGBA", (48 * 20, 130), (0, 0, 0, 0))
    for idx, box in tiles.items():
        sheet.paste(crop_tile(town, box), (idx * 48, 0))
    tree = tree_sprite(town)
    sheet.paste(tree, (6 * 48, 48), tree)
    save(sheet, OUT / "tiles" / "tileset.png")

    base = battle_scene()
    for place in ("grass", "town", "water", "cave", "indoor"):
        for band in ("day", "evening", "night"):
            img = grade(base, "evening" if band == "evening" else band)
            if place == "town":
                img = grade(img, "day")
            elif place == "water":
                arr = np.array(img).astype(np.float32)
                arr[:, :, 2] = np.clip(arr[:, :, 2] + 30, 0, 255)
                arr[:, :, 1] = np.clip(arr[:, :, 1] + 10, 0, 255)
                img = Image.fromarray(arr.astype(np.uint8))
            elif place == "cave":
                arr = np.array(img).astype(np.float32) * 0.45
                img = Image.fromarray(arr.astype(np.uint8))
            elif place == "indoor":
                arr = np.array(img).astype(np.float32)
                arr[:, :, 0] = np.clip(arr[:, :, 0] * 0.9 + 30, 0, 255)
                arr[:, :, 1] = np.clip(arr[:, :, 1] * 0.85 + 20, 0, 255)
                img = Image.fromarray(arr.astype(np.uint8))
            save(img, OUT / "battle" / f"{place}-{band}.png")
    print("ok")


if __name__ == "__main__":
    main()
