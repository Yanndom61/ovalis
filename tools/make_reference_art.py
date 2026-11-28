#!/usr/bin/env python3
"""Découpe les maquettes validées et dessine un sol qui se répète sans couture."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "art" / "reference"
OUT = ROOT / "assets"

FRONTS = [
    "grounin", "piquorin", "lampyrin", "taupion",
    "mouettine", "petaline", "rocadon",
]
BACKS = [
    "solarix", "nimbleu", "verdelin", "grounin", "piquorin",
    "lampyrin", "taupion", "mouettine", "petaline", "rocadon",
]


def flood_nearwhite(im, thresh=242):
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
        if int(p[0]) < thresh or int(p[1]) < thresh or int(p[2]) < thresh:
            continue
        seen[y, x] = True
        a[y, x, 3] = 0
        stack.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    for _ in range(3):
        trans = a[:, :, 3] == 0
        edge = trans.copy()
        edge[1:] |= trans[:-1]
        edge[:-1] |= trans[1:]
        edge[:, 1:] |= trans[:, :-1]
        edge[:, :-1] |= trans[:, 1:]
        bright = (a[:, :, 0] > 230) & (a[:, :, 1] > 230) & (a[:, :, 2] > 230)
        a[edge & bright & ~trans, 3] = 0
    return Image.fromarray(a)


def quantize(im, n=40):
    rgb = Image.new("RGB", im.size, (0, 0, 0))
    rgb.paste(im.convert("RGB"), mask=im.getchannel("A"))
    q = rgb.quantize(colors=n, method=Image.Quantize.MEDIANCUT).convert("RGBA")
    alpha = np.array(im.getchannel("A"))
    arr = np.array(q)
    arr[:, :, 3] = np.where(alpha > 80, 255, 0).astype(np.uint8)
    return Image.fromarray(arr)


def trim(im, pad=0):
    a = np.array(im)
    ys, xs = np.where(a[:, :, 3] > 0)
    if len(xs) == 0:
        return im
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(im.width, int(xs.max()) + 1 + pad)
    y1 = min(im.height, int(ys.max()) + 1 + pad)
    return im.crop((x0, y0, x1, y1))


def fit_sprite(im, size=96):
    im = trim(flood_nearwhite(im))
    room = size - 4
    scale = min(room / im.width, room / im.height)
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.Resampling.NEAREST)
    im = quantize(im, 36)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(im, ((size - nw) // 2, size - nh - 2), im)
    return canvas


def blobs(path, thresh=245, min_px=400):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    mask = ~((a[:, :, 0] > thresh) & (a[:, :, 1] > thresh) & (a[:, :, 2] > thresh))
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    boxes = []
    for y in range(h):
        xs = np.where(mask[y] & ~seen[y])[0]
        for x in xs:
            if seen[y, x]:
                continue
            stack = [(y, int(x))]
            seen[y, x] = True
            minx = maxx = int(x)
            miny = maxy = y
            n = 0
            while stack:
                cy, cx = stack.pop()
                n += 1
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
                        minx = min(minx, nx)
                        maxx = max(maxx, nx)
                        miny = min(miny, ny)
                        maxy = max(maxy, ny)
            if n > min_px:
                boxes.append((minx, miny, maxx + 1, maxy + 1))
    boxes.sort(key=lambda b: (0 if b[1] < 330 else 1, b[0]))
    return im, boxes


def save_creatures():
    sheet, boxes = blobs(REF / "creatures-demo.jpg")
    if len(boxes) != 7:
        raise SystemExit(f"creatures-demo: {len(boxes)} formes, 7 attendues")
    for name, box in zip(FRONTS, boxes):
        fit_sprite(sheet.crop(box)).save(OUT / "creatures" / f"{name}-front.png")
    sheet, boxes = blobs(REF / "creatures-dos.jpg")
    if len(boxes) != 10:
        raise SystemExit(f"creatures-dos: {len(boxes)} formes, 10 attendues")
    for name, box in zip(BACKS, boxes):
        fit_sprite(sheet.crop(box)).save(OUT / "creatures" / f"{name}-back.png")
    sheet, boxes = blobs(REF / "fusions-demo.jpg")
    if len(boxes) != 2:
        raise SystemExit(f"fusions-demo: {len(boxes)} formes, 2 attendues")
    for name, box in zip(("solagrou", "solaline"), boxes):
        sprite = fit_sprite(sheet.crop(box))
        sprite.save(OUT / "creatures" / f"{name}-front.png")
        sprite.save(OUT / "creatures" / f"{name}-back.png")


def grade_battle():
    src = Image.open(REF / "fond-combat-soir.jpg").convert("RGB")
    src = src.resize((640, 360), Image.Resampling.NEAREST)
    base = np.array(src).astype(np.float32)
    h = base.shape[0]
    sky = np.linspace(1, 0, h).reshape(h, 1, 1)

    day = base.copy()
    day *= 1.08
    day[:, :, 0] *= 0.86
    day[:, :, 2] = np.clip(day[:, :, 2] + 48 * sky[:, :, 0], 0, 255)
    day[:, :, 1] = np.clip(day[:, :, 1] + 12 * sky[:, :, 0], 0, 255)

    night = base * 0.38
    night[:, :, 2] = np.clip(night[:, :, 2] + 28, 0, 255)
    night[:, :, 0] *= 0.85

    out = OUT / "battle"
    for old in out.glob("*.png"):
        old.unlink()
    Image.fromarray(np.clip(day, 0, 255).astype(np.uint8)).save(out / "field-day.png")
    src.save(out / "field-evening.png")
    Image.fromarray(np.clip(night, 0, 255).astype(np.uint8)).save(out / "field-night.png")


def is_open_ground(p):
    r, g, b = int(p[0]), int(p[1]), int(p[2])
    grass = g > r + 10 and g > b + 6 and g > 80 and r < 200
    path = r > 145 and g > 115 and b < 160 and r > b + 25 and abs(r - g) < 55
    return grass or path


def flood_ground(im):
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    seen = np.zeros((h, w), dtype=bool)
    stack = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)]
    stack += [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    while stack:
        y, x = stack.pop()
        if y < 0 or x < 0 or y >= h or x >= w or seen[y, x]:
            continue
        if not is_open_ground(a[y, x]):
            continue
        seen[y, x] = True
        a[y, x, 3] = 0
        stack.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    return Image.fromarray(a)


def cover_lab_sign(im):
    a = np.array(im.convert("RGB"))
    roof = a[36:52, 140:220]
    for y in range(56, 94):
        for x in range(90, 310):
            a[y, x] = roof[(y + x // 3) % roof.shape[0], x % roof.shape[1]]
    return Image.fromarray(a)


def largest_sprite(im):
    a = np.array(im)
    mask = a[:, :, 3] > 0
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    best = None
    best_n = 0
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
            if len(cells) > best_n:
                best_n = len(cells)
                best = cells
    out = np.zeros_like(a)
    if best:
        for y, x in best:
            out[y, x] = a[y, x]
    return Image.fromarray(out)


def clip_top_foliage(im):
    a = np.array(im)
    band = max(1, a.shape[0] // 7)
    top = a[:band]
    green = (top[:, :, 1] > top[:, :, 0] + 12) & (top[:, :, 3] > 0)
    top[green, 3] = 0
    a[:band] = top
    return Image.fromarray(a)


def prep_prop(im, width, keep_largest=False, clip_top=False):
    im = flood_ground(im)
    if keep_largest:
        im = largest_sprite(im)
    im = trim(im, 1)
    if clip_top:
        im = clip_top_foliage(im)
    height = max(1, int(round(im.height * (width / im.width))))
    im = im.resize((width, height), Image.Resampling.NEAREST)
    return quantize(im, 48)


def draw_tree():
    w, h = 48, 58
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    def blob(cx, cy, rx, ry, color):
        for y in range(h):
            for x in range(w):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    px[x, y] = color

    trunk = (118, 78, 42, 255)
    for y in range(40, 56):
        for x in range(21, 28):
            px[x, y] = trunk
    blob(24, 30, 21, 17, (24, 64, 22, 255))
    blob(24, 29, 19, 15, (42, 112, 36, 255))
    blob(18, 26, 10, 8, (62, 146, 46, 255))
    blob(30, 32, 8, 6, (96, 176, 58, 255))
    blob(22, 34, 7, 5, (54, 132, 40, 255))
    blob(14, 32, 5, 4, (130, 196, 78, 255))
    return im


def save_props():
    town = Image.open(REF / "maquette-ville-A.jpg").convert("RGB")
    dest = OUT / "props"
    dest.mkdir(exist_ok=True)
    red = prep_prop(town.crop((80, 18, 330, 210)), 192, clip_top=True)
    blue = prep_prop(town.crop((390, 12, 650, 210)), 192, clip_top=True)
    lab = prep_prop(cover_lab_sign(town.crop((670, 8, 1055, 220))), 320, clip_top=True)
    fountain = prep_prop(town.crop((700, 268, 880, 455)), 150, keep_largest=True)
    tree = draw_tree()
    planter = prep_prop(town.crop((108, 168, 188, 230)), 48, keep_largest=True)
    red.save(dest / "house-red.png")
    blue.save(dest / "house-blue.png")
    lab.save(dest / "house-lab.png")
    fountain.save(dest / "fountain.png")
    tree.save(dest / "tree.png")
    planter.save(dest / "planter.png")
    board = Image.new("RGBA", (640, 360), (40, 40, 40, 255))
    x = 8
    for im in (red, blue, lab, fountain, tree, planter):
        board.paste(im, (x, 20), im)
        x += im.width + 8
        if x > 600:
            break
    board.convert("RGB").save("/tmp/props-preview.jpg", quality=85)


PAL = {
    "G": (111, 186, 67, 255),
    "D": (78, 150, 48, 255),
    "L": (150, 214, 86, 255),
    "T": (62, 128, 40, 255),
    "H": (186, 214, 78, 255),
    "M": (186, 156, 108, 255),
    "S": (228, 206, 156, 255),
    "K": (206, 176, 128, 255),
    "W": (58, 150, 214, 255),
    "B": (110, 196, 232, 255),
    "N": (36, 112, 176, 255),
    "P": (214, 176, 118, 255),
    "F": (168, 124, 72, 255),
    "C": (232, 214, 186, 255),
    "A": (196, 176, 148, 255),
    "E": (120, 96, 72, 255),
    "R": (196, 64, 48, 255),
    "U": (92, 148, 214, 255),
    "Y": (244, 214, 86, 255),
    "I": (244, 160, 196, 255),
    "O": (250, 250, 250, 255),
    "Z": (72, 56, 40, 255),
    ".": (0, 0, 0, 0),
}


def tile_from(rows):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px[x, y] = PAL[ch]
    return img


def grass(specks):
    rows = [["G"] * 16 for _ in range(16)]
    for x, y, ch in specks:
        if 1 <= x <= 14 and 1 <= y <= 14:
            rows[y][x] = ch
    return tile_from(["".join(r) for r in rows])


def path_tile():
    cell = [
        "SSSKSSSM",
        "SKKSSSSM",
        "SSSSSKSM",
        "SKSSSSSM",
        "SSSKSSSM",
        "SSSSKKSM",
        "SKSSSSSM",
        "MMMMMMMM",
    ]
    rows = []
    for _ in range(2):
        for line in cell:
            rows.append(line + line)
    return tile_from(rows)


def tall_tile():
    rows = [["T"] * 16 for _ in range(16)]
    blades = [2, 5, 8, 11, 14]
    for x in blades:
        for y in range(1, 15):
            rows[y][x] = "H" if y % 3 == 0 else "D"
            if y < 14:
                rows[y][min(15, x + 1)] = "G"
    return tile_from(["".join(r) for r in rows])


def flower_tile():
    rows = [["G"] * 16 for _ in range(16)]
    specks = [(3, 4, "D"), (10, 11, "L"), (6, 8, "D"), (13, 5, "L")]
    blooms = [(4, 6, "I"), (5, 5, "O"), (11, 10, "Y"), (12, 9, "O"), (8, 12, "I")]
    for x, y, ch in specks + blooms:
        rows[y][x] = ch
        if ch in "IY":
            rows[y + 1][x] = "D"
    return tile_from(["".join(r) for r in rows])


def water_tile(shift):
    rows = [["W"] * 16 for _ in range(16)]
    for i, y in enumerate((3, 8, 13)):
        x0 = (2 + shift + i * 3) % 10
        for x in range(x0, x0 + 5):
            rows[y][x % 16] = "B"
        rows[y][(x0 + 5) % 16] = "N"
    return tile_from(["".join(r) for r in rows])


def floor_tile(knot):
    rows = []
    for y in range(16):
        if y % 4 == 3:
            rows.append("F" * 16)
        elif y % 4 == 0:
            rows.append("S" * 16)
        else:
            row = ["P"] * 16
            if knot and y == 6:
                row[8] = "F"
                row[9] = "K"
            rows.append("".join(row))
    return tile_from(rows)


def wall_tile():
    rows = []
    for y in range(16):
        if y % 5 == 4:
            rows.append("A" * 16)
        else:
            row = ["C"] * 16
            if y % 5 == 2:
                row[4] = "A"
                row[12] = "A"
            rows.append("".join(row))
    return tile_from(rows)


def window_tile():
    rows = [["C"] * 16 for _ in range(16)]
    for y in range(3, 13):
        for x in range(3, 13):
            rows[y][x] = "U"
    for x in range(3, 13):
        rows[3][x] = rows[12][x] = "E"
    for y in range(3, 13):
        rows[y][3] = rows[y][12] = "E"
        rows[y][7] = "E"
    for x in range(3, 13):
        rows[8][x] = "E"
    rows[5][5] = "B"
    return tile_from(["".join(r) for r in rows])


def table_tile():
    rows = []
    for y in range(16):
        if y >= 13:
            rows.append("E" * 16)
        elif y == 12:
            rows.append("F" * 16)
        else:
            row = ["P"] * 16
            if y % 3 == 1:
                row[5] = "K"
                row[11] = "K"
            rows.append("".join(row))
    return tile_from(rows)


def shelf_tile():
    rows = [["C"] * 16 for _ in range(16)]
    for y in (3, 8, 13):
        for x in range(1, 15):
            rows[y][x] = "E"
        rows[y - 1][2] = "U"
        rows[y - 1][6] = "Y"
        rows[y - 1][10] = "R"
    return tile_from(["".join(r) for r in rows])


def door_tile():
    rows = [["C"] * 16 for _ in range(16)]
    for y in range(1, 15):
        for x in range(3, 13):
            rows[y][x] = "F" if x in (3, 12) or y in (1, 14) else "P"
    rows[8][10] = "Y"
    return tile_from(["".join(r) for r in rows])


def bed_tile():
    rows = [["P"] * 16 for _ in range(16)]
    for y in range(2, 14):
        for x in range(2, 14):
            rows[y][x] = "I"
    for x in range(2, 14):
        rows[2][x] = "O"
        rows[13][x] = "E"
    for y in range(2, 14):
        rows[y][2] = rows[y][13] = "E"
    return tile_from(["".join(r) for r in rows])


def fence_tile(post):
    rows = [["G"] * 16 for _ in range(16)]
    for y in range(6, 9):
        for x in range(16):
            rows[y][x] = "E" if y == 8 else "F"
    if post:
        for y in range(4, 15):
            rows[y][7] = rows[y][8] = "Z"
    return tile_from(["".join(r) for r in rows])


def sign_tile():
    rows = [["G"] * 16 for _ in range(16)]
    for y in range(3, 9):
        for x in range(2, 14):
            rows[y][x] = "F"
    for x in range(2, 14):
        rows[3][x] = rows[8][x] = "E"
    for y in range(9, 15):
        rows[y][7] = rows[y][8] = "E"
    return tile_from(["".join(r) for r in rows])


def roof_tile(color):
    rows = []
    for y in range(16):
        row = []
        for x in range(16):
            band = (x + y * 2) % 8 < 2
            if color == "red":
                row.append("R" if not band else "F")
            else:
                row.append("U" if not band else "N")
        rows.append("".join(row))
    return tile_from(rows)


def save_tiles():
    tiles = [
        grass([(3, 3, "L"), (8, 6, "D"), (12, 4, "D"), (5, 11, "L"), (11, 12, "D")]),
        grass([(2, 8, "D"), (7, 3, "L"), (13, 9, "L"), (4, 13, "D"), (10, 7, "D")]),
        path_tile(),
        path_tile(),
        tall_tile(),
        flower_tile(),
        water_tile(0),
        water_tile(4),
        floor_tile(False),
        floor_tile(True),
        wall_tile(),
        window_tile(),
        table_tile(),
        shelf_tile(),
        door_tile(),
        bed_tile(),
        fence_tile(False),
        fence_tile(True),
        sign_tile(),
        roof_tile("red"),
        roof_tile("blue"),
    ]
    sheet = Image.new("RGBA", (16 * len(tiles), 16), (0, 0, 0, 0))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, (i * 16, 0))
    sheet.save(OUT / "tiles" / "tileset.png")


def main():
    save_creatures()
    grade_battle()
    save_props()
    save_tiles()
    print("art ok")


if __name__ == "__main__":
    main()
