#!/usr/bin/env python3
"""Generate the FALKNER overworld sheet (9 frames, 16x32, npc_pink palette).

A hand repaint of FireRed's black belt sheet (gi body, wide trousers) with a
new head: blue hair swept over one eye, light blue kimono top, dark hakama.
Sibling of gen_prof_elm_sprite.py, whose helpers it reuses.
"""
import os
from PIL import Image
from gen_prof_elm_sprite import PEOPLE, RENDERS, HEX, read_pal, load_frames, put, sheet

PAL = 'npc_pink'
# npc_white -> npc_pink for anything not repainted by hand
REMAP = {5: 9, 6: 9, 7: 10, 11: 8, 12: 9, 14: 8}

HEAD_FRONT = [  # rows 11..22 of the standing frame
    "......AAAA......",
    "....AA9999AA....",
    "...A99889999A...",
    "..F9988999999F..",
    "..A9899999999A..",
    "..F9999999999F..",
    ".F399999999993F.",
    ".F2999999A2292F.",
    "..F99999A1229F..",
    "..F9999A1F123F..",
    "...F9A322233F...",
    "..D8943333498D..",
]
HEAD_BACK = [
    "......AAAA......",
    "....AA9999AA....",
    "...A99998899A...",
    "..F9999998899F..",
    "..A9999999989A..",
    "..F9999999999F..",
    ".F399999999993F.",
    ".F2A99999999A2F.",
    "..FA99999999AF..",
    "..FAA999999AAF..",
    "...FAAAAAAAAF...",
    "..D89AAAAAA98D..",
]
HEAD_SIDE = [
    "......AAAA......",
    "....AA9999AA....",
    "...A98899999A...",
    "..A9889999999F..",
    "..A9999999999F..",
    "..F9999999999F..",
    ".F99999999999F..",
    ".F9A9999999AAF..",
    ".F9A22A9999AF...",
    ".F9A1F22923AF...",
    "...42222339F....",
    "....433334F.....",
]

# body rows: frame -> (first row, rows)
BODY = {
    0: (23, [
        "..D8989EE9898D..",
        ".D8E9889E889E8D.",
        ".43349889894334.",
        "..FFADDAADDAFF..",
        "...FAADAADAAF...",
        "...FADAFFADAF...",
    ]),
    1: (23, [
        ".D988899998889D.",
        ".D8D8E8888E8D8D.",
        ".43D88888888D34.",
        "..FFADDAADDAFF..",
        "...FAADAADAAF...",
        "...FADAFFADAF...",
    ]),
    2: (23, [
        "....D89998D.....",
        "....D8E88D8D....",
        "....D8988D9D....",
        "....FA433AAF....",
        "....FAD44AF.....",
        ".....FADAAF.....",
        ".....F333F......",
    ]),
    3: (23, [
        "4388943333498D..",
        ".DD8989EE9988D..",
        "...98889E8988D..",
        "...D9889894224..",
        "...FADAADA4334..",
        "...FAFFFFFF44...",
        "....ADDAFF......",
    ]),
    4: (23, [
        "..D8943333498834",
        "..D8899EE9898DD.",
        "..D88989E8889...",
        "..4224988989D...",
        "..4334ADAADAF...",
        "...44FFFFFFAF...",
        "......FFADDA....",
    ]),
    5: (23, [
        ".4389AAAAAA98D..",
        "..F8889999888D..",
        "...D8E8888E8D8D.",
        "...FADDAADDAF34.",
        "...FFADAADAAF34.",
        "...FADFFFFAFFF..",
        "....ADDAAFF.....",
    ]),
    7: (24, [
        "....D89998D.....",
        "....D8E88D8D....",
        "....42298D9D....",
        "....433ADFFA....",
        "....FF4FADA3F...",
    ]),
    8: (24, [
        "....D89998D.....",
        "....D8E88D9D....",
        "....F898422D....",
        "....FFAD433FF...",
        "...F3ADA4FFFF...",
    ]),
}


def build():
    src, _ = load_frames('black_belt')
    src = src[:9]
    new = [[[REMAP.get(p, p) for p in row] for row in fr] for fr in src]

    def head(f, rows, dy):
        # keep the raised hands of the walk frames, which sit beside the head
        keep = [(y, x, new[f][y][x]) for y in (21, 22) for x in (0, 1, 2, 13, 14, 15)
                if dy and f in (3, 4, 5, 6) and src[f][y][x] != 0]
        for y in range(9, 22 + dy):
            new[f][y] = [0] * 16
        for i, t in enumerate(rows):
            put(new[f], 11 + i + dy, t)
        for y, x, p in keep:
            new[f][y][x] = p

    for f, rows, dy in ((0, HEAD_FRONT, 0), (3, HEAD_FRONT, 1), (4, HEAD_FRONT, 1),
                        (1, HEAD_BACK, 0), (5, HEAD_BACK, 1), (6, HEAD_BACK, 1),
                        (2, HEAD_SIDE, 0), (7, HEAD_SIDE, 1), (8, HEAD_SIDE, 1)):
        head(f, rows, dy)
    for f, (y0, rows) in BODY.items():
        for i, t in enumerate(rows):
            put(new[f], y0 + i, t)
    # frame 6 is frame 5 mirrored below the head
    keep = []
    for y in range(23, 32):
        new[6][y] = new[5][y][::-1]
    for y, x, p in keep:
        new[6][y][x] = p
    return new


def main():
    pal = read_pal(PAL)
    bg = tuple(pal[:3])
    frames = build()
    im = sheet(frames, pal)
    out = os.path.join(PEOPLE, 'falkner.png')
    im.save(out, bits=4, transparency=0)
    os.makedirs(RENDERS, exist_ok=True)
    rgb = im.convert('RGB')
    rgb.resize((rgb.width * 10, rgb.height * 10), Image.NEAREST).save(os.path.join(RENDERS, 'Falkner_sheet.png'))
    close = Image.new('RGB', (48, 24), bg)
    for i in range(3):
        close.paste(rgb.crop((i * 16, 8, i * 16 + 16, 32)), (i * 16, 0))
    close.resize((48 * 20, 24 * 20), Image.NEAREST).save(os.path.join(RENDERS, 'Falkner_closeup.png'))
    print('wrote', out, im.size, 'indices', sorted({p for fr in frames for r in fr for p in r}))
    for y in range(9, 32):
        print('  '.join(''.join('.' if p == 0 else HEX[p] for p in fr[y]) for fr in frames))


if __name__ == '__main__':
    main()
