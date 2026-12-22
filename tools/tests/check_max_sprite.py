"""Run with tools/reclamation.py py tools/tests/check_max_sprite.py after building Reclamation."""
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import reclamation

# The left half of the reference is a 2x emulator capture of Max facing south. The floor behind
# him differs from room to room, so only the pixels his sprite sheet draws (its first frame,
# colour 0 transparent) are compared, at native size.
reference = Path(reclamation.ROOT) / 'docs/adr/executive-max-in-game.png'
with Image.open(reference) as sheet:
    expected = sheet.crop((256, 112, 288, 176)).resize((16, 32), Image.Resampling.NEAREST).convert('RGB')
with Image.open(Path(reclamation.ROOT) / 'game/graphics/object_events/pics/people/executive_max.png') as frames:
    drawn = [(x, y) for y in range(32) for x in range(16) if frames.getpixel((x, y)) != 0]

# The debug start stands below the door of GIOVANNI's office; two steps up, the room's scene walks
# the player to (8,5) and Max, at (8,3), turns to face south: two tiles above the player on screen.
with TemporaryDirectory() as tmp, reclamation.Emu('reclamation') as emu:
    for command in ('boot', 'walk up 2', 'frames 150', 'mash B 30 20'):
        reclamation.emu_run_line(emu, command)
    shot = Path(tmp) / 'max.png'
    reclamation.emu_run_line(emu, f'shot {shot}')
    with Image.open(shot) as scene:
        actual = scene.crop((112, 24, 128, 56)).convert('RGB')
    wrong = [p for p in drawn if actual.getpixel(p) != expected.getpixel(p)]
    assert not wrong, f'Executive Max differs from the approved Reclamation screenshot at {len(wrong)} of {len(drawn)} pixels'
print('Executive Max matches the approved Reclamation screenshot.')
