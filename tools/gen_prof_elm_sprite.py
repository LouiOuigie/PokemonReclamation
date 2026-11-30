#!/usr/bin/env python3
"""Generate the Professor Elm overworld sheet (9 frames, 16x32, npc_pink palette).

A hand repaint of FireRed's scientist sheet: new hair, small round glasses,
open lab coat over a blue shirt, dark trousers. Also writes preview renders.
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEOPLE = os.path.join(ROOT, 'pokefirered/graphics/object_events/pics/people')
PALDIR = os.path.join(ROOT, 'pokefirered/graphics/object_events/palettes')
RENDERS = os.path.join(ROOT, 'renders')
HEX = '0123456789ABCDEF'


def read_pal(name):
    lines = open(os.path.join(PALDIR, name + '.pal')).read().split()
    vals = [int(v) for v in lines[3:]]
    return vals[:48]


def load_frames(name):
    im = Image.open(os.path.join(PEOPLE, name + '.png'))
    n = im.size[0] // 16
    return [[[im.getpixel((f * 16 + x, y)) for x in range(16)] for y in range(32)] for f in range(n)], im.getpalette()[:48]


def put(frame, row, text, col=0):
    """Overwrite pixels; ' ' leaves the pixel alone, '.' is transparent."""
    for i, ch in enumerate(text):
        if ch == ' ':
            continue
        frame[row][col + i] = 0 if ch == '.' else HEX.index(ch)


# npc_white -> npc_pink index remap for everything not repainted by hand:
# tie (6) -> shirt blue (8); stray hair tones -> brown (4) / dark (A).
REMAP = {5: 3, 6: 8, 7: 10}

HEAD_FRONT = [  # rows 10..20 of the standing frame
    "........AA......",
    "......AA44A.....",
    "....AA4344AA....",
    "...F44334444F...",
    "..F4434444444F..",
    "..FA44211244AF..",
    "..FA42111124AF..",
    ".F242111111242F.",
    ".F342DD11DD243F.",
    "..F4DEFCCFED4F..",
    "...F3DD22DD3F...",
]
HEAD_BACK = [  # rows 10..22
    "......AA........",
    ".....A44AA......",
    "....AA4434AA....",
    "...F44443344F...",
    "..F4444434444F..",
    "..F4444444444F..",
    "..FA44444444AF..",
    ".F2A44444444A2F.",
    ".F3A44444444A3F.",
    "..FAA444444AAF..",
    "...FAAAAAAAAF...",
    "...FF433334FF...",
    "..FBDFFFFFFDBF..",
]
HEAD_SIDE = [  # rows 10..21
    ".......AA.......",
    "......A44AA.....",
    "....AA4344AA....",
    "...A44334444F...",
    "..A443444444F...",
    "..F2244444444F..",
    "..F1124444444F..",
    "..4111244444AF..",
    "..4DD1244444AF..",
    "..DEFDD4444AF...",
    "..4DD333423AF...",
    "...42233423F....",
]


def build():
    sci, _ = load_frames('scientist')
    frames = [[[REMAP.get(p, p) for p in row] for row in fr] for fr in sci[:9]]

    # heads: standing frames, then walk frames one pixel lower
    for f, dy in ((0, 0), (3, 1), (4, 1)):
        for i, t in enumerate(HEAD_FRONT):
            put(frames[f], 10 + i + dy, t)
    for i, t in enumerate(HEAD_BACK):
        put(frames[1], 10 + i, t)
    for f in (5, 6):
        for i, t in enumerate(HEAD_BACK[:11]):
            put(frames[f], 11 + i, t)
    for f, dy in ((2, 0), (7, 1), (8, 1)):
        for i, t in enumerate(HEAD_SIDE):
            put(frames[f], 10 + i + dy, t)

    # back walk frames: neck row sits between the raised hands
    put(frames[5], 21, "4", 2)
    put(frames[6], 21, "4", 13)
    for f in (5, 6):
        put(frames[f], 22, "433334", 5)
        put(frames[f], 23, "FF", 7)

    # front bodies: open coat, blue shirt, dark trousers
    f = frames[0]
    put(f, 24, "9889", 6); put(f, 25, "9889", 6)
    put(f, 26, "AAAA", 6); put(f, 27, "AAAA", 6); put(f, 28, "AAAA", 6)
    f = frames[3]
    put(f, 25, "9889", 6); put(f, 26, "9889", 6)
    put(f, 27, "AAAA", 6); put(f, 28, "AAAA", 6); put(f, 29, "AAA", 6)
    f = frames[4]
    put(f, 25, "9889", 6); put(f, 26, "9889", 6)
    put(f, 27, "AAAA", 6); put(f, 28, "AAAA", 6); put(f, 29, "AAA", 7)

    # side bodies: trousers showing at the open front of the coat
    put(frames[2], 26, "A", 5); put(frames[2], 27, "A", 5)
    return frames


def sheet(frames, pal):
    im = Image.new('P', (16 * len(frames), 32), 0)
    im.putpalette(pal + [0] * (768 - len(pal)))
    for f, fr in enumerate(frames):
        for y in range(32):
            for x in range(16):
                im.putpixel((f * 16 + x, y), fr[y][x])
    return im


def main():
    pal = read_pal('npc_pink')
    frames = build()
    im = sheet(frames, pal)
    out = os.path.join(PEOPLE, 'prof_elm.png')
    im.save(out, bits=4, transparency=0)

    os.makedirs(RENDERS, exist_ok=True)
    bg = tuple(pal[:3])
    S = 10
    rgb = im.convert('RGB')
    rgb.resize((rgb.width * S, rgb.height * S), Image.NEAREST).save(os.path.join(RENDERS, 'ProfElm_sheet.png'))

    cmp_ = Image.new('RGB', (160, 96), bg)
    cmp_.paste(rgb, (0, 0))
    for i, n in enumerate(('prof_oak', 'scientist')):
        cmp_.paste(Image.open(os.path.join(PEOPLE, n + '.png')).convert('RGB'), (0, 32 * (i + 1)))
    cmp_.resize((160 * S, 96 * S), Image.NEAREST).save(os.path.join(RENDERS, 'ProfElm_compare.png'))

    # close-up of the three standing poses at 20x
    close = Image.new('RGB', (48, 24), bg)
    for i in range(3):
        close.paste(rgb.crop((i * 16, 9, i * 16 + 16, 32)), (i * 16, 0))
    close.resize((48 * 20, 24 * 20), Image.NEAREST).save(os.path.join(RENDERS, 'ProfElm_closeup.png'))

    used = sorted({p for fr in frames for r in fr for p in r})
    print('wrote', out, im.size, 'indices used', used)
    for y in range(9, 32):
        print('  '.join(''.join('.' if p == 0 else HEX[p] for p in fr[y]) for fr in frames))


if __name__ == '__main__':
    main()
