#!/usr/bin/env python3
"""Generate the GOLD and SILVER overworld sheets (9 frames, 16x32, npc_blue palette).

GOLD is a hand repaint of FireRed's youngster sheet; SILVER of the rival (Blue)
sheet with a new head. Also writes preview renders. Sibling of
gen_prof_elm_sprite.py, whose helpers it reuses.
"""
import os
from PIL import Image
from gen_prof_elm_sprite import PEOPLE, RENDERS, HEX, read_pal, load_frames, put, sheet

PAL = 'npc_blue'


def copy_head(src, new, stand, walk, rows):
    """Copy repainted head rows from a standing frame to a walk frame (one
    pixel lower) wherever the two source frames had the same pixel."""
    for y in rows:
        for x in range(16):
            if src[stand][y][x] == src[walk][y + 1][x]:
                new[walk][y + 1][x] = new[stand][y][x]


def flip_rows(new, a, b, rows):
    for y in rows:
        new[b][y] = new[a][y][::-1]


# --------------------------------------------------------------------- GOLD
GOLD = {
    0: (12, [
        "......FFFF......",
        "....FFAAAAFF....",
        "...FAA9AAAFFF...",
        "..FAA9AAAAFFFF..",
        "..FAAAAAFFFFFF..",
        "..F555FF55555F..",
        ".F3F66FFFF66F3F.",
        ".F3AFFFFFFFFA3F.",
        "..FAF22FF22FAF..",
        "..FF32F22F23FF..",
        "...4334224334...",
        "..DCF433334FCD..",
        ".DCBCDFFFFDCBCD.",
        ".433DCCCCCCD334.",
        "..4FFCEEEECFF4..",
        "...766CCCC667...",
        "...F766FF667F...",
    ]),
    1: (12, [
        "......FFFF......",
        "....FFAAAAFF....",
        "...FAA9AAAFFF...",
        "..FAA555555FFF..",
        "..FA55555555FF..",
        "..F6655555566F..",
        "..FF66666666FF..",
        ".F2FF777777FF2F.",
        ".F3F75555557F3F.",
        "..4FF777777FF4..",
        "...FFAFFFFAFF...",
        "..DCFFAFFAFFCD..",
        ".DCBCF8888FCBCD.",
        ".432DF9889FD234.",
        "..4FFA9999AFF4..",
        "...766CAAC667...",
        "...F766FF667F...",
    ]),
    2: (12, [
        "......FFFFF.....",
        "....FFAAAAAFF...",
        "...FAA9AAF5567..",
        "..FA9AAAFF55677.",
        "..FAAAAFFF556757",
        "..F5555556667657",
        ".FAF6666666755F.",
        ".FAFFFAFFFFFFF..",
        "..F3333FAFFAFF..",
        "..422F23A33FAF..",
        "...42423F33FF...",
        "....43333AFF....",
        "....DCCFFC9A....",
        "....DCDBCF89A...",
        "....DED22F99A...",
        ".....FF33FFA....",
        ".....764467.....",
    ]),
    3: (25, [
        ".FFCDCFFFFCBCD..",
        "...DCCCBCCDBCD..",
        "...FFCEEEE4334..",
        "...767CCCCF44...",
        "....F667FF......",
    ]),
    5: (25, [
        "..FCDCF88FCDCD..",
        "...DFC9889CF334.",
        "...FDA9999AF334.",
        "...F67CAAC77FF..",
        "....666777FF....",
    ]),
    7: (25, [
        "....FCBCFC9A....",
        "...F22BCDF9A....",
        "...F3333FF767...",
        "....F47766667...",
    ]),
    8: (25, [
        "....DCBCCDF9A...",
        "....DCEF3229A...",
        "....DDCF3337....",
        "...F3767F44F....",
    ]),
}


def build_gold():
    src, _ = load_frames('youngster')
    src = src[:9]
    new = [[row[:] for row in fr] for fr in src]
    for f, (y0, rows) in GOLD.items():
        for i, t in enumerate(rows):
            put(new[f], y0 + i, t)
    for stand, walks in ((0, (3, 4)), (1, (5, 6)), (2, (7, 8))):
        for w in walks:
            copy_head(src, new, stand, w, range(12, 24))
    flip_rows(new, 3, 4, range(25, 32))
    flip_rows(new, 5, 6, range(25, 32))
    return new


# ------------------------------------------------------------------- SILVER
# Rival sheet uses npc_green; remap its body colours onto npc_blue.
SILVER_REMAP = {5: 3, 6: 3, 7: 10, 12: 9, 13: 10}

SILVER_FRONT = [  # rows 11..24 of the standing frame
    "......DDDD......",
    "....DDCBBCDD....",
    "...DCBBBBCCCD...",
    "..DCBBBCCCCCCD..",
    "..DCBBCCCCCBCD..",
    "..DCBCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCDDCCCCD..",
    "..DCCCD22DCCCD..",
    "..DCCD2222DCCD..",
    "..DC21F11F12CD..",
    "  DC32D22D23CD  ",
    "  DCD433334DCD  ",
    "  DCDFFCCFFDCD  ",
]
SILVER_BACK = [  # rows 11..24
    "......DDDD......",
    "....DDCBBCDD....",
    "...DCCBBBBCCD...",
    "..DCCCCBBBBCCD..",
    "..DCBCCCCCBBCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCDCCCCCCDCD..",
    "..DCDCCDCCBDCD..",
    "..DCDCCDCDBDCD..",
    "  DBDCCDCDCDCD  ",
    "  DBDCCDCDCDCD  ",
    "  DDCDCDDCDCDD  ",
]
SILVER_SIDE = [  # rows 11..25
    "......DDDD......",
    "....DDCBBCDD....",
    "...DCBBBCCCCD...",
    "..DCBBBCCCCCCD..",
    "..DCBBCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCDCCCCCCCCD..",
    "..DC2DCCCCCBCD..",
    "..412C2DCCCBCD..",
    "..411F1DCDCCCD..",
    "...42D2DCDCCCD..",
    "....4333DCDCCD..",
    "       DCDCDD   ",
    "        DDD     ",
]


def build_silver():
    src, _ = load_frames('blue')
    new = [[[SILVER_REMAP.get(p, p) for p in row] for row in fr] for fr in src]

    def head(f, rows, dy):
        # clear the old (taller, spikier) head first
        for y in range(9, 22 + dy):
            new[f][y] = [0] * 16
        for i, t in enumerate(rows):
            put(new[f], 11 + i + dy, t)

    head(0, SILVER_FRONT, 0)
    head(1, SILVER_BACK, 0)
    head(2, SILVER_SIDE, 0)
    for f in (3, 4):
        head(f, SILVER_FRONT, 1)
    for f in (5, 6):
        head(f, SILVER_BACK, 1)
    for f in (7, 8):
        head(f, SILVER_SIDE, 1)
    for f, y, x, t in SILVER_BODY:
        put(new[f], y, t, x)
    return new


# (frame, row, col, pixels): jacket zip, and the hands the long hair would hide
SILVER_BODY = [
    (0, 25, 7, "CC"), (0, 25, 14, "4"), (0, 26, 13, "F"),
    (0, 24, 1, "A"), (0, 24, 14, "A"), (1, 24, 1, "A"), (1, 24, 14, "A"),
    (3, 26, 7, "CC"), (4, 26, 7, "CC"),
    (5, 23, 0, "43"), (5, 24, 0, "43"), (6, 23, 14, "34"), (6, 24, 14, "34"),
]


# ------------------------------------------------------------------ output
def dump(frames):
    for y in range(9, 32):
        print('  '.join(''.join('.' if p == 0 else HEX[p] for p in fr[y]) for fr in frames))


def closeup(rgb, bg, path, scale=20):
    close = Image.new('RGB', (48, 24), bg)
    for i in range(3):
        close.paste(rgb.crop((i * 16, 8, i * 16 + 16, 32)), (i * 16, 0))
    close.resize((48 * scale, 24 * scale), Image.NEAREST).save(path)


def main():
    pal = read_pal(PAL)
    bg = tuple(pal[:3])
    S = 10
    os.makedirs(RENDERS, exist_ok=True)
    stands = []
    for name, title, builder in (('gold', 'Gold', build_gold), ('silver', 'Silver', build_silver)):
        frames = builder()
        im = sheet(frames, pal)
        out = os.path.join(PEOPLE, name + '.png')
        im.save(out, bits=4, transparency=0)
        rgb = im.convert('RGB')
        rgb.resize((rgb.width * S, rgb.height * S), Image.NEAREST).save(os.path.join(RENDERS, title + '_sheet.png'))
        closeup(rgb, bg, os.path.join(RENDERS, title + '_closeup.png'))
        stands.append(rgb.crop((0, 0, 48, 32)))
        print(name, im.size, 'indices', sorted({p for fr in frames for r in fr for p in r}))
        dump(frames)

    # Gold, Silver, RED and Elm standing poses (south, north, west) side by side
    for n in ('red_normal', 'prof_elm'):
        px = Image.open(os.path.join(PEOPLE, n + '.png'))
        t = px.getpixel((0, 0))
        mask = Image.frombytes('L', px.size, px.tobytes()).point(lambda p: 0 if p == t else 255)
        tile = Image.new('RGB', px.size, bg)
        tile.paste(px.convert('RGB'), (0, 0), mask)
        stands.append(tile.crop((0, 0, 48, 32)))
    cmp_ = Image.new('RGB', (52 * len(stands), 32), bg)
    for i, s in enumerate(stands):
        cmp_.paste(s, (52 * i + 2, 0))
    cmp_ = cmp_.crop((0, 8, cmp_.width, 32))
    cmp_.resize((cmp_.width * 8, cmp_.height * 8), Image.NEAREST).save(os.path.join(RENDERS, 'Rivals_compare.png'))


if __name__ == '__main__':
    main()
