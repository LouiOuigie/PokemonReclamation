"""PRYCE's overworld sprite and the hideout's ELECTRODE (gen_pryce_sprite, gen_electrode_sprite)."""
from collections.abc import Sequence

PEOPLE = 'graphics/object_events/pics/people/'
POKEMON = 'graphics/object_events/pics/pokemon/'

# PRYCE: FireRed's OLD_MAN_2 (white hair at the sides, white mustache) in a grey winter coat with a
# red scarf, so the Gym Leader is not a town's old man. npc_white palette: the coat's golds (5-7)
# become the greys (C-D); the top coat pixel of each column below the face (the collar) red (8).
pryce_sprite_COAT = {5: 0xC, 6: 0xD, 7: 0xD}
pryce_sprite_COLLAR_FROM = 18  # first row that can be collar (below the mustache)


def gen_pryce_sprite(argv: Sequence[str] = ()) -> None:
    """Generate graphics/object_events/pics/people/pryce.png (9 frames, 16x32, npc_white) from
    FireRed's old_man_2.png (OBJ_EVENT_GFX_PRYCE)."""
    import os
    from PIL import Image
    from tbd import GAME
    src = Image.open(os.path.join(GAME, PEOPLE, 'old_man_2.png'))
    out = src.copy()
    w, h = src.size
    for x in range(w):
        collar = True
        for y in range(pryce_sprite_COLLAR_FROM, h):
            c = src.getpixel((x, y))
            if c in pryce_sprite_COAT:
                out.putpixel((x, y), 8 if collar else pryce_sprite_COAT[c])
                collar = False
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
    from tbd import GAME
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
