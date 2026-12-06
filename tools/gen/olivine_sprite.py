"""JASMINE's overworld sprite (gen_jasmine_sprite)."""
from collections.abc import Sequence

# JASMINE: long brown hair with two small tufts sticking out at the top of the head, a white
# dress with a green ribbon and hem (her Crystal/HeartGold look). A repaint of FireRed's BEAUTY
# (long hair down the back, short dress; npc_blue palette) into npc_green (1-4 skin and a dark
# red-brown, 5-7 golds, 8-A greens, B-D pinks to plum, E white, F black). Beauty's sheet has 10
# frames; the 10th is unused by the 9-frame standard animation and is dropped.
jasmine_sprite_HAIR = {5: 4, 6: 4, 7: 13}               # gold hair -> brown, plum outline
jasmine_sprite_TOP = {8: 14, 10: 9, 5: 4, 6: 4, 7: 13}  # purple top -> white, dark -> green ribbon
jasmine_sprite_SKIRT = {11: 14, 12: 8, 10: 9, 8: 14}    # red skirt -> white, its shading -> green hem
jasmine_sprite_BODY_TOP = 24           # first dress row, standing frames; +1 when walking
jasmine_sprite_SKIRT_TOP = 26          # first skirt row, standing frames; +1 when walking
jasmine_sprite_SIDE = (2, 7, 8)        # frames facing west (back of the head on the right)
# The tufts, as (row below the top of the head, x, colour index); mirrored for front/back views.
jasmine_sprite_TUFT = [(0, 1, 13), (0, 2, 13), (1, 0, 13), (1, 1, 4), (1, 2, 4), (1, 3, 13), (2, 1, 13), (2, 2, 13)]


def jasmine_sprite_build() -> list[list[list[int]]]:
    from gen.goldenrod import load_frames
    src, _ = load_frames('beauty')
    out = []
    for f, fr in enumerate(src[:9]):
        shift = 0 if f < 3 else 1
        rows = []
        for y, row in enumerate(fr):
            remap = (jasmine_sprite_HAIR if y < jasmine_sprite_BODY_TOP + shift else
                     jasmine_sprite_TOP if y < jasmine_sprite_SKIRT_TOP + shift else jasmine_sprite_SKIRT)
            rows.append([remap.get(p, p) for p in row])
        top = 11 + shift                   # the head's first row
        for dy, x, p in jasmine_sprite_TUFT:
            if f not in jasmine_sprite_SIDE:
                rows[top + dy][x] = p
            rows[top + dy][15 - x] = p     # west frames: only the tuft at the back
        out.append(rows)
    return out


def gen_jasmine_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the JASMINE overworld sheet (9 frames, 16x32, npc_green palette), a repaint of
    FireRed's BEAUTY: graphics/object_events/pics/people/jasmine.png (OBJ_EVENT_GFX_JASMINE).
    """
    import os
    from gen.goldenrod import PEOPLE, export_sprite, indices_used, print_frames, read_pal, sprite_closeup
    pal = read_pal('npc_green')
    frames = jasmine_sprite_build()
    out = os.path.join(PEOPLE, 'jasmine.png')
    im, rgb = export_sprite(frames, pal, out, 'Jasmine')
    sprite_closeup(rgb, tuple(pal[:3]), 'Jasmine', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 10)


# ---------------------------------------------------------------------------------------------
# gen_miltank_sprite, gen_ampharos_sprite
#
# Hand-drawn 16x16 Pokémon overworld sprites in the style of FireRed's (Chansey, Pikachu): three
# frames, facing south, north and west (east is west mirrored), no walking frames; the game's
# pic table repeats them like Chansey's. Each row is 16 palette indices in hex, '.' transparent.
# MILTANK is in npc_pink (Chansey's palette): 1-3 creams, 4 dark red-brown outline, 5-7 pinks,
# E white, F black. AMPHAROS is in npc_blue (Pikachu's): 5-7 yellows to dark gold, B-C reds,
# D dark brown outline, E white, F black.
POKEMON_DIR = 'graphics/object_events/pics/pokemon'

MILTANK_FRAMES = [
    [  # south
        '................',
        '..44........44..',
        '..414.4444.414..',
        '...4245555424...',
        '.FF4555555554FF.',
        'FFFF5F5555F5FFFF',
        '.FF45F5555F54FF.',
        '...4555555554...',
        '...4556776554...',
        '..444621126444..',
        '.45564322346554.',
        '45664EEEEEE46654',
        '46641EE55EE14664',
        '.4441E5665E1444.',
        '..455417714554..',
        '...FFF....FFF...',
    ],
    [  # north
        '................',
        '..44........44..',
        '..414.4444.414..',
        '...4245555424...',
        '.FF4555555554FF.',
        'FFFF55555555FFFF',
        '.FF4555555554FF.',
        '...4555555554...',
        '...4566666654...',
        '..444666666444..',
        '.45564666646554.',
        '4566455F55546654',
        '4664466F66644664',
        '.4441EEEFFE1444.',
        '..45541EE14554..',
        '...FFF....FFF...',
    ],
    [  # west
        '......44........',
        '......414.......',
        '...44444244.....',
        '..4555555554....',
        '.4555555554FFF..',
        '.45F555555FFFFF.',
        '.45F55555554FF..',
        '45555555554.....',
        '4765555554......',
        '.4442155555544..',
        '..43EE45566654..',
        '..4EEE45566654F.',
        '..4EEE5466665F..',
        '..4E57656666654.',
        '...4554...4554..',
        '....FF.....FF...',
    ],
]

AMPHAROS_FRAMES = [
    [  # south
        '................',
        '.......DD.......',
        '..FD..DBBD..DF..',
        '..EF.D5CC5D.FE..',
        '...FD555555DF...',
        '....D555555D....',
        '...D5F5555F5D...',
        '...D55555555D...',
        '....D766667D....',
        '...DD65EE56DD...',
        '..D66DEEEED66D..',
        '..D7DEEEEEED7D..',
        '...DEEEEEEEED...',
        '...D6EEEEEE6D...',
        '...D667DD766D...',
        '....FF....FF....',
    ],
    [  # north
        '................',
        '.......DD.......',
        '..FD..D55D..DF..',
        '..EF.D5555D.FE..',
        '...FD555555DF...',
        '....D555555D....',
        '...D55555555D...',
        '...D56555565D...',
        '....D766667D....',
        '...DD655556DD...',
        '..D66D5555D66D..',
        '..D7D555555D7D..',
        '...D6655556FD...',
        '...D6676667F5D..',
        '...D667DD76DFBD.',
        '....FF....FFDCD.',
    ],
    [  # west
        '................',
        '....DD..........',
        '...DBBD.DFEF....',
        '..D5CC5DFEF.....',
        '.D555555DF......',
        'D5F55555D.......',
        'D555555D........',
        '.D7666D.........',
        '...D65D.........',
        '...D6EED.....DB.',
        '..D66EEED...DCBD',
        '..D7DEEE6DDDF5D.',
        '...DEEE66FF5FD..',
        '...D6E66D7FD....',
        '...D667766D.....',
        '....FF..FF......',
    ],
]


# The Lake of Rage's RED GYARADOS, rearing out of the water, in npc_pink: 4 dark red-brown outline,
# 6 red body, 5 pink highlights, 7 dark red shading, 1-2 creams (belly, crest), E white fangs and
# barbels, F black (eyes, mouth), 8-9 blues (the splash around it). It never turns: one frame, used
# for all three facings.
RED_GYARADOS_FRAME = [
    '......4..4......',
    '.....414414.....',
    '....46666664....',
    '...4666666664...',
    '..46EF6666FE64..',
    '..466466664664..',
    '.4E46666666664E.',
    '.4E466FFFF664E4.',
    '..446FEFFEF644..',
    '...44FFFFFF44...',
    '....47222274....',
    '...4672222764...',
    '..466722227664..',
    '.88466722766488.',
    '8998846666488998',
    '.88998844889988.',
]


def pokemon_sprite_write(name: str, rows: list[list[str]], pal_name: str) -> list[list[list[int]]]:
    """Write graphics/object_events/pics/pokemon/NAME.png from three 16x16 frames of hex rows."""
    import os
    from gen.goldenrod import read_pal, sprite_sheet
    from tbd import GAME
    frames = [[[0 if c == '.' else int(c, 16) for c in row] for row in fr] for fr in rows]
    assert len(frames) == 3 and all(len(fr) == 16 and all(len(r) == 16 for r in fr) for fr in frames), name
    out = os.path.join(GAME, POKEMON_DIR, name + '.png')
    sprite_sheet(frames, read_pal(pal_name)).save(out, bits=4, transparency=0)
    print('wrote', out)
    pokemon_sprite_preview()
    return frames


def pokemon_sprite_preview() -> None:
    """renders/johto_pokemon_sprites.png: each sheet's three frames on grass green, at 4x and at 1x."""
    import os
    from PIL import Image
    from tbd import GAME, render_path
    sheets = []
    for name in ('miltank', 'ampharos', 'red_gyarados'):
        path = os.path.join(GAME, POKEMON_DIR, name + '.png')
        if os.path.exists(path):
            sheets.append(Image.open(path).convert('RGBA'))
    grass = (115, 197, 107)
    big = Image.new('RGB', (4 * 56 + 8, 8 + 4 * 20 * len(sheets) + 40), grass)
    for i, sh in enumerate(sheets):
        for f in range(3):
            fr = sh.crop((f * 16, 0, f * 16 + 16, 16)).resize((64, 64), Image.NEAREST)
            big.paste(fr, (8 + f * 76, 8 + i * 80), fr)
            small = sh.crop((f * 16, 0, f * 16 + 16, 16))
            big.paste(small, (8 + f * 24 + i * 80, 8 + 80 * len(sheets) + 8), small)
    big.save(render_path('johto_pokemon_sprites.png'))


def gen_miltank_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the MILTANK overworld sheet (3 frames, 16x16, npc_pink palette, like Chansey's):
    graphics/object_events/pics/pokemon/miltank.png (OBJ_EVENT_GFX_MILTANK)."""
    pokemon_sprite_write('miltank', MILTANK_FRAMES, 'npc_pink')


def gen_ampharos_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the AMPHAROS overworld sheet (3 frames, 16x16, npc_blue palette, like Pikachu's):
    graphics/object_events/pics/pokemon/ampharos.png (OBJ_EVENT_GFX_AMPHAROS)."""
    pokemon_sprite_write('ampharos', AMPHAROS_FRAMES, 'npc_blue')


def gen_red_gyarados_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the RED GYARADOS overworld sheet (3 frames, 16x16, npc_pink palette):
    graphics/object_events/pics/pokemon/red_gyarados.png (OBJ_EVENT_GFX_RED_GYARADOS)."""
    pokemon_sprite_write('red_gyarados', [RED_GYARADOS_FRAME] * 3, 'npc_pink')
