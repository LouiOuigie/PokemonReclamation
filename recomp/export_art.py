#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# ///
"""Portraits for the native mod, from the ROM hack's own art.

    recomp/export_art.py           writes recomp/mod/portraits/NAME.png and NAME_64.png

The ROM hack shows a trainer's portrait at 64x64 in 16 colours, shrunk from the project owner's
pictures in tools/gen/NAME/portrait.png (over 1000 pixels a side). The native engine draws the
battle at 240x160 too, but its window is larger, so the mod can lay the full picture over the
portrait's 64x64 place at the window's own resolution (portraits.lua). Each picture is cut to
its figure, fitted into 512x512 and stood on the bottom edge, centred, as the ROM's rule is
(ADR 0010). NAME_64.png is the ROM's own 64x64 portrait with a transparent background, for
when the full picture is switched off and for comparing the two.
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'recomp', 'mod', 'portraits')
SIZE = 512
# name -> (the picture, the ROM's 64x64 portrait)
PORTRAITS = {
    'max': ('tools/gen/max/portrait.png', 'pokeTBD/graphics/trainers/front_pics/executive_max_front_pic.png'),
    'dori': ('tools/gen/dori/portrait.png', 'pokeTBD/graphics/trainers/front_pics/dori_front_pic.png'),
    'andrew': ('tools/gen/andy/portrait.png', 'pokeTBD/graphics/trainers/front_pics/andy_front_pic.png'),
}


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    for name, (picture, rom_portrait) in PORTRAITS.items():
        full = Image.open(os.path.join(ROOT, picture)).convert('RGBA')
        full = full.crop(full.getchannel('A').getbbox())
        scale = SIZE / max(full.size)
        full = full.resize((round(full.width * scale), round(full.height * scale)), Image.LANCZOS)
        canvas = Image.new('RGBA', (SIZE, SIZE))
        canvas.paste(full, ((SIZE - full.width) // 2, SIZE - full.height))
        canvas.save(os.path.join(OUT, f'{name}.png'))

        small = Image.open(os.path.join(ROOT, rom_portrait))
        rgba = small.convert('RGBA')
        pixels, indexed = rgba.load(), small.load()
        for y in range(small.height):  # colour 0 is the background
            for x in range(small.width):
                if indexed[x, y] == 0:
                    pixels[x, y] = (0, 0, 0, 0)
        rgba.save(os.path.join(OUT, f'{name}_64.png'))
        print(name, canvas.size, rgba.size)


if __name__ == '__main__':
    main()
