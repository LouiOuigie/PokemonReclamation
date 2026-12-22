"""PRYCE's overworld sprite and the hideout's ELECTRODE (gen_pryce_sprite, gen_electrode_sprite)."""
from collections.abc import Sequence

PEOPLE = 'graphics/object_events/pics/people/'
POKEMON = 'graphics/object_events/pics/pokemon/'

# PRYCE's overworld sheet (the project owner's pick of three, 2026-12-07): FireRed's OLD_MAN_2 (white
# hair at the sides, white mustache) with a full head of white hair and an ice-blue coat, so he
# keeps the shading of the game's other people. Drawn in npc_pink, the one NPC palette with ice
# blues (8-A) as well as greys (B-D), which the hair already uses: the coat's golds (5-7) become
# the blues, and the bald crown (skin in the head's top three rows) becomes hair.
pryce_sprite_COAT = {5: 0x8, 6: 0x9, 7: 0xA}
pryce_sprite_CROWN = {1: 0xE, 2: 0xE, 3: 0xB, 4: 0xC}
pryce_sprite_CROWN_ROWS = 3


def gen_pryce_sprite(argv: Sequence[str] = ()) -> None:
    """Generate graphics/object_events/pics/people/pryce.png (9 frames, 16x32, npc_pink) from
    FireRed's old_man_2.png (OBJ_EVENT_GFX_PRYCE)."""
    import os
    from PIL import Image
    from gen.goldenrod import read_pal
    from reclamation import GAME
    src = Image.open(os.path.join(GAME, PEOPLE, 'old_man_2.png'))
    out = src.copy()
    out.putpalette(read_pal('npc_pink') + [0] * (768 - 48))
    for f in range(src.width // 16):
        top = min(y for y in range(32) if any(src.getpixel((f * 16 + x, y)) for x in range(16)))
        for y in range(32):
            for x in range(f * 16, f * 16 + 16):
                c = src.getpixel((x, y))
                crown = y < top + pryce_sprite_CROWN_ROWS and c in pryce_sprite_CROWN
                out.putpixel((x, y), pryce_sprite_CROWN[c] if crown else pryce_sprite_COAT.get(c, c))
    path = os.path.join(GAME, PEOPLE, 'pryce.png')
    out.save(path, bits=4, transparency=0)
    print('wrote', path)


# ELECTRODE: FireRed's VOLTORB with the halves' colours swapped (white on top, red below), and its
# eyes black. Rows above electrode_sprite_SEAM are the top half; npc_white palette: reds 8-A,
# greys B-D, white E, black F.
electrode_sprite_SEAM = 11
electrode_sprite_TOP = {0x8: 0xE, 0x9: 0xB, 0xA: 0xD, 0xE: 0xF}   # red shell -> white, white eyes -> black
electrode_sprite_BOTTOM = {0xE: 0x8, 0xB: 0x9, 0xC: 0x9, 0xD: 0xA}  # white shell -> red


def gen_electrode_sprite(argv: Sequence[str] = ()) -> None:
    """Generate graphics/object_events/pics/pokemon/electrode.png (3 frames, 16x16, npc_white)
    from FireRed's voltorb.png (OBJ_EVENT_GFX_ELECTRODE)."""
    import os
    from PIL import Image
    from reclamation import GAME
    src = Image.open(os.path.join(GAME, POKEMON, 'voltorb.png'))
    out = src.copy()
    w, h = src.size
    for y in range(h):
        swap = electrode_sprite_TOP if y < electrode_sprite_SEAM else electrode_sprite_BOTTOM
        for x in range(w):
            c = src.getpixel((x, y))
            out.putpixel((x, y), swap.get(c, c))
    path = os.path.join(GAME, POKEMON, 'electrode.png')
    out.save(path, bits=4, transparency=0)
    print('wrote', path)
