"""Run with tools/tbd.py py tools/tests/check_max_sprite.py after building Reclamation."""
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import tbd

# The left half of the reference is a 2x emulator capture. Red stands one tile
# west of Max, both facing south. Compare the full 16x32 frame at native size.
reference = Path(tbd.ROOT) / 'docs/adr/executive-max-in-game.png'
with Image.open(reference) as sheet:
    expected = sheet.crop((256, 112, 288, 176)).resize((16, 32), Image.Resampling.NEAREST)

with TemporaryDirectory() as tmp, tbd.Emu('reclamation') as emu:
    for command in ('boot', 'walk left 1', 'walk up 2', 'press DOWN 1 20'):
        tbd.emu_run_line(emu, command)
    shot = Path(tmp) / 'max.png'
    tbd.emu_run_line(emu, f'shot {shot}')
    with Image.open(shot) as scene:
        actual = scene.crop((128, 56, 144, 88))
    assert actual.convert('RGB').tobytes() == expected.convert('RGB').tobytes(), \
        'Executive Max differs from the approved Reclamation screenshot'
print('Executive Max matches the approved Reclamation screenshot.')
