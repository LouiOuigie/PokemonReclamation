"""The title screen says POKéMON RECLAMATION, looked at in the emulator.

Run (the normal ROM, which plays the intro and the title): tools/reclamation.py build, then
  tools/reclamation.py py tools/tests/check_title_screen.py
The name is drawn by tools/reclamation.py gen title_screen. Here every pixel of its letters must be one of
the light greys on screen, the band behind it purple, and the flames free of FireRed's teal.
"""
import os
from PIL import Image
from reclamation import GAME, ROOT, emu_run_line, open_target
from gen.titlescreen import ART, NAME_X, NAME_Y

bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


shot = os.path.join(ROOT, '.reclamation/shots/title-screen.png')
emu, _ = open_target(os.path.join(GAME, 'pokefirered.gba'))
with emu:
    for line in ('frames 2100', f'shot {shot}'):
        emu_run_line(emu, line, 'title-screen')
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
