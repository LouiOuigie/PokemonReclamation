"""Every person sprite the game uses has its conversion rule (spritesheet_rules.mk, -mwidth 2 -mheight 4).

Without one, a sheet of several 16x32 frames is cut into tiles row by row and each frame shows pieces of the
others (ROXANNE's head was cut off, 2026-12-18). Run: tools/reclamation.py py tools/tests/check_sprite_rules.py
"""
import re, struct, sys
from reclamation import GAME, read

used = set(re.findall(r'"graphics/object_events/pics/(people/\w+)\.4bpp"', read(f'{GAME}/src/data/object_events/object_event_graphics.h')))
ruled = set(re.findall(r'\$\(OBJEVENTGFXDIR\)/(people/\w+)\.4bpp', read(f'{GAME}/spritesheet_rules.mk')))


def frames(sprite: str) -> int:
    """How many 16x32 frames the picture holds; a square one (OLD MAN lying down, 32x32) is one frame."""
    width, height = struct.unpack('>II', open(f'{GAME}/graphics/object_events/pics/{sprite}.png', 'rb').read()[16:24])
    return 1 if width == height else width // 16


missing = sorted(s for s in used - ruled if frames(s) > 1)
print('ok    ' if not missing else 'FAILED', f'{len(used)} person sprites have their rule', *missing)
sys.exit(1 if missing else 0)
