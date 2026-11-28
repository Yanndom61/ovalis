"""Cartes peintes entières et sprites du héros (feuille magenta).

Les images sources restent dans art/reference/. Ce script écrit les PNG
du jeu (assets/maps, assets/people) et js/data/painted.js (grilles).
"""

import shutil
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "art" / "reference"
MAPS = ROOT / "assets" / "maps"
PEOPLE = ROOT / "assets" / "people"
SRC = Path("/cursor/stores/self/maquettes")
SHEET = Path("/home/ubuntu/.cursor/projects/agent-repos-ovalis/assets/sprites-heros.jpg")
CELL = 40

DIRS = ["down", "left", "right", "up"]


def load(path):
    return np.array(Image.open(path).convert("RGB")).astype(np.int16)


def town_rows(a):
    rows, cols = a.shape[0] // CELL, a.shape[1] // CELL
    g = []
    for y in range(rows):
        row = []
        for x in range(cols):
            c = a[y * CELL:(y + 1) * CELL, x * CELL:(x + 1) * CELL]
            r, gc, b = c[:, :, 0], c[:, :, 1], c[:, :, 2]
            sand = ((r > 165) & (gc > 135) & (b < 180) & (r > b + 10)).mean()
            water = ((b > 110) & (b > r + 25) & (b > gc + 8) & (r < 170)).mean()
            tree = ((gc > r + 12) & (gc < 150) & (r < 100) & (gc > 45) & (gc > b)).mean()
            red = ((r > 155) & (gc < 125) & (b < 115) & (r > gc + 30)).mean()
            blue = ((b > 140) & (b > r + 25) & (r < 150)).mean()
            groof = ((gc > 120) & (gc > r + 20) & (gc > b + 15) & (r < 150) & (b < 130)).mean()
            wall = ((r > 200) & (gc > 190) & (b > 180)).mean()
            soil = ((r > 80) & (r < 155) & (gc > 45) & (gc < 115) & (b < 75) & (r > gc + 10)).mean()
            if sand > 0.35:
                ch = "."
            elif water > 0.22:
                ch = "w"
            elif tree > 0.32:
                ch = "#"
            elif red > 0.14 or blue > 0.16 or groof > 0.18 or wall > 0.32 or soil > 0.4:
                ch = "#"
            else:
                ch = "."
            row.append(ch)
        g.append(row)
    for x in range(cols):
        g[0][x] = "#"
        g[rows - 1][x] = "#"
    # Portes. La case de la porte est praticable ; le retour se fait juste devant.
    for x, y in ((16, 4), (17, 4)):
        g[y][x] = "D"
    g[4][6] = "d"       # maison ouest, porte brune
    g[4][22] = "d"      # échoppe, porte de la maison bleue
    g[13][5] = "d"      # relais, maison rouge en bas à gauche
    g[17][15] = "d"
    g[17][16] = "d"
    g[16][15] = "."
    g[16][16] = "."
    g[5][16] = "."
    g[5][17] = "."
    g[5][6] = "."
    for x in (7, 8, 9):
        g[5][x] = "."
    g[5][22] = "."
    for x in (20, 21, 22, 23):
        g[6][x] = "."
    g[14][5] = "."
    for x in range(6, 12):
        g[14][x] = "."
    g[6][24] = "s"
    g[16][14] = "s"
    return ["".join(row) for row in g]


def route_rows(a):
    rows, cols = a.shape[0] // CELL, a.shape[1] // CELL
    g = []
    for y in range(rows):
        row = []
        for x in range(cols):
            c = a[y * CELL:(y + 1) * CELL, x * CELL:(x + 1) * CELL]
            r, gc, b = c[:, :, 0].astype(int), c[:, :, 1].astype(int), c[:, :, 2].astype(int)
            sand = ((r > 165) & (gc > 140) & (b < 175) & (r > b + 18)).mean()
            water = ((b > 130) & (b > r + 40) & (b > gc + 20) & (r < 120)).mean()
            tree = ((gc > r + 10) & (gc < 170) & (r < 110) & (gc > 40)).mean()
            rock = ((r > 90) & (gc < 120) & (b < 90) & (r > gc + 15) & (r > b + 10) & (sand < 0.2)).mean()
            fence = ((r > 205) & (gc > 195) & (b > 180)).mean()
            if sand > 0.4:
                ch = "."
            elif water > 0.28:
                ch = "w"
            elif fence > 0.12:
                ch = "#"
            elif rock > 0.35:
                ch = "#"
            elif tree > 0.34:
                ch = "#"
            elif tree > 0.18 and 2 <= x <= 29 and 2 <= y <= 15:
                ch = "t"
            else:
                ch = "."
            row.append(ch)
        g.append(row)
    for x in range(cols):
        if g[0][x] != ".":
            g[0][x] = "#"
        if g[rows - 1][x] != ".":
            g[rows - 1][x] = "#"
        if x < 2 or x > cols - 3:
            if g[0][x] == ".":
                g[0][x] = "#"
    g[0][15] = "d"
    g[0][16] = "d"
    g[1][15] = "."
    g[1][16] = "."
    g[17][15] = "d"
    g[17][16] = "d"
    g[16][15] = "."
    g[16][16] = "."
    g[3][14] = "s"
    g[10][18] = "s"
    return ["".join(row) for row in g]


def lab_rows(a):
    rows, cols = a.shape[0] // CELL, a.shape[1] // CELL
    floor = np.array([220, 165, 100])
    g = []
    for y in range(rows):
        row = []
        for x in range(cols):
            c = a[y * CELL:(y + 1) * CELL, x * CELL:(x + 1) * CELL].astype(int)
            far = (np.abs(c - floor).sum(axis=2) > 140).mean()
            r, gc, b = c[:, :, 0], c[:, :, 1], c[:, :, 2]
            blue = ((b > r + 15) & (b > gc) & (b > 90) & (r < 190)).mean()
            if y <= 2 or y >= 16 or x == 0 or x == cols - 1 or far > 0.35:
                ch = "#"
            else:
                ch = "."
            if blue > 0.35 and y >= 14:
                ch = "."
            row.append(ch)
        g.append(row)
    # Tapis de sortie, en bas au centre.
    g[16][15] = "d"
    g[16][16] = "d"
    g[15][15] = "."
    g[15][16] = "."
    g[14][15] = "."
    g[14][16] = "."
    g[13][16] = "."
    g[13][19] = "."
    return ["".join(row) for row in g]


def save_map(src, dest):
    im = Image.open(src).convert("RGB")
    q = im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(dest, optimize=True)


def key_sheet(path):
    im = Image.open(path).convert("RGB")
    rgb = np.array(im).astype(np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    mag = np.minimum(r, b) - g
    alpha = np.clip(1 - mag / 102.0, 0, 1)
    bg = np.array([231.0, 39.0, 148.0])
    fg = (rgb - bg * (1 - alpha[..., None])) / np.maximum(alpha[..., None], 0.12)
    fg = np.clip(fg, 0, 255)
    # Frange rose restante : on la rend transparente.
    pink = (fg[:, :, 0] > 170) & (fg[:, :, 2] > 120) & (fg[:, :, 1] < 90)
    alpha = np.where(pink, 0, alpha)
    alpha = np.where(alpha < 0.22, 0, alpha)
    out = np.dstack([fg, alpha * 255]).astype(np.uint8)
    return out


def frames_of(sheet):
    h, w = sheet.shape[:2]
    alpha = sheet[:, :, 3] > 30
    seen = np.zeros_like(alpha)
    boxes = []
    from collections import deque
    for y in range(h):
        xs = np.where(alpha[y] & ~seen[y])[0]
        for x in xs:
            if seen[y, x]:
                continue
            q = deque([(y, int(x))])
            seen[y, x] = True
            minx = maxx = int(x)
            miny = maxy = y
            n = 0
            while q:
                cy, cx = q.popleft()
                n += 1
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
                        minx, maxx = min(minx, nx), max(maxx, nx)
                        miny, maxy = min(miny, ny), max(maxy, ny)
            if n > 400:
                boxes.append((minx, miny, maxx + 1, maxy + 1))
    boxes.sort(key=lambda b: (b[1] // 200, b[0]))
    return boxes


def normalize(sheet, box, size=(72, 104)):
    x0, y0, x1, y1 = box
    crop = sheet[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]
    target_h = 96
    scale = target_h / ch
    nw, nh = max(1, int(round(cw * scale))), target_h
    im = Image.fromarray(crop, "RGBA").resize((nw, nh), Image.Resampling.BOX)
    arr = np.array(im)
    canvas = np.zeros((size[1], size[0], 4), np.uint8)
    # Pieds en bas, centré.
    left = max(0, (size[0] - nw) // 2)
    top = size[1] - nh - 2
    if top < 0:
        arr = arr[-size[1]:, :, :]
        top = 0
        nh = arr.shape[0]
        nw = arr.shape[1]
    w = min(nw, size[0] - left)
    canvas[top:top + nh, left:left + w] = arr[:, :w]
    return canvas


def mask_of(frame, beret=False):
    rgb = frame[:, :, :3].astype(int)
    a = frame[:, :, 3]
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    hair = (a > 128) & (b > r + 12) & (b > g) & (r < 90) & (g < 110)
    skin = (a > 128) & (r > 170) & (g > 120) & (r > b + 25) & (g > b)
    # Yeux : petits pixels bleus dans le visage, pas les verres des lunettes.
    eye = (a > 128) & (b > 90) & (r < 120) & (g > 70) & (g < 170) & (b > r)
    ys, xs = np.where(a > 128)
    mask = np.zeros_like(frame)
    if len(ys) == 0:
        return mask
    top, bot = ys.min(), ys.max()
    face_y0 = top + int((bot - top) * 0.18)
    face_y1 = top + int((bot - top) * 0.42)
    eye_band = np.zeros(a.shape, bool)
    eye_band[face_y0:face_y1, :] = True
    eye = eye & eye_band & ~hair
    if beret:
        beret_y = top + int((bot - top) * 0.26)
        yellow = (r > 180) & (g > 140) & (b < 90)
        hair[yellow] = False
        hair[:beret_y, :] = False
    mask[:, :, 0] = np.where(hair, 255, 0)
    mask[:, :, 1] = np.where(skin & ~hair, 255, 0)
    mask[:, :, 2] = np.where(eye & ~hair & ~skin, 255, 0)
    mask[:, :, 3] = np.where((mask[:, :, :3] > 0).any(axis=2), 255, 0)
    return mask


def recolor_clothes(frame, kind):
    out = frame.copy()
    rgb = out[:, :, :3].astype(np.float32)
    a = out[:, :, 3]
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    teal = (a > 128) & (b > 90) & (g > 70) & (r < 150) & (b + 15 > g) & (g > r - 5) & ~((r > 170) & (g > 130))
    lum = (0.3 * r + 0.5 * g + 0.2 * b) / 255
    ys, xs = np.where(a > 128)
    if len(ys) == 0:
        return out
    top, bot = int(ys.min()), int(ys.max())
    span = max(1, bot - top)

    def paint(sel, color, flat=False):
        scale = 1 if flat else (0.45 + lum * 0.85)
        for i, c in enumerate(color):
            rgb[:, :, i] = np.where(sel, np.clip(c * scale, 0, 255), rgb[:, :, i])

    yy = np.arange(rgb.shape[0])[:, None]
    band = (a > 128) & (yy > top + span * 0.10) & (yy < top + span * 0.30)
    goggles = band & ((r + g + b) > 50)
    if kind == "heroine":
        paint(teal & ~goggles, (244, 240, 234))
        stripe = teal & ~goggles & (yy > top + span * 0.34) & (yy < top + span * 0.46)
        paint(stripe, (214, 108, 36))
        beret = (a > 128) & (yy < top + span * 0.16)
        paint(beret, (236, 190, 36))
    elif kind == "professor":
        paint(goggles, (32, 44, 78), flat=True)
        paint(teal & ~goggles, (42, 118, 70))
    elif kind == "rival":
        scarf = teal & ~goggles & (yy > top + span * 0.30) & (yy < top + span * 0.46)
        paint(goggles, (32, 44, 78), flat=True)
        paint(teal & ~goggles, (32, 34, 40))
        paint(scarf, (168, 72, 210))
    out[:, :, :3] = rgb.astype(np.uint8)
    return shape_cast(out, kind)


def shape_cast(frame, kind):
    """Silhouettes différentes : béret et jupe, manteau long, pics et écharpe."""
    rgb = frame[:, :, :3].astype(np.int16)
    a = frame[:, :, 3].copy()
    h, w = a.shape
    ys, xs = np.where(a > 128)
    if len(ys) == 0 or kind not in ("heroine", "professor", "rival"):
        frame[:, :, 3] = a
        return frame
    top, bot = int(ys.min()), int(ys.max())
    span = max(1, bot - top)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    shorts = (a > 128) & (r > 145) & (g > 110) & (b < 170) & (r > b + 8) & (g > b - 10)
    shorts = shorts & (np.arange(h)[:, None] > top + span * 0.52)
    if kind == "heroine":
        rgb[:, :, 0] = np.where(shorts, 236, rgb[:, :, 0])
        rgb[:, :, 1] = np.where(shorts, 228, rgb[:, :, 1])
        rgb[:, :, 2] = np.where(shorts, 214, rgb[:, :, 2])
        hem = shorts & (np.arange(h)[:, None] > top + span * 0.68)
        rgb[:, :, 0] = np.where(hem, 214, rgb[:, :, 0])
        rgb[:, :, 1] = np.where(hem, 108, rgb[:, :, 1])
        rgb[:, :, 2] = np.where(hem, 36, rgb[:, :, 2])
        # Jupe un peu plus large que le short.
        for y in range(top + int(span * 0.55), bot):
            row = np.where(a[y] > 128)[0]
            if len(row) < 4:
                continue
            for x in (int(row.min()) - 1, int(row.min()) - 2, int(row.max()) + 1, int(row.max()) + 2):
                if 0 <= x < w and a[y, x] < 40:
                    a[y, x] = 255
                    rgb[y, x] = (232, 220, 206) if y < top + span * 0.7 else (214, 108, 36)
        # Béret plus net, qui couvre les lunettes.
        beret = (a > 40) & (np.arange(h)[:, None] < top + span * 0.22)
        rgb[:, :, 0] = np.where(beret, 236, rgb[:, :, 0])
        rgb[:, :, 1] = np.where(beret, 186, rgb[:, :, 1])
        rgb[:, :, 2] = np.where(beret, 32, rgb[:, :, 2])
    elif kind == "professor":
        rgb[:, :, 0] = np.where(shorts, 36, rgb[:, :, 0])
        rgb[:, :, 1] = np.where(shorts, 104, rgb[:, :, 1])
        rgb[:, :, 2] = np.where(shorts, 64, rgb[:, :, 2])
        # Cheveux plus longs sur les côtés.
        hair = (a > 128) & (b > r + 8) & (b > g - 10) & (r < 120) & (np.arange(h)[:, None] < top + span * 0.4)
        for side in ("left", "right"):
            cols = np.where(hair.any(axis=0))[0]
            if len(cols) == 0:
                break
            x = int(cols.min() if side == "left" else cols.max())
            y0 = int(np.where(hair[:, x])[0].max())
            for dy in range(1, 16):
                y = y0 + dy
                if y >= h:
                    break
                for dx in (0, 1 if side == "right" else -1):
                    xx = x + dx
                    if 0 <= xx < w and a[y, xx] < 200:
                        a[y, xx] = 255
                        rgb[y, xx] = (48, 58, 96)
    elif kind == "rival":
        rgb[:, :, 0] = np.where(shorts, 28, rgb[:, :, 0])
        rgb[:, :, 1] = np.where(shorts, 30, rgb[:, :, 1])
        rgb[:, :, 2] = np.where(shorts, 36, rgb[:, :, 2])
        # Pics au-dessus de la tête, dans la marge du cadre.
        cols = np.where((a > 128).any(axis=0))[0]
        if len(cols):
            cx = int((cols.min() + cols.max()) / 2)
            for dx, peak in ((-8, 7), (0, 10), (8, 7)):
                for i in range(peak):
                    y = top - i
                    if y < 0:
                        break
                    for dx2 in range(-1, 2):
                        x = cx + dx + dx2
                        if 0 <= x < w and i < peak - abs(dx2):
                            a[y, x] = 255
                            rgb[y, x] = (36, 44, 86)
    frame[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    frame[:, :, 3] = a
    return frame


def write_people(sheet):
    boxes = frames_of(sheet)
    if len(boxes) != 12:
        raise SystemExit(f"expected 12 frames, got {len(boxes)}")
    PEOPLE.mkdir(parents=True, exist_ok=True)
    for old in PEOPLE.glob("*.png"):
        old.unlink()
    kinds = ["hero", "heroine", "professor", "rival"]
    preview = []
    for i, box in enumerate(boxes):
        direction = DIRS[i // 3]
        frame = i % 3
        base = normalize(sheet, box)
        for kind in kinds:
            img = base if kind == "hero" else recolor_clothes(base, kind)
            Image.fromarray(img, "RGBA").save(PEOPLE / f"{kind}-{direction}-{frame}.png")
            mask = mask_of(img, beret=(kind == "heroine"))
            Image.fromarray(mask, "RGBA").save(PEOPLE / f"{kind}-{direction}-{frame}-mask.png")
            if frame == 0 and direction == "down":
                preview.append(img)
    sheet_w, sheet_h = 72 * 4 + 20, 104
    contact = Image.new("RGBA", (sheet_w, sheet_h), (40, 24, 48, 255))
    for i, img in enumerate(preview):
        contact.paste(Image.fromarray(img, "RGBA"), (8 + i * 76, 0), Image.fromarray(img, "RGBA"))
    contact.resize((sheet_w * 3, sheet_h * 3), Image.Resampling.NEAREST).save("/tmp/casts.png")
    # Les trois poses de face du héros.
    row = Image.new("RGBA", (72 * 3, 104), (40, 24, 48, 255))
    for f in range(3):
        im = Image.open(PEOPLE / f"hero-down-{f}.png")
        row.paste(im, (f * 72, 0), im)
    row.resize((72 * 3 * 3, 104 * 3), Image.Resampling.NEAREST).save("/tmp/hero-walk.png")
    side = Image.new("RGBA", (72 * 2, 104), (40, 24, 48, 255))
    for i, name in enumerate(["hero-left-1.png", "hero-right-1.png"]):
        im = Image.open(PEOPLE / name)
        side.paste(im, (i * 72, 0), im)
    side.resize((72 * 2 * 3, 104 * 3), Image.Resampling.NEAREST).save("/tmp/hero-sides.png")


def write_js(town, route, lab):
    def block(name, image, rows, warps, cell):
        lines = ",\n".join(f'    "{row}"' for row in rows)
        wlines = ",\n".join(
            "    { x: %d, y: %d, to: %r, tx: %d, ty: %d, dir: %r }" % (
                w["x"], w["y"], w["to"], w["tx"], w["ty"], w["dir"])
            for w in warps
        )
        return (
            f"  {name}: {{\n"
            f"    cell: {cell},\n"
            f"    image: \"{image}\",\n"
            f"    rows: [\n{lines}\n    ],\n"
            f"    warps: [\n{wlines}\n    ],\n"
            f"  }}"
        )

    town_warps = [
        {"x": 16, "y": 4, "to": "lab", "tx": 16, "ty": 13, "dir": "up"},
        {"x": 17, "y": 4, "to": "lab", "tx": 16, "ty": 13, "dir": "up"},
        {"x": 6, "y": 4, "to": "maison", "tx": 7, "ty": 7, "dir": "up"},
        {"x": 22, "y": 4, "to": "echoppe", "tx": 7, "ty": 7, "dir": "up"},
        {"x": 5, "y": 13, "to": "relais", "tx": 7, "ty": 7, "dir": "up"},
        {"x": 15, "y": 17, "to": "sentier", "tx": 16, "ty": 1, "dir": "down"},
        {"x": 16, "y": 17, "to": "sentier", "tx": 16, "ty": 1, "dir": "down"},
    ]
    route_warps = [
        {"x": 15, "y": 0, "to": "valclair", "tx": 16, "ty": 16, "dir": "up"},
        {"x": 16, "y": 0, "to": "valclair", "tx": 16, "ty": 16, "dir": "up"},
        {"x": 15, "y": 17, "to": "portbrume", "tx": 8, "ty": 2, "dir": "down"},
        {"x": 16, "y": 17, "to": "portbrume", "tx": 8, "ty": 2, "dir": "down"},
    ]
    lab_warps = [
        {"x": 15, "y": 16, "to": "valclair", "tx": 16, "ty": 5, "dir": "down"},
        {"x": 16, "y": 16, "to": "valclair", "tx": 16, "ty": 5, "dir": "down"},
    ]
    text = (
        "/** Grilles de marche posées sur les cartes peintes. Généré par tools/make_painted.py. */\n\n"
        "export const PAINTED = {\n"
        + ",\n".join([
            block("valclair", "./assets/maps/valclair.png", town, town_warps, 80),
            block("sentier", "./assets/maps/sentier.png", route, route_warps, 80),
            block("lab", "./assets/maps/lab.png", lab, lab_warps, 48),
        ])
        + "\n};\n"
    )
    (ROOT / "js" / "data" / "painted.js").write_text(text)
    return town, route, lab


def report(name, rows, spots):
    print("---", name)
    for i, row in enumerate(rows):
        print(f"{i:02d} {row}")
    solid = set("#rRQGbLnHwcskhmoFV=z")
    for label, x, y in spots:
        ch = rows[y][x]
        print(f"  {label} {x},{y} = {ch} {'BLOCK' if ch in solid else 'ok'}")


def main():
    REF.mkdir(parents=True, exist_ok=True)
    MAPS.mkdir(parents=True, exist_ok=True)
    for name in ("carte-ville.jpg", "carte-route.jpg", "carte-labo.jpg"):
        shutil.copyfile(SRC / name, REF / name)
    if SHEET.exists():
        shutil.copyfile(SHEET, REF / "sprites-heros.jpg")
    save_map(SRC / "carte-ville.jpg", MAPS / "valclair.png")
    save_map(SRC / "carte-route.jpg", MAPS / "sentier.png")
    save_map(SRC / "carte-labo.jpg", MAPS / "lab.png")
    town = town_rows(load(SRC / "carte-ville.jpg"))
    route = route_rows(load(SRC / "carte-route.jpg"))
    lab = lab_rows(load(SRC / "carte-labo.jpg"))
    write_js(town, route, lab)
    report("town", town, [("lina", 10, 8), ("tom", 24, 7), ("sign", 19, 4), ("sign2", 14, 16),
                          ("doorlab", 16, 5), ("south", 16, 16)])
    report("route", route, [("axel", 18, 5), ("jules", 12, 7), ("ines", 20, 10),
                            ("sign", 14, 3), ("north", 16, 1), ("south", 16, 16)])
    report("lab", lab, [("start", 16, 13), ("prof", 19, 13), ("nils", 6, 10),
                        ("table", 15, 12), ("exit", 16, 15)])
    write_people(key_sheet(SHEET))
    for p in sorted(MAPS.glob("*.png")):
        print(p.name, p.stat().st_size // 1024, "Ko")


if __name__ == "__main__":
    main()
