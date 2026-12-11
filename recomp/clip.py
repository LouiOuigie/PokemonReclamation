#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = ["pillow==13.0.0"]
# ///
"""Pictures from the native runtime's drivers (recomp/run.sh).

    recomp/clip.py sheet DIR [OUT.png]     the numbered screenshots of DIR in one picture
    recomp/clip.py clip FRAMES_DIR OUT     the frames a driver recorded -> OUT.mp4 and OUT.gif
    recomp/clip.py clip FRAMES_DIR OUT --window   the whole window (for the pulled-back camera, and for joining)
    recomp/clip.py title 'TEXT|LINE 2' OUT a title card as a clip
    recomp/clip.py join OUT.mp4 A.mp4 ...  clips one after another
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

from PIL import Image, ImageDraw, ImageFont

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


WINDOW = (512, 384)  # the whole 1024x768 window at half size: a game pixel is 2 (or 1, zoomed out) pixels


def encode(frames, size: tuple[int, int], scale: int, sound: bytes | None, out: str) -> None:
    """Frames (PIL images of `size`, one per two game frames) and 16-bit stereo 48 kHz sound -> out.mp4."""
    raw = out + '.raw'
    count = 0
    with open(raw + '.rgb', 'wb') as f:
        for frame in frames:
            f.write(frame.convert('RGBX').tobytes())
            count += 1
    with open(raw + '.pcm', 'wb') as f:  # silence is one frame per 1/30 s
        f.write(sound if sound is not None else bytes(4 * 1600 * count))
    encoder = os.path.join(ROOT, '.tbd', 'tbd-mp4')
    if not os.path.exists(encoder):
        subprocess.check_call(['swiftc', '-O', os.path.join(ROOT, 'tools', 'tbd-mp4.swift'), '-o', encoder])
    # Drivers record every second frame, as tbd.py does (EVERY 2).
    subprocess.check_call([encoder, raw, str(size[0]), str(size[1]), '2', str(scale), out + '.mp4'],
                          stdout=subprocess.DEVNULL)
    os.remove(raw + '.rgb')
    os.remove(raw + '.pcm')
    print(out + '.mp4', f'{count / 30:.0f} s')


def clip(frames_dir: str, out: str, window: bool = False) -> None:
    """`window`: the whole window instead of the 240x160 game picture cut out of it. Needed when
    the camera is pulled back (the world then fills the window), and for clips that are joined."""
    files = sorted(glob.glob(os.path.join(frames_dir, '*.png')))
    assert files, f'no frames in {frames_dir}'
    sound_file = os.path.join(frames_dir, 'audio.pcm')  # from recomp/mix.py
    sound = open(sound_file, 'rb').read() if os.path.exists(sound_file) else None
    if window:
        encode((Image.open(f).convert('RGB').resize(WINDOW, Image.BOX) for f in files), WINDOW, 2, sound, out)
        return
    frames = [game_picture(f) for f in files]
    encode(frames, (240, 160), 4, sound, out)
    big = [frame.resize((480, 320), Image.NEAREST) for frame in frames[::2]]  # 15 frames a second
    big[0].save(out + '.gif', save_all=True, append_images=big[1:], loop=0, duration=70)


def title(text: str, out: str, seconds: float = 2.5) -> None:
    """A card of white text on black, as a silent clip of the window's size, to put between clips."""
    card = Image.new('RGB', WINDOW, 'black')
    draw = ImageDraw.Draw(card)
    font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 22)
    lines = text.split('|')
    y = WINDOW[1] // 2 - 16 * len(lines)
    for line in lines:
        width = draw.textlength(line, font=font)
        draw.text(((WINDOW[0] - width) / 2, y), line, fill='white', font=font)
        y += 32
    encode((card for _ in range(round(seconds * 30))), WINDOW, 2, None, out)


def join(out: str, clips: list[str]) -> None:
    """Clips one after another in one MP4 (recomp/concat.swift)."""
    tool = os.path.join(ROOT, '.tbd', 'concat')
    if not os.path.exists(tool):
        subprocess.check_call(['swiftc', '-O', os.path.join(ROOT, 'recomp', 'concat.swift'), '-o', tool])
    subprocess.check_call([tool, out, *clips])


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
        clip(args[0], args[1], window='--window' in args)
    elif command == 'title':
        title(args[0], args[1])
    elif command == 'join':
        join(args[0], args[1:])
    elif command == 'sprites':
        sprites()
    else:
        sys.exit(__doc__)
