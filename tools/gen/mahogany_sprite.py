"""PRYCE's overworld sprite and the hideout's ELECTRODE (gen_pryce_sprite, gen_electrode_sprite)."""
from collections.abc import Sequence

PEOPLE = 'graphics/object_events/pics/people/'
POKEMON = 'graphics/object_events/pics/pokemon/'

# PRYCE's overworld sheet, drawn for this project (npc_blue, as CLAIR's): E white hair swept back
# with 8 shadows, white brows and mustache, 8 pale scarf, 9 blue coat, A navy trousers, 1-3 skin,
# a 7 brown cane in his right hand, F black outline. Rows are columns 2-13 of rows 7-30 of the
# south, north and west standing frames; the walking frames are made as LANCE's are.
pryce_sprite_SOUTH = ['............','............','...FFFFFF...','.FFEEEEEEFF.','FEEEEEEEEEEF','FE8EEEEEE8EF',
 'FEE8EEEE8EEF','FE11111111EF','F1EE1111EE1F','F11F1111F11F','F1111221111F','.F1EEEEEE1F.',
 '.F3EE33EE3F.','..FF3333FF..','.F88888888F.','F9F888888F9F','F9F999999F9F','F9F999999F9F',
 'F1F999999F1F','7FF999999FF.','7.FAAAAAAF..','7.FAAFFAAF..','7.FAAFFAAF..','7.FFF..FFF..']
pryce_sprite_NORTH = ['............','............','...FFFFFF...','.FFEEEEEEFF.','FEEEEEEEEEEF','FEEEEEEEEEEF',
 'FE8EEEEEE8EF','FEE8EEEE8EEF','FEEE8888EEEF','F8EEEEEEEE8F','F18EEEEEE81F','.F38888883F.',
 '.FF333333FF.','..FF8888FF..','.F88888888F.','F9F888888F9F','F9F999999F9F','F9F999999F9F',
 'F1F999999F1F','.FF999999FF7','..FAAAAAAF.7','..FAAFFAAF.7','..FAAFFAAF.7','..FFF..FFF.7']
pryce_sprite_WEST = ['............','............','...FFFFFF...','..FEEEEEEFF.','.FEEEEEEEEEF','.FEEEEEEE8EF',
 '.FE1111EE8EF','.F1EE11EEEEF','.F1F111E8EEF','.F11111EE8F.','FEEE1111EF..','.FEE1113F...',
 '..FF333F....','..F8888F....','..F88889F...','..F99999F...','..F9F999F...','..F9F999F...',
 '..F1F999F...','.7FFF999F...','.7.FAAAAF...','.7.FAAAF....','.7.FAAAF....','.7.FFFFF....']


def gen_pryce_sprite(argv: Sequence[str] = ()) -> None:
    """Generate graphics/object_events/pics/people/pryce.png (9 frames, 16x32, npc_blue): three
    drawn standing frames and six walking frames (OBJ_EVENT_GFX_PRYCE)."""
    import os
    from gen.goldenrod import read_pal, sprite_sheet
    from gen.olivine_sprite import lance_sprite_walk
    from tbd import GAME
    def frame(rows):
        rows = ['.' * 16] * 7 + ['..' + r + '..' for r in rows] + ['.' * 16]
        assert len(rows) == 32 and all(len(r) == 16 for r in rows)
        return [[0 if c == '.' else int(c, 16) for c in r] for r in rows]
    stand = [frame(r) for r in (pryce_sprite_SOUTH, pryce_sprite_NORTH, pryce_sprite_WEST)]
    frames = stand + [lance_sprite_walk(stand[f], s, f == 2) for f in range(3) for s in (0, 1)]
    path = os.path.join(GAME, PEOPLE, 'pryce.png')
    sprite_sheet(frames, read_pal('npc_blue')).save(path, bits=4, transparency=0)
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
