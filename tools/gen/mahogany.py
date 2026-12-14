"""Route 42, Mahogany Town, Route 43 and the Lake of Rage generator: Crystal's maps cell for cell."""
from collections.abc import Sequence
from gen.cianwood import sea_plan, surf_reach
from gen.common import SOLID, WALK, gate_ew, layout_entry, layouts_json_upsert, load, no_cut_trees, reach, shore_lips, viridian, write_layout_bins
from gen.olivine import SeaMap, boxes, house4, part, stamp_all
from tbd import crystal_collision


def cells(cmap: str, kind: str) -> list[tuple[int, int]]:
    """Every cell of Crystal's map CMAP with collision KIND (CAVE, CUT_TREE, ...)."""
    return sorted(p for p, c in crystal_collision(cmap)[0].items() if c == kind)


def gate_ns(mp: SeaMap, x: int, y: int) -> None:
    """Route 5's north-south gate building, 6x8: entry tiles (x+2, y) (x+3, y) along its top (walk
    south into them), its door (x+2, y+6) (x+3, y+6) at the bottom (walk north into it), and the
    walkway below the door, row y+7."""
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, x, y)


# General's rock mound (Route 33's Union Cave entrance), 3x3, with rock where its cave door
# would be: Mt. Mortar's middle mouth, shut until the rest of the mountain is built.
MOUND = [[0x068, 0x069, 0x06A], [0x070, 0x071, 0x072], [0x078, 0x079, 0x07A]]


def mound(mp: SeaMap, x: int, y: int) -> None:
    """The shut mound with its middle bottom cell at (x, y), where Crystal's cave mouth is."""
    mp.stamp([[t | SOLID for t in row] for row in MOUND], 0, 0, 3, 3, x - 1, y - 2)


def no_single_ledges(rows: list[str], boxes: Sequence[tuple[int, int, int, int]] = ()) -> list[str]:
    """A ledge cell with no ledge beside it (FireRed draws ledges at least two wide, with ends) is
    a bush. Cells under a building to be stamped (BOXES: x, y, w, h) count as no ledge."""
    inside = lambda x, y: any(x0 <= x < x0 + w and y0 <= y < y0 + h for x0, y0, w, h in boxes)
    is_ledge = lambda x, y: 0 <= x < len(rows[y]) and rows[y][x] == 'v' and not inside(x, y)
    return [''.join('F' if c == 'v' and (inside(x, y) or not (is_ledge(x - 1, y) or is_ledge(x + 1, y))) else c
                    for x, c in enumerate(row)) for y, row in enumerate(rows)]


def write(mp: SeaMap, name: str, lid: str) -> None:
    mp.write(name)
    layouts_json_upsert([layout_entry(name, lid, mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_route42

# Route 42 (60x18): the road east from Ecruteak, crossed by Surf (three ponds), to Mahogany.
# Crystal's gate to Ecruteak (a separate map entered at Route 42's (0,8-9)) is FireRed's east-west
# gate (Route 8's, 8x6) at x0-7, y5-10, as on Route 38: its west face (0,8) on the edge, where
# Ecruteak's road comes in (Route 42's y 8 is Ecruteak's y 26), its east face (7,8). Crystal's
# route sign (4,10) is under the gate: it moves to (8,10); the Mt. Mortar sign (7,5) to (8,5).
# The gate's roof shuts the little ledge (6,4) above it: its ULTRA BALL moves to (4,12).
# Mt. Mortar's left and right mouths are rock mounds with a cave door; the middle one is shut until
# the mountain's second part is built (Crystal's mountain above them is trees). The Cut tree (24,13) is an object, the way into Suicune's pocket. The
# meadow below the cliffs in the south-east is reached in Crystal only from Mahogany's cliff top
# (UP_WALL edges all round): it is trees here, as Mahogany's cliffs are.
R42_GATE = (0, 5)
R42_SIGNS = [(8, 10), (8, 5), (45, 9), (54, 8)]
R42_CUT = [(24, 13)]
R42_OPEN = [(10, 5), (46, 7)]


def route42_plan() -> list[str]:
    gx, gy = R42_GATE
    caves = cells('Route42', 'CAVE')
    rows = sea_plan('Route42', [(gx + 8, gy + 3)], R42_SIGNS, caves, R42_CUT + [(gx + 8, gy + 3), (gx + 9, gy + 3)])
    return shore_lips(no_cut_trees([''.join(r) for r in rows], [(gx, gy, 8, 6)] + [(x - 1, y - 2, 3, 3) for x, y in caves]))


def gen_route42(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route42 (General + ViridianCity tilesets, as Route 38)."""
    mp = SeaMap(route42_plan())
    mp.build()
    gate_ew(mp, *R42_GATE)
    for x, y in cells('Route42', 'CAVE'):
        mound(mp, x, y)
        if (x, y) in R42_OPEN:
            mp.m[y][x] = WALK | 0x0A9               # MB_CAVE_DOOR
    for row in mp.plan:
        print(row)
    gx, gy = R42_GATE
    seen = surf_reach(mp.m, (gx + 8, gy + 3))
    for spot in [(59, 5), (4, 12), (33, 8), (40, 9), (51, 10), (47, 9), (24, 14), (26, 16),
                 (10, 6), (28, 10), (46, 8)]:                    # mouths: the cells in front of them
        assert spot in seen, ('cut off', spot)
    write(mp, 'Route42', 'LAYOUT_ROUTE42')


# ---------------------------------------------------------------------------------------------
# gen_mahogany

# Mahogany Town (20x18) on Crystal's footprints, as Olivine: the souvenir shop and the RED
# GYARADOS speech house are Viridian's green house cut to 4 wide, Viridian's Gym and Pokemon
# Center. Crystal's Route 43 gate is half in this map: here the road runs on to the top edge, and
# the gate building stands at Route 43's south end. Crystal's Gym sign (3,13) is under our wider
# Gym: it moves to (9,13). The Fisher stands in front of the Gym's door (6,13) until the Rocket
# Hideout is cleared.
MAHOGANY_SIGNS = [(1, 5), (9, 7), (9, 13)]
MAHOGANY_NORTH_ROAD = [(9, 0), (10, 0), (9, 1), (10, 1)]


def mahogany_buildings() -> dict:
    h = house4()
    gym = [r[:] for r in part(viridian(), 33, 6, 6, 5)]      # door (3, 4)
    center = [[0x17B | WALK, 0x17C | WALK, 0x17D | WALK, 0x17E | WALK, 0x17F | WALK]] + \
        part(viridian(), 24, 23, 5, 4)              # door (2, 4)
    return {
        'mart': (h, (10, 4), (11, 7)),
        'speech_house': (h, (16, 4), (17, 7)),
        'gym': (gym, (3, 9), (6, 13)),
        'pokemon_center': (center, (13, 9), (15, 13)),
    }


def mahogany_plan() -> list[str]:
    rows = sea_plan('MahoganyTown', [(10, 9)], MAHOGANY_SIGNS, walk=MAHOGANY_NORTH_ROAD)
    b = boxes(mahogany_buildings())
    return no_single_ledges(no_cut_trees([''.join(r) for r in rows], b), b)


def gen_mahogany(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/MahoganyTown (General + ViridianCity tilesets, as Olivine)."""
    mp = SeaMap(mahogany_plan(), up=(route43_plan(), 0), right=(route44_plan(), 0))
    mp.build()
    stamp_all(mp, mahogany_buildings())
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (10, 9))
    for name, (_, _, door) in mahogany_buildings().items():
        if door:
            assert (door[0], door[1] + 1) in seen, ('door cut off', name)
    for spot in [(0, 5), (19, 8), (9, 0), (6, 14), (16, 15)]:
        assert spot in seen, ('cut off', spot)
    write(mp, 'MahoganyTown', 'LAYOUT_MAHOGANY_TOWN')


# ---------------------------------------------------------------------------------------------
# gen_route43

# Route 43 (20x54): north from Mahogany to the Lake of Rage. Crystal's two gates are FireRed's
# north-south gate (Route 5's, 6x8): the Mahogany gate at x7-12, y46-53 (its walkway leads onto
# Mahogany's road), and the toll gate (Team Rocket's) at x14-19, y30-37. The way around the toll
# gate, west through the tall grass, stays as in Crystal. The toll gate sits a row lower than
# Crystal's building, so the MAX ETHER's pocket is opened from the north at (12-13,29), and the
# trainer tips sign (16,38), now in front of its door, moves to (18,38). Crystal's route sign
# (11,49) is under the Mahogany gate: it moves to (12,45). The Cut tree (2,28) is an object; behind
# it, a PERSIM BERRY ball where Crystal's fruit tree is.
R43_SIGNS = [(13, 3), (12, 45), (18, 38)]
R43_MAHOGANY_GATE = (7, 46)
R43_TOLL_GATE = (14, 30)
R43_CUT = [(2, 28)]


def route43_plan() -> list[str]:
    rows = sea_plan('Route43', [(9, 45), (0, 0), (10, 0)], R43_SIGNS,
                    walk=R43_CUT + [(12, 29), (13, 29), (16, 38)])
    return shore_lips(no_cut_trees([''.join(r) for r in rows], [(*R43_MAHOGANY_GATE, 6, 8), (*R43_TOLL_GATE, 6, 8)]))


def gen_route43(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route43 (General + ViridianCity tilesets)."""
    mp = SeaMap(route43_plan(), up=(lake_plan(), -10), down=(mahogany_plan(), 0))
    mp.build()
    gate_ns(mp, *R43_MAHOGANY_GATE)
    gate_ns(mp, *R43_TOLL_GATE)
    for row in mp.plan:
        print(row)
    seen = surf_reach(mp.m, (9, 45))      # the berry pocket is reached across the pond
    mx, my = R43_MAHOGANY_GATE
    tx, ty = R43_TOLL_GATE
    for spot in [(0, 0), (10, 0), (19, 8), (mx + 2, my - 1), (tx + 2, ty - 1), (tx + 2, ty + 7), (12, 32),
                 (13, 5), (13, 21), (14, 8), (5, 16), (9, 26), (13, 41), (1, 27)]:
        assert spot in seen, ('cut off', spot)
    write(mp, 'Route43', 'LAYOUT_ROUTE43')


# ---------------------------------------------------------------------------------------------
# gen_lake_of_rage

# The Lake of Rage (40x36): the lake, its shores, the woods west of it (behind Cut trees, objects
# here). Route 43 connects below (Route 43's x 0 is the lake's x 10). The Hidden Power house and
# the fishing guru's house are Viridian's green house cut to 4 wide.
LAKE_SIGNS = [(21, 27), (25, 31)]


def lake_buildings() -> dict:
    h = house4()
    return {'hidden_power_house': (h, (6, 0), (7, 3)), 'magikarp_house': (h, (26, 28), (27, 31))}


def lake_plan() -> list[str]:
    rows = sea_plan('LakeOfRage', [(19, 35), (10, 35)], LAKE_SIGNS, walk=cells('LakeOfRage', 'CUT_TREE'))
    return shore_lips(no_single_ledges(no_cut_trees([''.join(r) for r in rows], boxes(lake_buildings()))))


def gen_lake_of_rage(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/LakeOfRage (General + ViridianCity tilesets)."""
    mp = SeaMap(lake_plan(), down=(route43_plan(), 10))
    mp.build()
    stamp_all(mp, lake_buildings())
    for row in mp.plan:
        print(row)
    # the woods west of the lake are reached from Route 43's west lane, (10,35)
    seen = surf_reach(mp.m, (19, 35)) | surf_reach(mp.m, (10, 35))
    for name, (_, _, (x, y)) in lake_buildings().items():
        assert (x, y + 1) in seen, ('door cut off', name)
    for spot in [(18, 22), (21, 29), (30, 24), (5, 15), (37, 7), (36, 14), (4, 5), (8, 10), (34, 2), (10, 35)]:
        assert spot in seen, ('cut off', spot)
    write(mp, 'LakeOfRage', 'LAYOUT_LAKE_OF_RAGE')


# ---------------------------------------------------------------------------------------------
# gen_mahogany_gym

# Pryce's Gym (10x19): Crystal's ice floor cell for cell, in Icefall Cave's look (General +
# SeafoamIslands, the only tileset with FireRed's sliding ice, MB_ICE). Ice slides the player until
# a floor cell or a rock stops them, as in Crystal. Crystal's two rows of wall at the top are the
# cave's wall face; its pillars are rocks in the ice; its exit mat (4,17) (5,17) is the cave's south
# exit (MB_SOUTH_ARROW_WARP). Below it, one more row (y18, not in Crystal) is the cave's bottom wall
# with Icefall Cave's patch of daylight under the exit, so the way out shows (the project owner
# found no clear exit).
GYM_WALL, GYM_LIGHT = 0x289, [0x2C8, 0x2C9, 0x2C9, 0x2CA]  # the light spans x3-6, under the exit
GYM_ICE, GYM_FLOOR, GYM_ROCK, GYM_FACE, GYM_EXIT, GYM_TOP = 0x34B, 0x281, 0x33F, 0x299, 0x287, 0x291
# Crystal's ice runs to both side edges, where FireRed would show the border (the rock top, plain
# white like snow). One more column of rock on each side (GYM_PAD: every x is Crystal's plus one)
# gives the room side walls as the Seafoam Islands have: a rim facing the ice, its corners where it
# meets the top wall's foot and the bottom wall, the rock top beyond.
GYM_PAD = 1
GYM_SIDE = {'w': (0x292, 0x29B, 0x2A3), 'e': (0x290, 0x29C, 0x2A4)}   # (rim, corner under the top wall, corner on the bottom wall)


def gen_mahogany_gym(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/MahoganyGym (General + SeafoamIslands tilesets)."""
    col = crystal_collision('MahoganyGym')[0]
    w, h = 10, 18
    tile = {'ICE': GYM_ICE | WALK, 'FLOOR': GYM_FLOOR | WALK, 'WARP_CARPET_DOWN': GYM_EXIT | WALK}
    rows = [[(GYM_FACE | SOLID) if y < 2 else tile.get(col[x, y], GYM_ROCK | SOLID) for x in range(w)]
            for y in range(h)]
    rows.append([(GYM_LIGHT[x - 3] if 3 <= x <= 6 else GYM_WALL) | SOLID for x in range(w)])
    for y, row in enumerate(rows):          # the side walls
        k = 0 if 2 <= y < h else 1 if y == 1 else 2 if y == h else None
        rows[y] = ([SOLID | (GYM_TOP if k is None else GYM_SIDE['w'][k])] * GYM_PAD + row
                   + [SOLID | (GYM_TOP if k is None else GYM_SIDE['e'][k])] * GYM_PAD)
    for row in rows:
        print(' '.join('%03x%s' % (b & 0x3FF, '#' if b & SOLID else ' ') for b in row))
    write_layout_bins('MahoganyGym', rows, [GYM_TOP | SOLID] * 4)
    layouts_json_upsert([layout_entry('MahoganyGym', 'LAYOUT_MAHOGANY_GYM', rows, 'gTileset_General',
                                      'gTileset_SeafoamIslands')])


# ---------------------------------------------------------------------------------------------
# gen_mahogany_mart_tiles

# The souvenir shop's hidden stairs (Crystal's (7,3), behind the counter staff): FireRed's Mart
# tileset has none, so the Rocket Hideout's stairwell is appended to it. Six of the Building
# metatiles FireRed's hideout draws its stairs down with (their tiles are SilphCo's, palette 12;
# Mart has no palette 12, so SilphCo's is copied in), and a Mart floor that warps when walked
# right off (MB_DOWN_RIGHT_STAIR_WARP). The shop opens them over its fridge (x7-9, y0-2) with
# setmetatile once Lance uncovers them (MART_STAIRS: cell -> metatile, solid).
mart_tiles_ORIG_TILES, mart_tiles_ORIG_METATILES = 48, 67
MART_STAIRS_FROM = [0x256, 0x257, 0x25E, 0x25F, 0x266, 0x267]          # Building metatiles
MART_STAIRS_ENTRY = 0x280 + mart_tiles_ORIG_METATILES + len(MART_STAIRS_FROM)
_s = {m: 0x280 + mart_tiles_ORIG_METATILES + i for i, m in enumerate(MART_STAIRS_FROM)}
MART_STAIRS = {(7, 0): (0x287, True), (7, 1): (MART_STAIRS_ENTRY, False), (7, 2): (0x284, False),
               (8, 0): (_s[0x256], True), (9, 0): (_s[0x257], True), (8, 1): (_s[0x25E], True),
               (9, 1): (_s[0x25F], True), (8, 2): (_s[0x266], True), (9, 2): (_s[0x267], True)}


def gen_mahogany_mart_tiles(argv: Sequence[str] = ()) -> None:
    """Append the hidden stairs to pokeTBD/data/tilesets/secondary/mart (and its palette 12)."""
    import os, shutil, struct
    from PIL import Image
    from gen.common import append_tileset
    from tbd import GAME
    ts = lambda d: os.path.join(GAME, 'data/tilesets', d)
    u = lambda path, f: struct.unpack('<%d%s' % (os.path.getsize(path) // struct.calcsize(f), f), open(path, 'rb').read())
    bmeta = u(ts('primary/building/metatiles.bin'), 'H')
    battr = u(ts('primary/building/metatile_attributes.bin'), 'I')
    src = Image.open(ts('secondary/condominiums/tiles.png'))       # SilphCo's tiles
    px = src.load()
    tiles, metas, attrs, seen = [], [], [], {}
    for m in MART_STAIRS_FROM:
        for e in bmeta[m * 8:m * 8 + 8]:
            t = e & 0x3FF
            if t >= 640:
                assert e >> 12 == 12, (hex(m), hex(e))            # SilphCo's palette 12 only
                if t not in seen:
                    seen[t] = 640 + mart_tiles_ORIG_TILES + len(tiles)
                    k = t - 640
                    tiles.append([[px[(k % 16) * 8 + x, (k // 16) * 8 + y] for x in range(8)] for y in range(8)])
                e = (e & ~0x3FF) | seen[t]
            metas.append(e)
        attrs.append(battr[m])
    mmeta = u(ts('secondary/mart/metatiles.bin'), 'H')
    mattr = u(ts('secondary/mart/metatile_attributes.bin'), 'I')
    floor = 0x284 - 0x280                                          # the shop's plain floor
    metas += list(mmeta[floor * 8:floor * 8 + 8])
    attrs.append((mattr[floor] & ~0x1FF) | 0x6E)                   # MB_DOWN_RIGHT_STAIR_WARP
    append_tileset(ts('secondary/mart'), mart_tiles_ORIG_TILES, mart_tiles_ORIG_METATILES, tiles, metas, attrs)
    shutil.copyfile(ts('secondary/condominiums/palettes/12.pal'), ts('secondary/mart/palettes/12.pal'))
    print('appended %d tiles, %d metatiles; stairs entry metatile 0x%X' % (len(tiles), len(attrs), MART_STAIRS_ENTRY))


# ---------------------------------------------------------------------------------------------
# gen_route44

# Route 44 (60x18): east from Mahogany to the Ice Path and Blackthorn, Crystal's terrain. The Ice
# Path's mouth (56,7) is General's 3x3 rock mound with its cave door. As in Crystal, Blackthorn is
# reached only through the Ice Path: the route's east strip (beyond the cliffs) belongs to
# Blackthorn's side and is trees here. Crystal's fruit tree (9,5) is a bush (no berry trees yet).
R44_SIGNS = [(53, 7), (6, 10)]                  # Crystal's Ice Path and route signs
R44_ICE_PATH = (56, 7)
ICE_PATH_MOUND = [[0x068, 0x069, 0x06A], [0x070, 0x071, 0x072], [0x078, 0x0A9, 0x07A]]


def route44_plan() -> list[str]:
    rows = sea_plan('Route44', [(0, 8)], R44_SIGNS, [R44_ICE_PATH, (9, 5)])
    x, y = R44_ICE_PATH
    return shore_lips(no_cut_trees([''.join(r) for r in rows], [(x - 1, y - 2, 3, 3)]))


def gen_route44(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route44 (General + ViridianCity tilesets, as Route 42)."""
    mp = SeaMap(route44_plan(), left=(mahogany_plan(), 0))
    mp.build()
    x, y = R44_ICE_PATH
    mp.stamp([[t | (WALK if t == 0x0A9 else SOLID) for t in row] for row in ICE_PATH_MOUND], 0, 0, 3, 3, x - 1, y - 2)
    for row in mp.plan:
        print(row)
    seen = surf_reach(mp.m, (0, 8))
    for spot in [(x, y + 1), (53, 14), (30, 8), (6, 11)]:
        assert spot in seen, ('cut off', spot)
    assert not any((59, yy) in seen for yy in range(18)), 'Blackthorn is reachable'
    write(mp, 'Route44', 'LAYOUT_ROUTE44')
