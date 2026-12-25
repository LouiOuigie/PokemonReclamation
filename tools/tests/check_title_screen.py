"""The startup credits and the title screen, looked at in the emulator.

Run (the normal ROM, which plays the intro and the title): tools/reclamation.py build, then
  tools/reclamation.py py tools/tests/check_title_screen.py
The name is drawn by tools/reclamation.py gen title_screen. Here every pixel of its letters must be one of
the light greys on screen, the band behind it purple, and the flames free of FireRed's teal.
Before it come the copyright screen with LOUIE & MAX and the credit screen (gen startup_credit, #119), which A skips.
"""
import os
import struct
from PIL import Image
from reclamation import GAME, ROOT, emu_run_line, open_target
from gen.titlescreen import ART, NAME_X, NAME_Y

bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def drawn_screen(name: str) -> Image.Image:
    """A startup screen put together from its tiles and its map."""
    sheet = Image.open(os.path.join(GAME, f'graphics/intro/{name}.png'))
    with open(os.path.join(GAME, f'graphics/intro/{name}.bin'), 'rb') as f:
        tilemap = struct.unpack('<1024H', f.read())
    screen = Image.new('RGB', (240, 160))
    for y in range(20):
        for x in range(30):
            tx, ty = tilemap[y * 32 + x] % 13 * 8, tilemap[y * 32 + x] // 13 * 8
            screen.paste(sheet.crop((tx, ty, tx + 8, ty + 8)).convert('RGB'), (x * 8, y * 8))
    return screen


SCREENS = {'copyright': drawn_screen('copyright'), 'credit': drawn_screen('reclamation_credit')}
shot = os.path.join(ROOT, '.reclamation/shots/title-screen.png')
emu, _ = open_target(os.path.join(GAME, 'pokefirered.gba'))
with emu:
    for line in ('frames 100', f'shot {shot}-copyright.png', 'frames 120', f'shot {shot}-credit.png', 'frames 2050', f'shot {shot}'):
        emu_run_line(emu, line, 'title-screen')
for name in ('copyright', 'credit'):
    seen = Image.open(f'{shot}-{name}.png').convert('L').point(lambda v: 255 * (v > 100))
    drawn = SCREENS[name].convert('L').point(lambda v: 255 * (v > 100))
    check(f'the {name} screen is as drawn', seen.tobytes() == drawn.tobytes())
emu, _ = open_target(os.path.join(GAME, 'pokefirered.gba'))
with emu:
    for line in ('frames 220', 'press A 4 30', f'shot {shot}-skipped.png'):
        emu_run_line(emu, line, 'title-screen')
skipped = Image.open(f'{shot}-skipped.png').convert('L').point(lambda v: 255 * (v > 100))
check('A skips the credit screen', skipped.tobytes() != SCREENS['credit'].convert('L').point(lambda v: 255 * (v > 100)).tobytes())
screen = Image.open(shot).convert('RGB')
mask = Image.open(os.path.join(ART, 'reclamation.png')).convert('1')
letters = [(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))]
wrong = [(x, y) for x, y in letters
         if not (lambda r, g, b: r == g == b and r >= 150)(*screen.getpixel((NAME_X + x, NAME_Y + y)))]
check(f'all {len(letters)} pixels of RECLAMATION are drawn in light grey', not wrong, wrong[:5])
r, g, b = screen.getpixel((2, 60))
check('the band behind the name is purple', b > r > g, (r, g, b))
teal = [(x, y) for y in range(60, 115) for x in range(0, 130)
        if (lambda r, g, b: g > r + 40 and g > b)(*screen.getpixel((x, y)))]
check('no teal is left in the flames', not teal, teal[:5])
raise SystemExit(bool(bad))
