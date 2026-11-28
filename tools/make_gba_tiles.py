#!/usr/bin/env python3
"""Tuiles 16x16 originales, dans l'esprit Rubis/Saphir, et petits personnages."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

G = (86, 196, 62, 255)
GD = (58, 158, 42, 255)
GL = (148, 224, 96, 255)
SAND = (244, 214, 118, 255)
SANDD = (214, 176, 78, 255)
SANDL = (255, 236, 170, 255)
LINE = (120, 92, 40, 255)
TREE = (36, 120, 32, 255)
TREED = (18, 72, 22, 255)
TREEL = (92, 184, 52, 255)
TREEH = (168, 224, 96, 255)
WATER = (64, 156, 214, 255)
WATERL = (140, 210, 240, 255)
WATERD = (28, 104, 170, 255)
WOOD = (166, 116, 62, 255)
WOODD = (110, 72, 36, 255)
WHITE = (244, 240, 232, 255)
WALLD = (196, 188, 172, 255)
RED = (214, 64, 52, 255)
REDD = (150, 36, 36, 255)
REDL = (240, 120, 96, 255)
BLUE = (52, 112, 204, 255)
BLUED = (28, 68, 150, 255)
BLUEL = (120, 170, 236, 255)
TEAL = (42, 164, 164, 255)
TEALD = (22, 110, 116, 255)
TEALL = (120, 214, 206, 255)
GREENR = (62, 168, 78, 255)
GREENRD = (32, 112, 52, 255)
GREENRL = (140, 214, 120, 255)
STONE = (176, 176, 184, 255)
STONED = (112, 112, 124, 255)
STONEL = (224, 224, 230, 255)
FLOOR = (214, 176, 122, 255)
FLOORD = (168, 124, 74, 255)
INWALL = (232, 214, 186, 255)
INWALLD = (186, 160, 128, 255)
CAVE = (92, 84, 104, 255)
CAVED = (52, 46, 64, 255)
GRAVEG = (72, 120, 78, 255)
SOIL = (122, 78, 48, 255)
SOILD = (86, 52, 32, 255)
INK = (24, 28, 24, 255)


def new():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def fill(img, color):
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = color
    return img


def grass(specks):
    img = fill(new(), G)
    px = img.load()
    for x, y, col in specks:
        if 1 <= x <= 14 and 1 <= y <= 14:
            px[x, y] = col
    return img


def sand_fill():
    img = fill(new(), SAND)
    px = img.load()
    for x, y in ((3, 3), (8, 5), (12, 4), (5, 10), (11, 11), (7, 13), (2, 8)):
        px[x, y] = SANDD
        px[min(15, x + 1), y] = SANDL
    return img


def path_tile(north=False, east=False, south=False, west=False):
    """north=True means the north side is grass (an edge)."""
    if not any((north, east, south, west)):
        return sand_fill()
    img = grass([])
    px = img.load()
    radius = 5
    left = radius if west else 0
    right = 15 - radius if east else 15
    top = radius if north else 0
    bot = 15 - radius if south else 15
    for y in range(16):
        for x in range(16):
            sand = left <= x <= right and top <= y <= bot
            if north and west and x <= left and y <= top:
                sand = (x - left) ** 2 + (y - top) ** 2 <= radius ** 2
            elif north and east and x >= right and y <= top:
                sand = (x - right) ** 2 + (y - top) ** 2 <= radius ** 2
            elif south and west and x <= left and y >= bot:
                sand = (x - left) ** 2 + (y - bot) ** 2 <= radius ** 2
            elif south and east and x >= right and y >= bot:
                sand = (x - right) ** 2 + (y - bot) ** 2 <= radius ** 2
            elif north and y < top:
                sand = False
            elif south and y > bot:
                sand = False
            elif west and x < left:
                sand = False
            elif east and x > right:
                sand = False
            if sand:
                px[x, y] = SANDL if (x + y) % 6 == 0 else SAND
    return img


def tall():
    img = fill(new(), (48, 150, 40, 255))
    px = img.load()
    for x in (2, 5, 8, 11, 14):
        for y in range(16):
            px[x, y] = GL if y % 3 == 0 else GD
    return img


def flowers():
    img = grass([(4, 5, GD), (11, 10, GL)])
    px = img.load()
    for x, y, col in ((5, 6, (240, 120, 160, 255)), (6, 5, (255, 255, 255, 255)), (10, 10, (250, 220, 80, 255)), (11, 9, (255, 255, 255, 255))):
        px[x, y] = col
        px[x, y + 1] = GD
    return img


def fence(horizontal=True, post=False):
    img = grass([])
    px = img.load()
    if horizontal:
        for y in (6, 7, 10):
            for x in range(16):
                px[x, y] = WOODD if y == 10 else WOOD
        if post:
            for y in range(4, 15):
                px[7, y] = px[8, y] = INK
    else:
        for x in (6, 7, 10):
            for y in range(16):
                px[x, y] = WOODD if x == 10 else WOOD
    return img


def tree_sheet():
    big = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    base = grass([])
    px = big.load()
    for y in range(32):
        for x in range(32):
            px[x, y] = base.getpixel((x % 16, y % 16))
    cx, cy, rad = 16, 13, 11
    for y in range(32):
        for x in range(32):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= (rad + 1) ** 2:
                px[x, y] = TREED
            if d <= rad ** 2:
                px[x, y] = TREE
            if d <= (rad - 3) ** 2 and y < cy:
                px[x, y] = TREEL
            if d <= 16 and x < cx and y < cy - 2:
                px[x, y] = TREEH
    for y in range(22, 31):
        for x in range(14, 19):
            px[x, y] = WOODD if x in (14, 18) else WOOD
    return [big.crop((0, 0, 16, 16)), big.crop((16, 0, 32, 16)), big.crop((0, 16, 16, 32)), big.crop((16, 16, 32, 32))]


def water(shift=0):
    img = fill(new(), WATER)
    px = img.load()
    for i, y in enumerate((3, 8, 13)):
        x0 = (2 + shift + i * 3) % 10
        for x in range(x0, x0 + 5):
            px[x % 16, y] = WATERL
        px[(x0 + 5) % 16, y] = WATERD
    return img


def shore(north=False, east=False, south=False, west=False):
    img = grass([])
    px = img.load()
    top = 6 if north else 0
    bot = 9 if south else 15
    left = 6 if west else 0
    right = 9 if east else 15
    for y in range(16):
        for x in range(16):
            inside = left <= x <= right and top <= y <= bot
            if north and west and x < 7 and y < 7:
                inside = (x - 7) ** 2 + (y - 7) ** 2 <= 49
            if north and east and x > 8 and y < 7:
                inside = (x - 8) ** 2 + (y - 7) ** 2 <= 49
            if south and west and x < 7 and y > 8:
                inside = (x - 7) ** 2 + (y - 8) ** 2 <= 49
            if south and east and x > 8 and y > 8:
                inside = (x - 8) ** 2 + (y - 8) ** 2 <= 49
            if not any((north, east, south, west)):
                inside = True
            if inside:
                px[x, y] = WATER if (x + y + (1 if north else 0)) % 4 else WATERL
    return img


def dock():
    img = water(0)
    px = img.load()
    for y in range(4, 13):
        for x in range(2, 14):
            px[x, y] = WOODD if y % 3 == 0 else WOOD
    for y in range(16):
        px[1, y] = px[14, y] = WOODD
    return img


def soil():
    img = fill(new(), SOIL)
    px = img.load()
    for x, y in ((2, 3), (7, 2), (12, 6), (4, 10), (10, 12), (6, 7)):
        px[x, y] = SOILD
    return img


def roof(base, dark, light):
    img = fill(new(), base)
    px = img.load()
    for x in range(16):
        px[x, 0] = light
        px[x, 1] = light
        px[x, 7] = dark
        px[x, 8] = dark
        px[x, 15] = dark
    return img


def roof_cap(base, dark, light, left=True):
    img = grass([])
    px = img.load()
    for y in range(16):
        for x in range(16):
            edge = x if left else 15 - x
            if edge >= 4 and 2 <= y <= 14:
                px[x, y] = dark if y in (7, 8, 14) or edge == 4 else (light if y < 3 else base)
    return img


def wall():
    img = fill(new(), WHITE)
    px = img.load()
    for x in range(16):
        px[x, 14] = px[x, 15] = WALLD
        px[x, 0] = WALLD
    return img


def window(cross=False):
    img = wall()
    px = img.load()
    for y in range(3, 12):
        for x in range(4, 12):
            px[x, y] = BLUEL if cross and (x in (7, 8) or y in (6, 7)) else (GREENR if cross else (48, 140, 200, 255))
            if cross and (x in (7, 8) or y in (6, 7)):
                px[x, y] = (40, 160, 70, 255)
    for x in range(4, 12):
        px[x, 3] = px[x, 11] = INK
    for y in range(3, 12):
        px[4, y] = px[11, y] = INK
    return img


def door(blue=False):
    img = wall()
    px = img.load()
    body = BLUE if blue else WOOD
    edge = BLUED if blue else WOODD
    for y in range(2, 16):
        for x in range(4, 12):
            px[x, y] = edge if x in (4, 11) or y == 2 else body
    px[9, 9] = (240, 210, 80, 255)
    return img


def sign():
    img = grass([])
    px = img.load()
    for y in range(3, 9):
        for x in range(2, 14):
            px[x, y] = WOOD
    for x in range(2, 14):
        px[x, 3] = px[x, 8] = WOODD
    for y in range(9, 15):
        px[7, y] = px[8, y] = WOODD
    return img


def fountain(center=False):
    img = grass([])
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d <= 58:
                px[x, y] = STONED
            if d <= 46:
                px[x, y] = STONE
            if center and d <= 26:
                px[x, y] = WATER
            if center and 7 <= x <= 8 and y <= 8:
                px[x, y] = STONEL
            if not center and d <= 20:
                px[x, y] = STONEL
    return img


def floor(knot=False):
    img = fill(new(), FLOOR)
    px = img.load()
    for y in range(16):
        if y % 4 == 3:
            for x in range(16):
                px[x, y] = FLOORD
    if knot:
        px[8, 6] = FLOORD
    return img


def indoor_wall():
    img = fill(new(), INWALL)
    px = img.load()
    for x in range(16):
        px[x, 15] = INWALLD
        if x % 5 == 4:
            for y in range(16):
                px[x, y] = INWALLD
    return img


def indoor_window():
    img = indoor_wall()
    px = img.load()
    for y in range(3, 12):
        for x in range(4, 12):
            px[x, y] = (150, 198, 220, 255)
    return img


def machine():
    img = fill(new(), INWALL)
    px = img.load()
    for y in range(3, 14):
        for x in range(2, 14):
            px[x, y] = (70, 110, 140, 255) if y < 8 else (40, 48, 64, 255)
    px[5, 5] = (80, 220, 120, 255)
    px[8, 5] = (240, 80, 80, 255)
    return img


def shelf():
    img = indoor_wall()
    px = img.load()
    for y in (4, 9, 14):
        for x in range(1, 15):
            px[x, y] = WOODD
        px[3, y - 1] = (180, 60, 60, 255)
        px[7, y - 1] = (60, 90, 180, 255)
        px[11, y - 1] = (220, 190, 70, 255)
    return img


def table():
    img = floor(False)
    px = img.load()
    for y in range(2, 12):
        for x in range(1, 15):
            px[x, y] = WOOD if y < 10 else WOODD
    return img


def bed():
    img = floor(False)
    px = img.load()
    for y in range(3, 14):
        for x in range(3, 13):
            px[x, y] = (120, 160, 210, 255)
    for x in range(3, 13):
        px[x, 3] = WHITE
        px[x, 13] = WOODD
    return img


def cave_floor():
    img = fill(new(), CAVED)
    px = img.load()
    for x, y in ((3, 4), (9, 2), (12, 8), (6, 11), (11, 13)):
        px[x, y] = CAVE
    return img


def cave_wall():
    img = fill(new(), CAVE)
    px = img.load()
    for x in range(16):
        px[x, 0] = CAVED
        px[x, 15] = CAVED
        px[x, 8] = CAVED
    return img


def grave():
    img = fill(new(), GRAVEG)
    px = img.load()
    for y in range(3, 13):
        for x in range(5, 11):
            px[x, y] = STONE if y > 4 else STONEL
    for x in range(4, 12):
        px[x, 12] = STONED
    return img


def build_sheet():
    tiles = [
        grass([(3, 4, GL), (8, 7, GD), (12, 5, GD), (5, 12, GL)]),
        grass([(2, 9, GD), (7, 3, GL), (13, 11, GL), (10, 8, GD)]),
        path_tile(),
        path_tile(north=True),
        path_tile(east=True),
        path_tile(south=True),
        path_tile(west=True),
        path_tile(north=True, east=True),
        path_tile(north=True, west=True),
        path_tile(south=True, east=True),
        path_tile(south=True, west=True),
        path_tile(north=True, south=True),
        path_tile(east=True, west=True),
        tall(),
        flowers(),
        fence(True, False),
        fence(True, True),
        fence(False, False),
        *tree_sheet(),
        water(0),
        water(4),
        shore(north=True),
        shore(east=True),
        shore(south=True),
        shore(west=True),
        shore(north=True, east=True),
        shore(north=True, west=True),
        shore(south=True, east=True),
        shore(south=True, west=True),
        dock(),
        soil(),
        roof(RED, REDD, REDL),
        roof_cap(RED, REDD, REDL, True),
        roof_cap(RED, REDD, REDL, False),
        roof(BLUE, BLUED, BLUEL),
        roof_cap(BLUE, BLUED, BLUEL, True),
        roof_cap(BLUE, BLUED, BLUEL, False),
        roof(TEAL, TEALD, TEALL),
        roof_cap(TEAL, TEALD, TEALL, True),
        roof_cap(TEAL, TEALD, TEALL, False),
        roof(GREENR, GREENRD, GREENRL),
        roof_cap(GREENR, GREENRD, GREENRL, True),
        roof_cap(GREENR, GREENRD, GREENRL, False),
        wall(),
        window(False),
        window(True),
        door(False),
        door(True),
        sign(),
        fountain(False),
        fountain(True),
        floor(False),
        floor(True),
        indoor_wall(),
        indoor_window(),
        machine(),
        shelf(),
        table(),
        bed(),
        cave_floor(),
        cave_wall(),
        grave(),
    ]
    sheet = Image.new("RGBA", (16 * len(tiles), 16), (0, 0, 0, 0))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, (i * 16, 0))
    sheet.save(OUT / "tiles" / "tileset.png")
    print("tiles", len(tiles))


PAL = {
    ".": (0, 0, 0, 0),
    "o": (24, 28, 32, 255),
    "H": (36, 56, 120, 255),
    "S": (240, 196, 160, 255),
    "E": (32, 48, 96, 255),
    "G": (32, 40, 48, 255),
    "g": (122, 208, 224, 255),
    "T": (26, 144, 136, 255),
    "t": (14, 96, 96, 255),
    "A": (138, 90, 48, 255),
    "P": (36, 48, 72, 255),
    "s": (236, 236, 236, 255),
    "W": (248, 248, 248, 255),
    "R": (224, 112, 48, 255),
    "B": (240, 196, 48, 255),
    "V": (106, 62, 150, 255),
    "C": (46, 130, 64, 255),
    "c": (24, 86, 40, 255),
    "K": (22, 22, 26, 255),
    "U": (122, 62, 168, 255),
    "L": (220, 224, 230, 255),
    "Y": (216, 220, 228, 255),
}


def paint(rows):
    img = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px[x, y] = PAL[ch]
    return img


def mask_of(img):
    src = img.load()
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    px = out.load()
    hair = {PAL["H"], PAL["V"], PAL["Y"]}
    skin = {PAL["S"]}
    eye = {PAL["E"]}
    for y in range(img.height):
        for x in range(img.width):
            col = src[x, y]
            if col in hair:
                px[x, y] = (255, 0, 0, 255)
            elif col in skin:
                px[x, y] = (0, 255, 0, 255)
            elif col in eye:
                px[x, y] = (0, 0, 255, 255)
    return out


def walk(img):
    frame = img.copy()
    px = frame.load()
    for y in range(16, 23):
        row = [px[x, y] for x in range(16)]
        for x in range(16):
            px[x, y] = row[(x - 1) % 16] if x < 12 else row[x]
    return frame


HERO_DOWN = [
    "................",
    "......oooo......",
    ".....oHHHHo.....",
    "....oHHHHHHo....",
    "...oHHGGGGHHo...",
    "...oHHgGGgHHo...",
    "....oHSSSSHo....",
    "....oHSEESHo....",
    ".....oSSSSo.....",
    "......oSSo......",
    ".....oTTTTo.....",
    "....oTTTTTTo....",
    "....oTTTTTTTo...",
    "...oATTTTTTTTo..",
    "...oATTTTTTTo...",
    "....oTTPPTTTo...",
    ".....oPP.PPo....",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
]
HERO_UP = [
    "................",
    "......oooo......",
    ".....oHHHHo.....",
    "....oHHHHHHo....",
    "...oHHHHHHHHo...",
    "...oHHHHHHHHo...",
    "....oHHHHHHo....",
    ".....oHHHHo.....",
    "......oHHo......",
    ".....oTTTTo.....",
    "....oTTTTTTo....",
    "....oTTTTTTTo...",
    "...oTTTTTTTTTo..",
    "...oATTTTTTTTo..",
    "...oATTTTTTTo...",
    "....oTTPPTTTo...",
    ".....oPP.PPo....",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
]
HERO_LEFT = [
    "................",
    "......oooo......",
    ".....oHHHHo.....",
    "....oHHHHHHo....",
    "...oHHGGGHHo....",
    "...oHHgGHHo.....",
    "....oHSSSHo.....",
    "....oHSEHHo.....",
    ".....oSSHo......",
    "......oHo.......",
    ".....oTTTTo.....",
    "....oTTTTTo.....",
    "...oATTTTTTo....",
    "...oATTTTTTo....",
    "....oTPPPTTo....",
    ".....oP..Po.....",
    ".....oP..Po.....",
    "......s..s......",
    "......s..s......",
    "................",
    "................",
    "................",
    "................",
    "................",
]
HEROINE_DOWN = [
    "................",
    ".....oooooo.....",
    "....oBBBBBBo....",
    "...oBBBBBBBBo...",
    "...oBBHHHBBBo...",
    "....oHHHHHHo....",
    "....oHSSSSHo....",
    "....oHSEESHo....",
    ".....oSSSSo.....",
    ".....oHSSHo.....",
    "....oRWWWWRWo...",
    "...oWWWWWWWWo...",
    "...oWWWWWWWWWo..",
    "...oWWWRRWWWWo..",
    "....oWWWWWWWo...",
    ".....oPPPPPo....",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
    "................",
]
HEROINE_UP = [
    "................",
    ".....oooooo.....",
    "....oBBBBBBo....",
    "...oBBBBBBBBo...",
    "...oBBBBBBBBo...",
    "....oHHHHHHo....",
    "....oHHHHHHo....",
    ".....oHHHHo.....",
    ".....oHHHHo.....",
    ".....oHHHHo.....",
    "....oRWWWWRWo...",
    "...oWWWWWWWWo...",
    "...oWWWWWWWWWo..",
    "...oWWWRRWWWWo..",
    "....oWWWWWWWo...",
    ".....oPPPPPo....",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
    "................",
]
HEROINE_LEFT = [
    "................",
    ".....oooooo.....",
    "....oBBBBBBo....",
    "...oBBBBBBHo....",
    "...oBBHHHHo.....",
    "....oHHHHHo.....",
    "....oHSSSHo.....",
    "....oHSEHo......",
    ".....oSSHo......",
    ".....oHHHo......",
    "....oRWWWo......",
    "...oWWWWWo......",
    "...oWWWWWWo.....",
    "...oWWRWWWo.....",
    "....oWWWWo......",
    ".....oPPPo......",
    ".....oP.Po......",
    "......s.s.......",
    "......s.s.......",
    "................",
    "................",
    "................",
    "................",
    "................",
]
PROF_DOWN = [
    "................",
    "......oooo......",
    ".....oYYYYo.....",
    "....oYYYYYYo....",
    "...oYYYYYYYYo...",
    "...oYYYLLYYYo...",
    "....oYSSSSYo....",
    "....oYSEESYo....",
    ".....oSSSSo.....",
    "......oSSo......",
    ".....oCCCCo.....",
    "....oCCCCCCCo...",
    "...oCCCCCCCCCo..",
    "...oCCCCCCCCCo..",
    "...oCCCssCCCo...",
    "....oCCPPCCCo...",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
    "................",
]
PROF_UP = [
    "................",
    "......oooo......",
    ".....oYYYYo.....",
    "....oYYYYYYo....",
    "...oYYYYYYYYo...",
    "...oYYYYYYYYo...",
    "....oYYYYYYo....",
    ".....oYYYYo.....",
    "......oYYo......",
    ".....oCCCCo.....",
    "....oCCCCCCCo...",
    "...oCCCCCCCCCo..",
    "...oCCCCCCCCCo..",
    "...oCCCCCCCCCo..",
    "....oCCPPCCCo...",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]
PROF_LEFT = [
    "................",
    "......oooo......",
    ".....oYYYYo.....",
    "....oYYYYYo.....",
    "...oYYYYYYo.....",
    "...oYYLYo.......",
    "....oYSSYo......",
    "....oYESYo......",
    ".....oSYo.......",
    ".....oCCCo......",
    "....oCCCCCo.....",
    "...oCCCCCCo.....",
    "...oCCCCCCo.....",
    "....oCPPCCo.....",
    ".....oP.Po......",
    "......s.s.......",
    "......s.s.......",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]
RIVAL_DOWN = [
    "................",
    ".....oHH.HHo....",
    "....oHHHHHHHo...",
    "...oHHHHHHHHHo..",
    "...oHHHSSHHHHo..",
    "....oHSEESHHo...",
    ".....oSSSSo.....",
    ".....oUUUUUo....",
    "....oUKKKKKUo...",
    "...oKKKKKKKKKo..",
    "...oKKKKKKKKKo..",
    "...oKKKKKKKKKo..",
    "....oKKPPKKKo...",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]
RIVAL_UP = [
    "................",
    ".....oHH.HHo....",
    "....oHHHHHHHo...",
    "...oHHHHHHHHHo..",
    "...oHHHHHHHHHo..",
    "....oHHHHHHHo...",
    ".....oHHHHo.....",
    ".....oKKKKKo....",
    "....oKKKKKKKo...",
    "...oKKKKKKKKKo..",
    "...oKKKKKKKKKo..",
    "...oKKKKKKKKKo..",
    "....oKKPPKKKo...",
    ".....oPP.PPo....",
    "......s...s.....",
    "......s...s.....",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]
RIVAL_LEFT = [
    "................",
    ".....oHHo.......",
    "....oHHHHHo.....",
    "...oHHHHHHo.....",
    "...oHHSSHo......",
    "....oHESHo......",
    ".....oSHo.......",
    "....oUUUo.......",
    "...oUKKKo.......",
    "...oKKKKKo......",
    "...oKKKKKo......",
    "....oKKKKo......",
    ".....oPPo.......",
    "......ss........",
    "......ss........",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]


def save_people():
    casts = {
        "hero": (HERO_DOWN, HERO_UP, HERO_LEFT),
        "heroine": (HEROINE_DOWN, HEROINE_UP, HEROINE_LEFT),
        "professor": (PROF_DOWN, PROF_UP, PROF_LEFT),
        "rival": (RIVAL_DOWN, RIVAL_UP, RIVAL_LEFT),
    }
    dest = OUT / "people"
    for name, (down, up, left) in casts.items():
        poses = {"down": paint(down), "up": paint(up), "left": paint(left)}
        poses["right"] = poses["left"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        for direction, img in poses.items():
            img.save(dest / f"{name}-{direction}-0.png")
            walk(img).save(dest / f"{name}-{direction}-1.png")
            mask = mask_of(img)
            if direction == "right":
                mask = mask_of(poses["left"]).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            mask.save(dest / f"{name}-{direction}-mask.png")


if __name__ == "__main__":
    build_sheet()
    save_people()
    print("gba art ok")
