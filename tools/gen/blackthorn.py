"""Blackthorn City and Clair's Gym generator: Crystal's maps cell for cell."""
from collections.abc import Sequence
from gen.cianwood import sea_plan, surf_reach
from gen.common import SOLID, WALK, no_cut_trees, shore_lips, viridian
from gen.mahogany import ICE_PATH_MOUND, no_single_ledges, write
from gen.olivine import SeaMap, boxes, house4, part, stamp_all

# ---------------------------------------------------------------------------------------------
# gen_blackthorn

# Blackthorn City (40x36) on Crystal's footprints, as Mahogany: the houses are Viridian's green
# house cut to 4 wide, Viridian's Gym, Mart and Pokemon Center. Crystal's Gym stands on an island
# in the pond, 4 rows tall; ours is 5, so it covers the walkway in front (its door moves down a row
# and right one, to (19,12)). The Mart's door moves right one, to (16,29). The way in is the Ice
# Path's door, a rock mound in the cliff (36,9), as on Route 44. The Dragon's Den is another
# mound with a door, across the pond (GRAMPS stands in its mouth until Clair is beaten). The road
# south (x 8-13) leads onto Route 45. The mountain tops Crystal leaves walkable (they would lead
# round to Route 44's far side) are trees.
BLACKTHORN_SIGNS = [(34, 24), (17, 13), (7, 31), (21, 3), (5, 25)]
BLACKTHORN_ICE_PATH = (36, 9)
BLACKTHORN_DEN = (20, 2)                 # the Dragon's Den's door, in its mound
# Crystal's mountain tops: the cave mouths and the ridge (row 8) that joins them to the town's east road
BLACKTHORN_MOUNTAIN = [(x, 8) for x in range(32, 40)] + [(20, 1), (36, 9)]


def blackthorn_buildings() -> dict:
    h = house4()
    gym = [r[:] for r in part(viridian(), 33, 6, 6, 5)]      # door (3, 4)
    # The pond lies right behind the Gym: a surfer could step ashore behind its roof, out of sight.
    gym[0] = [b & ~(3 << 10) | SOLID for b in gym[0]]
    mart = part(viridian(), 34, 16, 4, 4)                     # door (2, 3)
    center = [[0x17B | WALK, 0x17C | WALK, 0x17D | WALK, 0x17E | WALK, 0x17F | WALK]] + \
        part(viridian(), 24, 23, 5, 4)              # door (2, 4)
    return {
        'gym': (gym, (16, 8), (19, 12)),
        'dragon_speech_house': (h, (12, 18), (13, 21)),
        'emys_house': (h, (28, 20), (29, 23)),
        'mart': (mart, (14, 26), (16, 29)),
        'pokemon_center': (center, (19, 25), (21, 29)),
        'move_deleters_house': (h, (8, 28), (9, 31)),
    }


def mounds() -> list[tuple[int, int, int, int]]:
    return [(x - 1, y - 2, 3, 3) for x, y in (BLACKTHORN_ICE_PATH, BLACKTHORN_DEN)]


def blackthorn_plan() -> list[str]:
    rows = sea_plan('BlackthornCity', [(36, 10), (20, 3), (21, 30)], BLACKTHORN_SIGNS, BLACKTHORN_MOUNTAIN)
    b = boxes(blackthorn_buildings()) + mounds()
    return shore_lips(no_single_ledges(no_cut_trees([''.join(r) for r in rows], b), b), b)


def gen_blackthorn(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/BlackthornCity (General + ViridianCity tilesets, as Mahogany)."""
    from gen.route45 import route45_plan
    # Route 45's mountain is rock (route45.rock_walls), not trees: Blackthorn's bottom row of trees
    # must end whole there, so the neighbour's trees are given as bushes ('F': solid, not a tree)
    mp = SeaMap(blackthorn_plan(), down=([r.replace('T', 'F') for r in route45_plan()], 0))
    mp.build()
    stamp_all(mp, blackthorn_buildings())
    x, y = BLACKTHORN_ICE_PATH
    for mx, my in (BLACKTHORN_ICE_PATH, BLACKTHORN_DEN):      # rock mounds with a cave door
        mp.stamp([[t | (WALK if t == 0x0A9 else SOLID) for t in row] for row in ICE_PATH_MOUND], 0, 0, 3, 3, mx - 1, my - 2)
    for row in mp.plan:
        print(row)
    seen = surf_reach(mp.m, (x, y + 1))
    for name, (_, _, door) in blackthorn_buildings().items():
        assert (door[0], door[1] + 1) in seen, ('door cut off', name)
    for spot in [(21, 30), (20, 3), (34, 25), (5, 26), (7, 32), (10, 33)]:
        assert spot in seen, ('cut off', spot)
    write(mp, 'BlackthornCity', 'LAYOUT_BLACKTHORN_CITY')


# ---------------------------------------------------------------------------------------------
# gen_blackthorn_gym_tiles

# Clair's Gym is drawn as Whitney's (Goldenrod's sandstone walkway, wall, statues and mat, in the
# Pewter Gym tileset), with four metatiles of our own appended after TOWER_MAT_EAST, in the
# tileset's free palette 7: Crystal's LAVA (1F, solid), a boulder sunk flush in the lava (1F,
# walkable: where a 2F boulder fell in), 2F's raised stone BLOCK (solid), and a HOLE in the walkway
# (MB_FALL_WARP: the player and boulders fall through to 1F). The pixels are drawn here.
gym_tiles_ORIG_TILES, gym_tiles_ORIG_METATILES = 304, 123
GYM_LAVA, GYM_LAVA_ROCK, GYM_BLOCK, GYM_HOLE = range(0x280 + gym_tiles_ORIG_METATILES, 0x280 + gym_tiles_ORIG_METATILES + 4)
GYM_PAL = 7
GYM_PALETTE = [(0, 0, 0), (32, 16, 16), (104, 24, 16), (176, 40, 24), (224, 88, 32), (248, 152, 40),
               (255, 224, 112), (48, 48, 64), (88, 88, 104), (136, 136, 152), (184, 184, 196), (224, 224, 232),
               (82, 82, 106), (123, 123, 139), (205, 205, 197), (255, 255, 255)]
MB_FALL_WARP, LAYER_COVERED = 0x66, 1 << 29


def lava(x: int, y: int) -> int:
    """Lava colour at (x, y): blobs of orange and yellow on red, repeating every 16 pixels."""
    import math
    t = math.sin(2 * math.pi * (x / 16 + 0.15 * math.sin(2 * math.pi * y / 16))) + \
        math.sin(2 * math.pi * (y / 8 + 0.2 * math.cos(2 * math.pi * x / 16)))
    return 2 if t < -1.2 else 3 if t < -0.2 else 4 if t < 0.7 else 5 if t < 1.4 else 6


def rock(x: int, y: int, rx: float, ry: float) -> int | None:
    """A rounded grey rock centred in the 16x16 cell, lit from the top left; None outside it."""
    d = ((x - 7.5) / rx) ** 2 + ((y - 7.5) / ry) ** 2
    if d > 1:
        return None
    if d > 0.72:
        return 7
    s = (x - 7.5) + (y - 7.5)
    return 11 if s < -6 else 10 if s < -1 else 9 if s < 4 else 8


def gym_pixels() -> list[list[list[int]]]:
    lava_g = [[lava(x, y) for x in range(16)] for y in range(16)]
    sunk = [[rock(x, y, 7.4, 6.6) or lava(x, y) for x in range(16)] for y in range(16)]
    block = [[7 if x in (0, 15) or y in (0, 15) else 11 if y == 1 or x == 1 else 8 if y == 14 or x == 14
              else 9 if (x + y) % 7 == 0 else 10 for x in range(16)] for y in range(16)]
    hole = []
    for y in range(16):
        row = []
        for x in range(16):
            d = ((x - 7.5) / 6.6) ** 2 + ((y - 7.5) / 5.8) ** 2
            row.append(0 if d > 1 else 8 if d > 0.7 and y < 8 else 9 if d > 0.7 else 1)
        hole.append(row)
    return [lava_g, sunk, block, hole]


def gym_tiles_build() -> tuple[list, list[int], list[int]]:
    import struct
    from reclamation import game
    from gen.common import tower_tiles_METATILE as T
    metas_bin = open(game('data/tilesets/secondary/pewter_gym/metatiles.bin'), 'rb').read()
    attrs_bin = open(game('data/tilesets/secondary/pewter_gym/metatile_attributes.bin'), 'rb').read()
    w = T['GYM_WALKWAY'] - 0x280
    walkway = list(struct.unpack('<8H', metas_bin[w * 16:w * 16 + 16]))
    walk_attr = struct.unpack('<I', attrs_bin[w * 4:w * 4 + 4])[0]
    tiles, metas, attrs = [], [], []
    for i, g in enumerate(gym_pixels()):
        entries = []
        for q in range(4):
            qx, qy = (q % 2) * 8, (q // 2) * 8
            entries.append((640 + gym_tiles_ORIG_TILES + len(tiles)) | (GYM_PAL << 12))
            tiles.append([row[qx:qx + 8] for row in g[qy:qy + 8]])
        if i == 3:      # the hole: the walkway below, our pit over it
            metas += walkway[:4] + entries
            attrs.append((walk_attr & ~0x600001FF) | LAYER_COVERED | MB_FALL_WARP)
        else:
            metas += entries + [0, 0, 0, 0]
            attrs.append(0)
    return tiles, metas, attrs


def gen_blackthorn_gym_tiles(argv: Sequence[str] = ()) -> None:
    """Append Clair's Gym's lava, sunk boulder, block and hole metatiles to the Pewter Gym tileset
    (game/data/tilesets/secondary/pewter_gym) and write its palette 7."""
    import os
    from gen.common import append_tileset
    from reclamation import game
    ts = game('data/tilesets/secondary/pewter_gym')
    tiles, metas, attrs = gym_tiles_build()
    append_tileset(ts, gym_tiles_ORIG_TILES, gym_tiles_ORIG_METATILES, tiles, metas, attrs)
    with open(os.path.join(ts, 'palettes/%02d.pal' % GYM_PAL), 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in GYM_PALETTE))
    print('appended metatiles 0x%X-0x%X' % (GYM_LAVA, GYM_HOLE))


# ---------------------------------------------------------------------------------------------
# gen_blackthorn_gym

# Clair's Gym, two floors (10x18), Crystal's collision cell for cell. 1F: Crystal's lava, with
# Clair's platform (rows 2-4) cut off by it; her two dragon statues (4,2) (6,2). 2F: raised blocks,
# three holes over 1F's lava. Pushing one of 2F's three marked boulders (Crystal's) into a hole
# sets its flag, FLAG_HIDE_BLACKTHORN_GYM_BOULDER_n, and 1F's map script then draws GYM_FILLS[n]
# as the sunk boulder: a bridge (Crystal's own puzzle; filling hole 2 alone opens the way to Clair).
GYM_FLOORS = {'BlackthornGym_1F': 'BlackthornGym1F', 'BlackthornGym_2F': 'BlackthornGym2F'}
GYM_1F_STATUES = [(3, 15), (6, 15), (4, 2), (6, 2)]
GYM_FILLS = [[(8, 2), (8, 3)], [(2, 4), (2, 5), (3, 5)], [(8, 6), (8, 7)]]


def gym_floor(layout: str) -> list[list[int]]:
    from gen.common import tower_tiles_METATILE as T
    from reclamation import crystal_collision
    col = crystal_collision(GYM_FLOORS[layout])[0]
    first = layout.endswith('1F')
    rows = []
    for y in range(18):
        row = []
        for x in range(10):
            c = col[x, y]
            if first and (x, y) in GYM_1F_STATUES:
                v = T['GYM_STATUE'] | SOLID
            elif c == 'FLOOR':
                v = T['GYM_WALKWAY'] | WALK
            elif c == 'LADDER':
                v = T['TOWER_LADDER'] | WALK
            elif c == 'WARP_CARPET_DOWN':
                v = T['GYM_MAT'] | WALK
            elif c == 'PIT':
                v = GYM_HOLE | WALK
            elif y == 0 or (first and y == 1):
                v = T['GYM_WALL'] | SOLID
            else:
                assert c == 'WALL', (layout, x, y, c)
                v = (GYM_LAVA if first else GYM_BLOCK) | SOLID
            row.append(v)
        rows.append(row)
    if first:
        assert all(rows[y][x] & 0x3FF == GYM_LAVA for fill in GYM_FILLS for x, y in fill), 'a fill is not lava'
    return rows


def gen_blackthorn_gym(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/BlackthornGym_1F and _2F (Building + PewterGym tilesets)."""
    from gen.common import tower_tiles_METATILE as T, layout_entry, layouts_json_upsert, write_layout_bins
    for layout in GYM_FLOORS:
        rows = gym_floor(layout)
        for row in rows:
            print(' '.join('%03x%s' % (b & 0x3FF, '#' if b & SOLID else ' ') for b in row))
        write_layout_bins(layout, rows, [T['GYM_SKY_PLAIN'] | SOLID] * 4)
        layouts_json_upsert([layout_entry(layout, 'LAYOUT_BLACKTHORN_GYM_' + layout[-2:], rows,
                                          'gTileset_Building', 'gTileset_PewterGym')])


# ---------------------------------------------------------------------------------------------
# gen_clair_sprite

# CLAIR's overworld sheet (the project owner's pick of three, 2026-12-07): FireRed's LORELEI (a
# ponytail) without her glasses, so she keeps the shading of the game's other people. Drawn in
# npc_pink, where LORELEI's red hair (8-A) is ice blue: the face rows lose the glasses (frames and
# lenses become eyes and skin), the grey suit (C) and its trim (7) become navy (A), her ribbon (B)
# and the lenses' shine elsewhere (E) hair blues.
clair_sprite_FACE_ROWS = range(17, 25)
clair_sprite_GLASSES = [('FEEFFEEF', '32F11F23'), ('FFEEF', '1F223'), ('E', '1'), ('B', 'A'), ('7', '3')]
clair_sprite_SUIT = [('C', 'A'), ('7', 'A'), ('B', '9'), ('E', '8')]


def gen_clair_sprite(argv: Sequence[str] = ()) -> None:
    """Generate graphics/object_events/pics/people/clair.png (9 frames, 16x32, npc_pink) from
    FireRed's lorelei.png (OBJ_EVENT_GFX_CLAIR)."""
    import os
    from PIL import Image
    from gen.goldenrod import read_pal
    from reclamation import GAME
    people = os.path.join(GAME, 'graphics/object_events/pics/people')
    src = Image.open(os.path.join(people, 'lorelei.png'))
    out = src.copy()
    out.putpalette(read_pal('npc_pink') + [0] * (768 - 48))
    for y in range(32):
        row = ''.join('%X' % src.getpixel((x, y)) for x in range(src.width))
        for a, b in (clair_sprite_GLASSES if y in clair_sprite_FACE_ROWS else []) + clair_sprite_SUIT:
            row = row.replace(a, b)
        for x, c in enumerate(row):
            out.putpixel((x, y), int(c, 16))
    path = os.path.join(people, 'clair.png')
    out.save(path, bits=4, transparency=0)
    print('wrote', path)


# The DRATINI in the Dragon-speech house: one 16x16 tile like FireRed's other overworld POKeMON, in
# npc_blue (Ampharos's): 8 light blue body, 9 mid blue underside, A navy outline, E white (fins,
# snout), F black eyes. South, north, west; a coiled body under the head.
DRATINI_FRAMES = [
    [
        '................',
        '................',
        '......AAAA......',
        '....AA8888AA....',
        '..E.A888888A.E..',
        '.EEA88F88F88AEE.',
        '..EA88888888AE..',
        '...A888EE888A...',
        '....AA8EE8AA....',
        '...AA988889AA...',
        '..A9888888889A..',
        '.A988AAAAAA889A.',
        '.A98A......A89A.',
        '.A988AAAAAA889A.',
        '..AA99999999AA..',
        '....AAAAAAAA....',
    ],
    [
        '................',
        '................',
        '......AAAA......',
        '....AA8888AA....',
        '..E.A888888A.E..',
        '.EEA88888888AEE.',
        '..EA88888888AE..',
        '...A88888888A...',
        '....AA8888AA....',
        '...AA988889AA...',
        '..A9888888889A..',
        '.A988AAAAAA889A.',
        '.A98A......A89A.',
        '.A988AAAA88889A.',
        '..AA9999A99AAA..',
        '....AAAA.AA.....',
    ],
    [
        '................',
        '................',
        '...AAAAA........',
        '..A88888AE......',
        '.A8F8888AEE.....',
        'AEE88888A.......',
        'AEE8888A........',
        '.AAA888A........',
        '...A888AAAAA....',
        '...A8888888AA...',
        '..A988AAA8889A..',
        '..A98A...A889A..',
        '..A988AAA8889A..',
        '...A999999999A..',
        '....AAAAAAAAA...',
        '................',
    ],
]


def gen_dratini_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the DRATINI overworld sheet (3 frames, 16x16, npc_blue palette):
    graphics/object_events/pics/pokemon/dratini.png (OBJ_EVENT_GFX_DRATINI)."""
    from gen.olivine_sprite import pokemon_sprite_write
    pokemon_sprite_write('dratini', DRATINI_FRAMES, 'npc_blue')
