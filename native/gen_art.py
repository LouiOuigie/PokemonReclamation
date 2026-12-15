#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# ///
"""Battle portraits for the native game, from the pictures the ROM hack's own were made from.

    native/gen_art.py          writes native/mod/portraits/PIC.png and native/mod/data/portraits.lua

The ROM shows a trainer's portrait at 64x64 in 16 colours, because that is what the GBA draws.
The native engine also composes the battle at 240x160, but shows it in a larger window, so the
mod lays a better picture over the portrait's place (native/mod/parts/portraits.lua). Two kinds:

- `full`: the project owner's pictures (over 1000 pixels a side), cut to the figure, fitted
  into 512x512 and stood on the bottom edge, centred, as the ROM's rule is (ADR 0010). Drawn
  over the 64x64 frame at the window's own resolution.
- `pixel`: HeartGold's 80x80 portraits (tools/gen/hgss/, the ones tools/gen/trainer_pics.py
  shrinks into 64x64 for the ROM), cut to the figure and otherwise untouched. Drawn pixel for
  pixel, so a figure taller than 64 is larger than FireRed's frame instead of being shrunk.

Files are named by the ROM hack's trainer picture number (TRAINER_PIC_* in
pokeTBD/include/constants/trainers.h), which is what a trainer from the imported ROM carries.
"""
import os
import re
import sys
import time

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'native', 'mod', 'portraits')
DATA = os.path.join(ROOT, 'native', 'mod', 'data', 'portraits.lua')
SIZE = 512
# TRAINER_PIC_ constant -> the picture it was made from
FULL = {
    'EXECUTIVE_MAX': 'tools/gen/max/portrait.png',
    'ELITE_FOUR_DORI': 'tools/gen/dori/portrait.png',
    'ELITE_FOUR_ANDREW': 'tools/gen/andy/portrait.png',
    'LOUIE': 'tools/gen/louie/portrait.png',
}


def pixel_sources() -> dict[str, str]:
    """TRAINER_PIC_ constant -> HeartGold picture, from the ROM hack's own generator."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'gen'))
    from trainer_pics import trainer_pics_SOURCES
    return {name.upper(): f'tools/gen/hgss/{source}.png' for name, source in trainer_pics_SOURCES.items()}


def main() -> None:
    started = time.time()
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(ROOT, 'pokeTBD/include/constants/trainers.h'), encoding='utf-8') as f:
        pics = {name: int(value) for name, value in re.findall(r'#define TRAINER_PIC_(\w+)\s+(\d+)', f.read())}
    rows = []
    for name, source in FULL.items():
        full = Image.open(os.path.join(ROOT, source)).convert('RGBA')
        full = full.crop(full.getchannel('A').getbbox())
        scale = SIZE / max(full.size)
        full = full.resize((round(full.width * scale), round(full.height * scale)), Image.LANCZOS)
        canvas = Image.new('RGBA', (SIZE, SIZE))
        canvas.paste(full, ((SIZE - full.width) // 2, SIZE - full.height))
        canvas.save(os.path.join(OUT, f'{pics[name]}.png'))
        rows.append((pics[name], 'full', 64, 64, source))
    for name, source in pixel_sources().items():
        picture = Image.open(os.path.join(ROOT, source))
        assert picture.mode == 'P' and picture.info.get('transparency') == 0, source  # colour 0 is the background
        figure = picture.crop(picture.getbbox()).convert('RGBA')
        figure.save(os.path.join(OUT, f'{pics[name]}.png'))
        rows.append((pics[name], 'pixel', figure.width, figure.height, source))
    with open(DATA, 'w', encoding='utf-8') as f:
        f.write('-- Written by native/gen_art.py. Do not edit.\n')
        f.write('-- Trainer picture number -> the picture in portraits/ and its size in game pixels.\nreturn {\n')
        for pic, kind, width, height, source in sorted(rows):
            f.write(f'  [{pic}] = {{ kind = "{kind}", width = {width}, height = {height} }}, -- {source}\n')
        f.write('}\n')
    for pic, kind, width, height, source in sorted(rows):
        print(f'{pic:4} {kind:<6} {width:3}x{height:<3} {source}')
    print(f'{len(rows)} portraits in {time.time() - started:.1f} s')


if __name__ == '__main__':
    main()
