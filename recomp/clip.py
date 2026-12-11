#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = ["pillow==13.0.0"]
# ///
"""Pictures from the native runtime's drivers (recomp/run.sh).

    recomp/clip.py sheet DIR [OUT.png]     the numbered screenshots of DIR in one picture
    recomp/clip.py clip FRAMES_DIR OUT     the frames a driver recorded -> OUT.mp4 and OUT.gif
    recomp/clip.py sprites                 recomp/mod/*_overworld.png from the ROM hack's sheets

A driver's screenshot is the whole 1024x768 window; the game is the 240x160 picture
drawn at 4x in its middle. The MP4 is encoded by tools/tbd-mp4.swift, as the ROM's clips are
(macOS's AVFoundation, nothing to download). Drivers run muted: the MP4 is silent unless
the driver recorded its sound (recomp/drivers/rec.lua) and recomp/mix.py made
FRAMES_DIR/audio.pcm of it.
"""
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = (32, 64, 992, 704)  # the game picture inside the window


def game_picture(path: str) -> Image.Image:
    return Image.open(path).convert('RGB').crop(GAME).resize((240, 160), Image.NEAREST)


def sheet(folder: str, out: str) -> None:
    files = sorted(f for f in glob.glob(os.path.join(folder, '*.png')) if os.path.basename(f)[:2].isdigit())
    assert files, f'no numbered screenshots in {folder}'
    columns = 4
    rows = -(-len(files) // columns)
    picture = Image.new('RGB', (columns * 484, rows * 336), 'white')
    draw = ImageDraw.Draw(picture)
    for i, f in enumerate(files):
        x, y = (i % columns) * 484, (i // columns) * 336
        draw.text((x + 4, y + 2), os.path.basename(f), fill='black')
        picture.paste(game_picture(f).resize((480, 320), Image.NEAREST), (x + 2, y + 14))
    picture.save(out)
    print(out)


def clip(frames_dir: str, out: str) -> None:
    files = sorted(glob.glob(os.path.join(frames_dir, '*.png')))
    assert files, f'no frames in {frames_dir}'
    frames = [game_picture(f) for f in files]
    raw = out + '.raw'
    with open(raw + '.rgb', 'wb') as f:
        for frame in frames:
            f.write(frame.convert('RGBX').tobytes())
    sound = os.path.join(frames_dir, 'audio.pcm')  # from recomp/mix.py
    with open(raw + '.pcm', 'wb') as f:  # 16-bit stereo at 48000 Hz; silence is one frame per 1/30 s
        f.write(open(sound, 'rb').read() if os.path.exists(sound) else bytes(4 * 1600 * len(frames)))
    encoder = os.path.join(ROOT, '.tbd', 'tbd-mp4')
    if not os.path.exists(encoder):
        subprocess.check_call(['swiftc', '-O', os.path.join(ROOT, 'tools', 'tbd-mp4.swift'), '-o', encoder])
    # Drivers record every second frame, as tbd.py does (EVERY 2), at 4x.
    subprocess.check_call([encoder, raw, '240', '160', '2', '4', out + '.mp4'], stdout=subprocess.DEVNULL)
    os.remove(raw + '.rgb')
    os.remove(raw + '.pcm')
    big = [frame.resize((480, 320), Image.NEAREST) for frame in frames[::2]]  # 15 frames a second
    big[0].save(out + '.gif', save_all=True, append_images=big[1:], loop=0, duration=70)
    print(out + '.mp4', out + '.gif', f'{len(frames) / 30:.0f} s')


# Mod sprite sheets made from the ROM hack's overworld sheets.
SPRITES = {'max_overworld': 'executive_max', 'silver_overworld': 'silver'}


def sprites() -> None:
    """A ROM hack overworld sheet (9 frames of 16x32 side by side, colour 0 the background) as the
    mod sprite sheet the engine reads: one column of frames in the order down, up, left, then one
    walking frame of each, with a transparent background."""
    for out_name, source in SPRITES.items():
        src = Image.open(os.path.join(ROOT, f'pokeTBD/graphics/object_events/pics/people/{source}.png'))
        rgba = src.convert('RGBA')
        pixels, indexed = rgba.load(), src.load()
        for y in range(src.height):
            for x in range(src.width):
                if indexed[x, y] == 0:
                    pixels[x, y] = (0, 0, 0, 0)
        out = Image.new('RGBA', (16, 32 * 6))
        for row, frame in enumerate([0, 1, 2, 3, 5, 7]):  # FireRed order: 3 standing, then two walking frames each
            out.paste(rgba.crop((frame * 16, 0, frame * 16 + 16, 32)), (0, row * 32))
        path = os.path.join(ROOT, f'recomp/mod/{out_name}.png')
        out.save(path)
        print(path)


if __name__ == '__main__':
    command, args = sys.argv[1], sys.argv[2:]
    if command == 'sheet':
        sheet(args[0], args[1] if len(args) > 1 else os.path.join(args[0], 'sheet.png'))
    elif command == 'clip':
        clip(args[0], args[1])
    elif command == 'sprites':
        sprites()
    else:
        sys.exit(__doc__)
