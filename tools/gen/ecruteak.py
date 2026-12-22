"""Ecruteak City generator."""
import re
from collections.abc import Sequence
from gen.common import SOLID, WALK, Map, layout_entry, layouts_json_upsert, load, no_cut_trees, reach, viridian
from reclamation import crystal_collision, crystal_terrain

# ---------------------------------------------------------------------------------------------
# gen_ecruteak

# Crystal's Ecruteak City cell for cell (Crystal (x, y) is our (x, y), 40x36), read from its
# terrain like Route 37: walkable is grass, solid is 2x2 trees where a whole one fits, else a bush,
# the ledge moves down a row (FireRed flags the cell you hop over). Walkable cells a player can't
# reach (Crystal's scenery) become solid. The buildings are FireRed stamps over Crystal's
# footprints, each door on Crystal's door cell or beside it:
#   houses       Viridian's green house, a middle column dropped to make it 4 wide like Crystal's;
#                Crystal's five houses without a door get a wall there
#   Mart, Gym    Viridian's
#   Center       Viridian's (gen.common.center)
#   two towers   Violet's Sprout Tower exterior: the Burned Tower and the Tin Tower
# The gates to Routes 38 and 42 are closed for now: a bush in the west road, a sign at each.
W, H = 40, 36

_violet = None


def violet() -> list[list[int]]:
    global _violet
    _violet = _violet or load('VioletCity', 44)
    return _violet


def house4() -> list[list[int]]:
    """Viridian's green house (5x4, top row walkable, door at (1, 3)) without its middle column."""
    rows = [r[24:29] for r in viridian()[8:12]]
    return [r[:2] + r[3:] for r in rows]


def house4_shut() -> list[list[int]]:
    """house4 with wall where the door was: Crystal's Ecruteak has houses without doors."""
    rows = [r[:] for r in house4()]
    rows[3][1] = viridian()[11][26]     # the wall cell house4 drops from Viridian's door row
    return rows


def part(src, x: int, y: int, w: int, h: int) -> list[list[int]]:
    return [r[x:x + w] for r in src[y:y + h]]


# name: (stamp, top-left, door). Stamps are lists of rows; the door is where its warp goes.
def buildings() -> dict[str, tuple[list[list[int]], tuple[int, int], tuple[int, int] | None]]:
    house, shut = house4(), house4_shut()
    mart = part(viridian(), 34, 16, 4, 4)           # door (1, 3)
    gym = part(viridian(), 33, 6, 6, 5)             # door (3, 4)
    center = [[0x17B | 0x3000, 0x17C | 0x3000, 0x17D | 0x3000, 0x17E | 0x3000, 0x17F | 0x3000]] + \
        part(viridian(), 24, 23, 5, 4)              # door (2, 4)
    tower = part(violet(), 22, 0, 7, 7)             # door (3, 5), bottom row walkable
    # Violet's forest reaches into the stamp's corner once its edge trees are mended (gen tree_edges):
    # bushes there, as before the mend, so this map does not depend on the state of Violet's
    for row in tower:
        for x, t in enumerate(row):
            if 0x00E <= t & 0x3FF <= 0x027 and (t & 0x3FF) not in (0x010, 0x011):
                row[x] = 0x005 | 0x400
    # Violet's bottom corners are tree trunks whose trees stand outside the stamp: grass instead
    for x in (0, 6):
        assert tower[6][x] & 0x3FF == 0x2DB
        tower[6][x] = (0x010, 0x011)[x % 2] | WALK
    return {
        'burned_tower': (tower, (2, 0), (5, 5)),
        'tin_tower': (tower, (33, 1), (36, 6)),
        'wise_trio': (shut, (16, 0), None),         # entered from the Tin Tower grounds (east)
        'tin_tower_entrance': (house, (17, 8), (18, 11)),
        'tin_tower_entrance_west': (shut, (12, 8), None),
        'house_nw': (shut, (4, 14), None),
        'house_n': (shut, (12, 14), None),
        'house_se': (shut, (28, 24), None),
        'lugia_house': (house, (4, 18), (5, 21)),
        'dance_theater': (house, (22, 18), (23, 21)),
        'mart': (mart, (28, 18), (29, 21)),
        'gym': (gym, (4, 23), (7, 27)),
        'itemfinder_house': (house, (12, 24), (13, 27)),
        'pokemon_center': (center, (21, 23), (23, 27)),
    }


SIGNS = [(15, 21), (38, 10), (8, 28), (21, 21), (2, 10)]   # Crystal's: city, Tin Tower, Gym, theater, Burned Tower
CLOSED = [(39, 9), (39, 10), (39, 11)]                       # the east edge by the Tin Tower
# The road east to Route 42: Crystal's gate (a separate map) is entered at (35,26-27); here the
# road runs on to the edge, and Route 42's gate building stands at Route 42's west end.
ROAD_EAST = [(x, y) for x in range(35, 40) for y in (26, 27)]
# The two GRASS_WEST_EXIT metatiles that `gen lighthouse_tiles` appends after WHIRLPOOL (0x318)
GRASS_WEST_EXIT = 0x319
STARTS = [(17, 35), (21, 2)]     # from Route 37; the Tin Tower's grounds, reached through the Wise Trio's room


def ecruteak_plan() -> list[str]:
    t = crystal_terrain('EcruteakCity')
    kind = dict(t)
    for (x, y), k in t.items():
        if k == 'ledge':
            assert t[x, y + 1] == 'solid', ('ledge without a drop', x, y)
            kind[x, y], kind[x, y + 1] = 'walk', 'ledge'
    for p in CLOSED + SIGNS:
        kind[p] = 'solid'
    for p in ROAD_EAST:
        kind[p] = 'walk'
    # walkable cells nobody reaches are scenery: solid
    seen, todo = set(STARTS), list(STARTS)
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in kind and kind[q] != 'solid' and q not in seen:
                seen.add(q)
                todo.append(q)
    for p in kind:
        if p not in seen:
            kind[p] = 'solid'
    solid = lambda x, y: kind[x, y] == 'solid'
    rows = []
    for y in range(H):
        row = ''
        for x in range(W):
            bx, by = x & ~1, y & ~1
            if (x, y) in SIGNS:
                row += 'S'
            elif kind[x, y] == 'ledge':
                row += 'v'
            elif kind[x, y] == 'water':
                row += '~'
            elif not solid(x, y):
                row += '"' if kind[x, y] == 'grass' else '.'
            elif all(solid(bx + i, by + j) and (bx + i, by + j) not in SIGNS for i in (0, 1) for j in (0, 1)):
                row += 'T'
            else:
                row += 'F'
        rows.append(row)
    boxes = [(x, y, len(s[0]), len(s)) for s, (x, y), _ in buildings().values()]
    return no_cut_trees(rows, boxes)


def gen_ecruteak(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/EcruteakCity (General + ViridianCity tilesets, as Route 37).

    Crystal's Ecruteak City read from its terrain, with FireRed houses, Mart, Gym, Pokemon Center
    and two Sprout Tower exteriors standing on Crystal's building footprints.
    """
    from gen.route37 import route37_plan
    mp = Map(ecruteak_plan(), down=(route37_plan(), 10))     # Route 37's x 0 is our x 10; Route 38 (left) is open at (0, 18-19)
    mp.build()
    for name, (src, (x, y), door) in buildings().items():
        mp.stamp(src, 0, 0, len(src[0]), len(src), x, y)
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, STARTS[0])
    for name, (_, _, door) in buildings().items():
        if door and name != 'tin_tower':
            assert (door[0], door[1] + 1) in seen, ('door cut off', name)
    for spot in [(0, 19), (39, 26), (5, 6), (3, 9), (10, 10)]:
        assert spot in seen or spot == (0, 19) and (1, 19) in seen, ('cut off', spot)
    tower_seen, _ = reach(mp.m, STARTS[1])
    assert (36, 7) in tower_seen and not tower_seen & seen
    # Route 37 is drawn below with Ecruteak's tilesets and the other way round: same pair.
    assert all(t & 0x3FF < 0x280 for row in mp.m[28:] for t in row), 'Ecruteak seam uses a secondary metatile'
    for y, grass in ((2, 0x008), (3, 0x010)):      # Crystal's way back into the Wise Trio's room
        assert mp.m[y][20] & 0x3FF == grass, ('not grass beside the Wise Trio house', y, hex(mp.m[y][20]))
        mp.m[y][20] = (GRASS_WEST_EXIT + (y - 2)) | WALK
    mp.write('EcruteakCity')
    layouts_json_upsert([layout_entry('EcruteakCity', 'LAYOUT_ECRUTEAK_CITY', mp.m,
                                      'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_ecruteak_interiors

# The Gym, the Burned Tower's two floors, the Dance Theater, the Tin Tower's entrance building and
# the Wise Trio's room, cell for cell from Crystal's collision (Crystal (x, y) is our (x, y)),
# drawn with the tower metatiles Sprout Tower added to the Pewter Gym tileset: floor, a wall of
# posts where a wall touches the floor, darkness further out, ladders, statues, exit mats.
#   Gym             the maze (x2-7, y4-13) is all darkness, floor and pit alike: the path is
#                   invisible, and a pit is a trigger that drops you back to the entrance
#   Burned Tower    Crystal's pit (10,9) is floor until the rival battle (the map script darkens it)
#   B1F             Crystal draws it as a cave inside a lower floor; only what a player reaches
#                   from the hole's landing (10,9) and the ladder (7,15) is floor
#   Dance Theater   the stage (rows 1-3) is a dais, its front a wall; you climb up at x1 and x10
INTERIORS = {  # layout: Crystal map
    'EcruteakCity_Gym': 'EcruteakGym',
    'BurnedTower_1F': 'BurnedTower1F',
    'BurnedTower_B1F': 'BurnedTowerB1F',
    'EcruteakCity_DanceTheater': 'DanceTheater',
    'EcruteakCity_TinTowerEntrance': 'EcruteakTinTowerEntrance',
    'EcruteakCity_WiseTriosRoom': 'WiseTriosRoom',
    'TinTower_1F': 'TinTower1F',      # Crystal's stairs up (10,2) are floor: the map's script draws the ladder (RAINBOW WING)
}
GYM_MAZE = {(x, y) for x in range(2, 8) for y in range(4, 14)}
# TOWER_MAT's picture as an east exit (MB_EAST_ARROW_WARP), appended to the Pewter Gym tileset: the
# tower mat (MB_SOUTH_ARROW_WARP) only takes the player out by pressing down.
TOWER_MAT_EAST = 0x2FA
PEWTER_GYM = 'data/tilesets/secondary/pewter_gym/'


def tower_mat_east() -> None:
    """Write metatile TOWER_MAT_EAST: TOWER_MAT's tiles, behaviour MB_EAST_ARROW_WARP (0x62)."""
    import struct
    from gen.common import tower_tiles_METATILE as T
    from reclamation import game
    metas, attrs = (open(game(PEWTER_GYM + f), 'rb').read() for f in ('metatiles.bin', 'metatile_attributes.bin'))
    n = TOWER_MAT_EAST - 0x280
    assert len(attrs) // 4 >= n, 'the Pewter Gym tileset shrank: move TOWER_MAT_EAST'
    mat = T['TOWER_MAT'] - 0x280
    metas = metas[:n * 16] + metas[mat * 16:mat * 16 + 16] + metas[(n + 1) * 16:]   # Clair's Gym's follow
    attr = struct.unpack('<I', attrs[mat * 4:mat * 4 + 4])[0] & ~0x1FF | 0x62
    attrs = attrs[:n * 4] + struct.pack('<I', attr) + attrs[(n + 1) * 4:]
    for f, data in (('metatiles.bin', metas), ('metatile_attributes.bin', attrs)):
        open(game(PEWTER_GYM + f), 'wb').write(data)
GYM_STATUES = [(3, 15), (6, 15)]
THEATER_PANELS = [(5, 6), (6, 6)]


def tower_room(layout: str) -> list[list[int]]:
    from gen.common import tower_tiles_METATILE as T
    from gen.unioncave import reachable, crystal_warps
    cmap = INTERIORS[layout]
    coll, _ = crystal_collision(cmap)
    w, h = max(x for x, _ in coll) + 1, max(y for _, y in coll) + 1
    # what a player reaches from the warps (B1F: from the hole's landing and the ladder)
    starts = [(10, 9), (7, 15)] if layout == 'BurnedTower_B1F' else crystal_warps(cmap)
    reach_ = reachable(coll, starts)
    cliffs = {p for p in reach_ if coll[p] == 'UP_WALL' and (p[0], p[1] - 1) in reach_}
    walk = reach_ - cliffs
    stage = {(x, y) for x in range(12) for y in (1, 2, 3)} if layout == 'EcruteakCity_DanceTheater' else set()
    solid_extra = set(GYM_STATUES if layout == 'EcruteakCity_Gym' else THEATER_PANELS if stage else [])
    walk = (walk | stage) - solid_extra      # the stage is raised: no warp reaches it under Crystal's rules, but it is floor
    # Tin Tower 1F: the walled middle is a dais the beasts stand on; Crystal's stairs up (10,2) appear
    # only with the RAINBOW WING (the map's script), so they are floor
    dais = ({(x, y) for x in range(7, 13) for y in range(5, 10) if coll[x, y] == 'FLOOR'}
            if layout == 'TinTower_1F' else set())
    stairs_hidden = {(10, 2)} if layout == 'TinTower_1F' else set()
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            c = coll[x, y]
            if (x, y) in solid_extra:
                row.append(T['TOWER_STATUE'] | SOLID)
            elif (x, y) in dais:
                row.append(T['TOWER_DAIS'] | SOLID)     # the walled dais in the middle, where the beasts wait
            elif (x, y) not in walk:
                near = any((x + dx, y + dy) in walk | dais for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                row.append((T['TOWER_POSTS'] if near else T['TOWER_VOID']) | SOLID)
            elif c == 'WARP_CARPET_RIGHT':           # the Wise Trio's way out east, to the Tin Tower's grounds
                row.append(TOWER_MAT_EAST | WALK)
            elif c.startswith('WARP_CARPET'):
                row.append(T['TOWER_MAT'] | WALK)
            elif c == 'LADDER' and (x, y) not in stairs_hidden:
                row.append(T['TOWER_LADDER'] | WALK)
            elif layout == 'EcruteakCity_Gym' and (x, y) in GYM_MAZE:
                row.append(T['TOWER_VOID'] | WALK)
            elif (x, y) in stage:
                row.append(T['TOWER_DAIS'] | WALK)
            else:
                row.append(T['TOWER_FLOOR'] | WALK)
        rows.append(row)
    return rows


def gen_ecruteak_interiors(argv: Sequence[str] = ()) -> None:
    """Generate the Ecruteak Gym, Burned Tower 1F/B1F, Dance Theater, Tin Tower entrance, Wise
    Trio's room and Tin Tower 1F layouts (Building + PewterGym tilesets, Sprout Tower's tower metatiles).
    """
    from gen.common import tower_tiles_METATILE as T, write_layout_bins
    tower_mat_east()
    for layout in INTERIORS:
        rows = tower_room(layout)
        write_layout_bins(layout, rows, [T['TOWER_VOID'] | SOLID] * 4)
        lid = 'LAYOUT_' + re.sub(r'(?<=[a-z])(?=[A-Z0-9])|_', '_', layout).upper()
        layouts_json_upsert([layout_entry(layout, lid, rows, 'gTileset_Building', 'gTileset_PewterGym')])
        print(layout, lid)


# ---------------------------------------------------------------------------------------------
# gen_eusine_sprite

# EUSINE: light brown hair, a purple suit, a red bow tie and a white cape. A repaint of FireRed's
# rich_boy sheet (purple suit and cravat, npc_blue palette: 5-7 golds, 8-A purples, B-C reds,
# D dark outline, E white, F black). Head rows: red hair -> light brown. Body: the gold cravat -> red,
# the red trousers -> purple, the gold shoes -> dark. The cape: from behind the back of the suit
# is white; from the side the half of the back behind the arm.
eusine_sprite_HAIR = {11: 6, 12: 7}
eusine_sprite_TIE = {5: 11, 6: 12}
eusine_sprite_LEGS = {12: 9, 11: 8, 7: 13, 6: 10}
eusine_sprite_CAPE = {8: 14, 9: 14, 15: 14}     # suit and black collar -> white
eusine_sprite_BODY_TOP = 21            # first row below the head (every frame)
eusine_sprite_LEGS_TOP = 27            # first trouser row (every frame)
eusine_sprite_BACK = (1, 5, 6)         # frames facing north
eusine_sprite_SIDE = (2, 7, 8)         # frames facing west; the back is on the right (x >= 8)


def eusine_sprite_build() -> list[list[list[int]]]:
    from gen.goldenrod import load_frames
    src, _ = load_frames('rich_boy')
    out = []
    for f, fr in enumerate(src):
        rows = []
        for y, row in enumerate(fr):
            new = []
            for x, p in enumerate(row):
                if y < eusine_sprite_BODY_TOP:
                    p = eusine_sprite_HAIR.get(p, p)
                elif y < eusine_sprite_LEGS_TOP:
                    p = eusine_sprite_TIE.get(p, p)
                    if f in eusine_sprite_BACK or f in eusine_sprite_SIDE and x >= 8:
                        p = eusine_sprite_CAPE.get(p, p)
                else:
                    p = eusine_sprite_LEGS.get(p, p)
                new.append(p)
            rows.append(new)
        out.append(rows)
    return out


def gen_eusine_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the EUSINE overworld sheet (9 frames, 16x32, npc_blue palette), a repaint of
    FireRed's rich_boy: graphics/object_events/pics/people/eusine.png (OBJ_EVENT_GFX_EUSINE).
    """
    import os
    from gen.goldenrod import PEOPLE, export_sprite, indices_used, print_frames, read_pal, sprite_closeup
    pal = read_pal('npc_blue')
    frames = eusine_sprite_build()
    out = os.path.join(PEOPLE, 'eusine.png')
    im, rgb = export_sprite(frames, pal, out, 'Eusine')
    sprite_closeup(rgb, tuple(pal[:3]), 'Eusine', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 11)


# ---------------------------------------------------------------------------------------------
# gen_morty_sprite

# MORTY: shoulder-length blond hair under a wide purple headband, a purple scarf, black and purple
# clothes (his HeartGold/SoulSilver colours). A repaint of our SILVER sheet (shoulder-length hair,
# black jacket, purple trousers; npc_blue palette: 5-7 golds, 8-A purples, B-C reds, D outline,
# F black): the red hair -> gold, one hair row -> the headband, Silver's red shirt at the collar ->
# the scarf. Walking frames (3-8) sit one row lower than standing ones (0-2).
morty_sprite_HAIR = {11: 5, 12: 6}
morty_sprite_BAND = {11: 8, 12: 9}
morty_sprite_SCARF = {11: 8, 12: 9}
morty_sprite_BAND_ROW = 17             # standing frames; +1 when walking
morty_sprite_SCARF_TOP = 23            # standing frames; +1 when walking
morty_sprite_SCARF_X = range(5, 11)


def morty_sprite_build() -> list[list[list[int]]]:
    from gen.goldenrod import load_frames
    src, _ = load_frames('silver')
    out = []
    for f, fr in enumerate(src):
        shift = 0 if f < 3 else 1
        rows = []
        for y, row in enumerate(fr):
            new = []
            for x, p in enumerate(row):
                if y == morty_sprite_BAND_ROW + shift:
                    p = morty_sprite_BAND.get(p, p)
                elif y >= morty_sprite_SCARF_TOP + shift and x in morty_sprite_SCARF_X:
                    p = morty_sprite_SCARF.get(p, p)
                else:
                    p = morty_sprite_HAIR.get(p, p)
                new.append(p)
            rows.append(new)
        out.append(rows)
    return out


def gen_morty_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the MORTY overworld sheet (9 frames, 16x32, npc_blue palette), a repaint of our
    SILVER sheet: graphics/object_events/pics/people/morty.png (OBJ_EVENT_GFX_MORTY).
    """
    import os
    from gen.goldenrod import PEOPLE, export_sprite, indices_used, print_frames, read_pal, sprite_closeup
    pal = read_pal('npc_blue')
    frames = morty_sprite_build()
    out = os.path.join(PEOPLE, 'morty.png')
    im, rgb = export_sprite(frames, pal, out, 'Morty')
    sprite_closeup(rgb, tuple(pal[:3]), 'Morty', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 11)
