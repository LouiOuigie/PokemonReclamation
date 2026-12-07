"""Routes 38 and 39, Olivine City and the Olivine Lighthouse generator."""
import re
from collections.abc import Sequence
from gen.common import SOLID, WALK, WATER, Map, gate_ew, layout_entry, layouts_json_upsert, no_cut_trees, reach, shore_lips, viridian
from tbd import crystal_collision, crystal_terrain

# ---------------------------------------------------------------------------------------------
# terrain_plan

# Crystal's maps cell for cell (Crystal (x, y) is our (x, y)), read from their terrain as Route 37
# and Ecruteak: walkable is grass, tall grass stays tall grass, solid is a 2x2 tree where a whole
# one fits, else a bush; a solid block out in the sea is a sea rock. Crystal flags a ledge on the cell
# you stand on before the hop, FireRed on the cell you hop over, so each Crystal ledge becomes
# ground and the solid cell beyond it in the hop's direction becomes the ledge ('v' down, '<' west,
# '>' east). A corner ledge (Crystal's HOP_DOWN_LEFT/RIGHT) hops down where it ends a row of down
# ledges, else sideways. Walkable cells nobody reaches are scenery: solid.
HOP = {'DOWN': (0, 1, 'v'), 'LEFT': (-1, 0, '<'), 'RIGHT': (1, 0, '>')}


def terrain_plan(cmap: str, starts: list[tuple[int, int]], signs: Sequence[tuple[int, int]] = (),
                 solid: Sequence[tuple[int, int]] = (), walk: Sequence[tuple[int, int]] = ()) -> list[str]:
    kind = dict(crystal_terrain(cmap))
    coll, _ = crystal_collision(cmap)
    W, H = max(x for x, _ in kind) + 1, max(y for _, y in kind) + 1
    hops = {p: c[4:] for p, c in coll.items() if c.startswith('HOP_')}
    downs = {(x, y + 1) for (x, y), d in hops.items() if d == 'DOWN'}
    for (x, y), d in hops.items():
        kind[x, y] = 'walk'
        if d.startswith('DOWN_'):
            side = d[5:]
            d = 'DOWN' if (x - 1, y + 1) in downs or (x + 1, y + 1) in downs else side
        dx, dy, letter = HOP[d]
        q = (x + dx, y + dy)
        assert kind[q] == 'solid', ('ledge without a drop', cmap, x, y, d)
        kind[q] = letter
    for p in list(signs) + list(solid):
        kind[p] = 'solid'
    for p in walk:
        kind[p] = 'walk'
    seen, todo = set(starts), list(starts)
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in kind and kind[q] != 'solid' and q not in seen:
                seen.add(q)
                todo.append(q)
    for p in kind:
        if p not in seen and kind[p] != 'water':
            kind[p] = 'solid'
    is_solid = lambda x, y: kind.get((x, y), 'solid') == 'solid'

    def rock(bx: int, by: int) -> bool:
        """A 2x2 block out in the sea (water along three of its four sides) is a sea rock; solid
        blocks on the shore stay trees and bushes."""
        sides = [[(bx + i, by - 1) for i in (0, 1)], [(bx + i, by + 2) for i in (0, 1)],
                 [(bx - 1, by + j) for j in (0, 1)], [(bx + 2, by + j) for j in (0, 1)]]
        return sum(any(kind.get(q) == 'water' for q in side) for side in sides) >= 3
    rows = []
    for y in range(H):
        row = ''
        for x in range(W):
            bx, by = x & ~1, y & ~1
            k = kind[x, y]
            if (x, y) in signs:
                row += 'S'
            elif k in ('v', '<', '>'):
                row += k
            elif k == 'water':
                row += '~'
            elif not is_solid(x, y):
                row += '"' if k == 'grass' else '.'
            elif rock(bx, by):
                row += 'R'
            elif all(is_solid(bx + i, by + j) and (bx + i, by + j) not in signs for i in (0, 1) for j in (0, 1)):
                row += 'T'
            else:
                row += 'F'
        rows.append(row)
    return rows


class SeaMap(Map):
    """Map with sea rocks and whirlpools, counted as sea by the shore drawing: each 'R' is our
    one-cell rock (SMALL_ROCK, cut from General's 2x2 sea rock, ROCK; Crystal's breakwaters and
    buoy lines are rows of single rocks, and the 2x2 rock's dark square of shallows looks pasted
    onto Johto's lighter sea), each 'W' our whirlpool (WHIRLPOOL, solid until HM09 Whirlpool)."""
    ROCK = ((0x1CB, 0x1CC), (0x1D3, 0x1D4))

    def land(self, x: int, y: int) -> bool:
        return self.at(x, y, '~') not in '~RW'

    def cell(self, x: int, y: int) -> int:
        if self.at(x, y) == 'R':
            return SMALL_ROCK | SOLID
        if self.at(x, y) == 'W':
            return WHIRLPOOL | SOLID
        return super().cell(x, y)


def house4() -> list[list[int]]:
    from gen.ecruteak import house4 as h
    return h()


def house4_shut() -> list[list[int]]:
    from gen.ecruteak import house4_shut as h
    return h()


def part(src: list[list[int]], x: int, y: int, w: int, h: int) -> list[list[int]]:
    return [r[x:x + w] for r in src[y:y + h]]


def stamp_all(mp: Map, buildings: dict) -> None:
    for name, (src, (x, y), door) in buildings.items():
        mp.stamp(src, 0, 0, len(src[0]), len(src), x, y)


def boxes(buildings: dict) -> list[tuple[int, int, int, int]]:
    return [(x, y, len(s[0]), len(s)) for s, (x, y), _ in buildings.values()]


# ---------------------------------------------------------------------------------------------
# gen_route38

# Route 38 (40x18). Crystal's gate to Ecruteak stands at the east end; here it is FireRed's
# east-west gate (Route 8's, 8x6) at x32-39, y5-10: its west face (32,8) leads in, its east face
# (39,8) out to Ecruteak, which connects beside it (Ecruteak's road, y18, is our y8). Crystal's
# route sign (33,7) is under the gate: it moves to (30,7). Crystal's fruit tree is left out.
R38_GATE = (32, 5)
R38_SIGNS = [(30, 7), (5, 13)]


def route38_plan() -> list[str]:
    gx, gy = R38_GATE
    rows = terrain_plan('Route38', [(0, 8)], R38_SIGNS,
                        walk=[(gx - 1, gy + 3), (gx - 2, gy + 3)])
    return no_cut_trees(rows, [(gx, gy, 8, 6)])


def gen_route38(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route38 (General + ViridianCity tilesets, as Route 37).

    Crystal's Route 38 read from its terrain, its ledges turned to face the way they hop, and
    FireRed's east-west gate at the Ecruteak end.
    """
    mp = SeaMap(route38_plan())
    mp.build()
    gate_ew(mp, *R38_GATE)
    for row in mp.plan:
        print(row)
    gx, gy = R38_GATE
    seen, _ = reach(mp.m, (0, 8))
    for spot in [(gx - 1, gy + 3), (24, 5), (5, 8), (12, 16)]:     # the west pockets are reached from Route 39
        assert spot in seen, ('cut off', spot)
    mp.write('Route38')
    layouts_json_upsert([layout_entry('Route38', 'LAYOUT_ROUTE38', mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_route39

# Route 39 (20x36): Moomoo Farm's barn (door (1,3)) and farmhouse (door (5,3)) are Viridian's green
# house cut to 4 wide, as Ecruteak's; the paddock below them; Olivine connects below (Route 39's
# x 0 is Olivine's x 10). Crystal's fruit tree is left out.
R39_SIGNS = [(5, 31), (9, 5), (15, 7)]


def route39_buildings() -> dict:
    h = house4()
    return {'barn': (h, (0, 0), (1, 3)), 'farmhouse': (h, (4, 0), (5, 3))}


def route39_plan() -> list[str]:
    rows = terrain_plan('Route39', [(19, 8), (10, 35)], R39_SIGNS)
    return no_cut_trees(rows, boxes(route39_buildings()))


def gen_route39(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route39 (General + ViridianCity tilesets, as Route 38)."""
    mp = SeaMap(route39_plan(), down=(olivine_plan(), -10))
    mp.build()
    stamp_all(mp, route39_buildings())
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (19, 8))
    for name, (_, _, (x, y)) in route39_buildings().items():
        assert (x, y + 1) in seen, ('door cut off', name)
    for spot in [(10, 35), (5, 12), (13, 30), (12, 18)]:
        assert spot in seen, ('cut off', spot)
    mp.write('Route39')
    layouts_json_upsert([layout_entry('Route39', 'LAYOUT_ROUTE39', mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_olivine

# Olivine City (40x36) on Crystal's footprints, as Ecruteak: Viridian's Gym, Mart and Pokemon
# Center, Viridian's green house cut to 4 wide for the four houses (its top row is walkable roof,
# so the Good Rod house leaves the street above it one row wide), the Port building shut (the
# ship isn't sailing yet; its walkway ends at a sign), and the Lighthouse, our own tiles
# (gen_lighthouse_tiles) on Crystal's tower x28-31, y14-27, door (29,27). Route 40 connects west
# (Route 40's y 0 is Olivine's y 18).
OLIVINE_SIGNS = [(17, 11), (20, 24), (7, 11), (30, 28), (14, 21), (20, 17)]
LIGHTHOUSE = (28, 14, 4, 14)          # x, y, w, h; the door is (29, 27)


def olivine_buildings() -> dict:
    h = house4()
    port = [r[:] for r in house4_shut()]
    port[0] = [(v & 0x3FF) | SOLID for v in port[0]]     # nothing behind it to walk to
    mart = part(viridian(), 34, 16, 4, 4)           # door (2, 3); (1, 3) is its MART sign
    gym = part(viridian(), 33, 6, 6, 5)             # door (3, 4)
    center = [[0x17B | WALK, 0x17C | WALK, 0x17D | WALK, 0x17E | WALK, 0x17F | WALK]] + \
        part(viridian(), 24, 23, 5, 4)              # door (2, 4)
    return {
        'gym': (gym, (7, 7), (10, 11)),
        'tims_house': (h, (24, 8), (25, 11)),
        'punishment_house': (h, (28, 8), (29, 11)),
        'good_rod_house': (h, (12, 12), (13, 15)),
        'mart': (mart, (18, 14), (20, 17)),
        'cafe': (h, (6, 18), (7, 21)),
        'pokemon_center': (center, (11, 17), (13, 21)),
        'port': (port, (18, 28), None),
        'lighthouse': (lighthouse_stamp(), LIGHTHOUSE[:2], (29, 27)),
    }


def lighthouse_stamp() -> list[list[int]]:
    """The Lighthouse from our own metatiles (gen_lighthouse_tiles), solid but for its door."""
    _, _, w, h = LIGHTHOUSE
    rows = [[(lighthouse_FIRST + y * w + x) | SOLID for x in range(w)] for y in range(h)]
    rows[-1][1] = (lighthouse_FIRST + (h - 1) * w + 1) | WALK
    return rows


# ---------------------------------------------------------------------------------------------
# gen_lighthouse_tiles

# FireRed has no lighthouse, so the Olivine Lighthouse is drawn here, 4x14 cells (64x224 px), with
# the General tileset's palette 2 (whites, blue-greys, browns, reds, a blue) and appended to the
# Viridian City tileset as 56 metatiles, row by row: a red-capped lantern with its light on (the top
# two rows, on the top layer over the sea the map would have there, shore and all: the plan has
# water under the lantern, and the lantern leaves the top 8 pixels free for the shore's rocky lip),
# a white brick tower with two windows on each of its five floors, and a stone base, a floor high,
# with a wooden door (a warp door without an opening animation: FireRed skips it for doors it has
# no frames for). After them comes SMALL_ROCK, a one-cell sea rock: the middle of General's 2x2
# rock (its four inner 8x8 tiles) over open sea, without the big rock's dark ring; then WHIRLPOOL,
# a dark blue spiral with white foam on the top layer over open sea (whirlpool_pixels).
lighthouse_TS = 'pokeTBD/data/tilesets/secondary/viridian_city'
lighthouse_ORIG_TILES, lighthouse_ORIG_METATILES = 112, 95
lighthouse_FIRST = 0x280 + lighthouse_ORIG_METATILES
lighthouse_PAL = 2
lighthouse_SEA = 0x12B                 # General's open water, under SMALL_ROCK
MB_WARP_DOOR = 0x69
MB_WHIRLPOOL = 0x14                    # HM09 Whirlpool calms it (src/fldeff_whirlpool.c)
SMALL_ROCK = lighthouse_FIRST + 4 * 14
WHIRLPOOL = SMALL_ROCK + 1
WHIRLPOOL_PAL = 3                      # General's palette 3: whites and sea blues
LANTERN = [(x, y) for y in (14, 15) for x in range(28, 32)]   # map cells under the lantern rows


def lighthouse_pixels() -> list[list[int]]:
    """The 64x224 picture as General palette 2 indices (0 = transparent, beside the lantern)."""
    W, H = 64, 224
    px = [[0] * W for _ in range(H)]

    def box(x0: int, y0: int, x1: int, y1: int, c: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[y][x] = c
    # the lantern (y 8-31): a red cap, its rim, the glass room with the light, the gallery and its
    # railing
    for y, (x0, x1, c) in enumerate([(26, 37, 14), (22, 41, 13), (18, 45, 13), (16, 47, 12)], 8):
        box(x0, y, x1, y, c)
    box(14, 12, 49, 12, 7)
    box(16, 13, 47, 21, 10)
    box(24, 14, 39, 20, 1)
    for x in (16, 23, 31, 32, 40, 47):
        box(x, 13, x, 21, 6)
    box(8, 22, 55, 22, 7)
    box(6, 23, 57, 31, 3)
    box(6, 23, 57, 23, 5)
    for x in range(8, 57, 4):
        box(x, 24, x, 29, 5)
    box(6, 30, 57, 31, 6)
    # the tower: outline, a lit left edge, bricks, a shaded right edge; two windows each floor
    box(0, 32, 63, 191, 2)
    for y in range(32, 192):
        if (y - 32) % 8 == 7:
            box(4, y, 59, y, 3)
        else:
            for x in range(4 + ((y - 32) // 8 % 2) * 8, 60, 16):
                px[y][x] = 3
    box(0, 32, 1, 191, 7)
    box(2, 32, 3, 191, 1)
    box(60, 32, 61, 191, 4)
    box(62, 32, 63, 191, 7)
    for f in range(32, 192, 32):
        box(0, f, 63, f + 1, 4)
        for wx in (12, 40):
            box(wx, f + 10, wx + 11, f + 23, 7)
            box(wx + 2, f + 12, wx + 9, f + 21, 15)
            box(wx + 2, f + 12, wx + 9, f + 13, 2)
            box(wx + 2, f + 16, wx + 9, f + 16, 7)
    # the base (y 192-223): blue-grey stone blocks under a ledge, and the door in the second column
    box(0, 192, 63, 223, 4)
    box(0, 192, 63, 193, 6)
    for k, y in enumerate(range(199, 224, 6)):
        box(0, y, 63, y, 5)
        for x in range(4 + (k % 2) * 8, 64, 16):
            box(x, y - 5, x, y - 1, 5)
    box(0, 192, 1, 223, 7)
    box(62, 192, 63, 223, 7)
    box(17, 200, 30, 223, 7)
    box(19, 202, 28, 223, 8)
    for x in (21, 24, 27):
        box(x, 203, x, 223, 9)
    box(26, 212, 26, 213, 10)
    return px


def whirlpool_pixels() -> list[list[int]]:
    """16x16 in General palette 3, 0 = the sea showing through: three dark blue spiral arms over
    mid blue, edged with light blue and white foam towards the rim, a dark eye."""
    import math
    px = [[0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            if r > 7.6:
                continue
            if r < 1.6:
                px[y][x] = 14
                continue
            f = (math.atan2(dy, dx) / (2 * math.pi) * 3 + r / 4.5) % 1
            px[y][x] = 14 if f < 0.38 else 13 if f < 0.52 else (1 if r > 5 else 10) if f < 0.68 else 12 if r < 6.6 else 0
    return px


def gen_lighthouse_tiles(argv: Sequence[str] = ()) -> None:
    """Append the Olivine Lighthouse's 56 metatiles, SMALL_ROCK, WHIRLPOOL and two GRASS_WEST_EXIT to the
    Viridian City tileset (after its own 95 metatiles and 112 tiles) and write renders/Lighthouse.png."""
    import struct
    from gen.common import append_tileset
    from PIL import Image
    px = lighthouse_pixels()
    lx, ly, w, h = LIGHTHOUSE
    gen = open('pokeTBD/data/tilesets/primary/general/metatiles.bin', 'rb').read()
    gen_attrs = open('pokeTBD/data/tilesets/primary/general/metatile_attributes.bin', 'rb').read()
    entries = lambda m: list(struct.unpack_from('<8H', gen, m * 16))
    mp = SeaMap(olivine_plan(), up=(route39_plan(), 10))
    mp.build()
    tiles, metas, attrs = [], [], []
    for cy in range(h):
        for cx in range(w):
            refs = []
            for q in range(4):
                x0, y0 = cx * 16 + (q % 2) * 8, cy * 16 + (q // 2) * 8
                refs.append((0x280 + lighthouse_ORIG_TILES + len(tiles)) | lighthouse_PAL << 12)
                tiles.append([row[x0:x0 + 8] for row in px[y0:y0 + 8]])
            if cy < 2:
                # the lantern over the map's own water there: its bottom layer, and its top layer
                # (the shore's lip) wherever the lantern leaves a quarter empty
                sea = mp.m[ly + cy][lx + cx] & 0x3FF
                assert sea < 0x280, ('not General water under the lantern', cx, cy, hex(sea))
                e = entries(sea)
                top = []
                for q in range(4):
                    if not any(map(any, tiles[q - 4])):
                        top.append(e[4 + q])
                    else:
                        assert e[4 + q] == 0, ('lantern over the shore lip', cx, cy, q)
                        top.append(refs[q])
                metas += e[:4] + top
            else:
                metas += refs + [0, 0, 0, 0]
            attrs.append(MB_WARP_DOOR if (cx, cy) == (1, h - 1) else 0)
    # SMALL_ROCK: sea under the middle of General's 2x2 rock (each quarter's inner tile)
    r = SeaMap.ROCK
    metas += entries(lighthouse_SEA)[:4] + [entries(r[0][0])[7], entries(r[0][1])[6],
                                             entries(r[1][0])[5], entries(r[1][1])[4]]
    attrs.append(struct.unpack_from('<I', gen_attrs, r[0][0] * 4)[0])
    # WHIRLPOOL: open sea, the spiral on the top layer (solid on the map, like the rock), with
    # behaviour MB_WHIRLPOOL for HM09
    wp = whirlpool_pixels()
    top = []
    for q in range(4):
        x0, y0 = (q % 2) * 8, (q // 2) * 8
        top.append((0x280 + lighthouse_ORIG_TILES + len(tiles)) | WHIRLPOOL_PAL << 12)
        tiles.append([row[x0:x0 + 8] for row in wp[y0:y0 + 8]])
    metas += entries(lighthouse_SEA)[:4] + top
    attrs.append(struct.unpack_from('<I', gen_attrs, r[0][0] * 4)[0] & ~0x1FF | MB_WHIRLPOOL)
    # GRASS_WEST_EXIT (two, for General's grass 0x008 and 0x010): grass that leads into the building to
    # its west when the player presses left (MB_WEST_ARROW_WARP): Ecruteak's way back into the Wise
    # Trio's room, whose house has no door on that side
    for g in (0x008, 0x010):
        metas += entries(g)
        attrs.append(struct.unpack_from('<I', gen_attrs, g * 4)[0] & ~0x1FF | 0x63)
    append_tileset(lighthouse_TS, lighthouse_ORIG_TILES, lighthouse_ORIG_METATILES, tiles, metas, attrs)
    pal = [tuple(map(int, l.split())) for l in
           open('pokeTBD/data/tilesets/primary/general/palettes/02.pal').read().split('\n')[3:19]]
    img = Image.new('RGB', (64, 224))
    img.putdata([(70, 120, 200) if c == 0 else pal[c] for row in px for c in row])
    img.resize((256, 896), Image.NEAREST).save('renders/Lighthouse.png')
    print('appended', len(attrs), 'metatiles from', hex(lighthouse_FIRST), 'and', len(tiles), 'tiles; renders/Lighthouse.png')


def olivine_plan() -> list[str]:
    rows = terrain_plan('OlivineCity', [(19, 0), (13, 22)], OLIVINE_SIGNS)
    rows = [list(r) for r in no_cut_trees(rows, boxes(olivine_buildings()))]
    for x, y in LANTERN:            # the lantern stands in the sea: shores run on behind it
        rows[y][x] = '~'
    return shore_lips([''.join(r) for r in rows], boxes(olivine_buildings()))


def gen_olivine(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/OlivineCity (General + ViridianCity tilesets, as Ecruteak)."""
    from gen.cianwood import route40_plan
    mp = SeaMap(olivine_plan(), up=(route39_plan(), 10), left=(route40_plan(), 18))
    mp.build()
    stamp_all(mp, olivine_buildings())
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (19, 0))
    for name, (_, _, door) in olivine_buildings().items():
        if door:
            assert (door[0], door[1] + 1) in seen, ('door cut off', name)
    for spot in [(19, 27), (3, 22), (30, 13), (26, 29)]:
        assert spot in seen, ('cut off', spot)
    mp.write('OlivineCity')
    layouts_json_upsert([layout_entry('OlivineCity', 'LAYOUT_OLIVINE_CITY', mp.m,
                                      'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_olivine_interiors

# The Lighthouse's six floors and Jasmine's Gym, cell for cell from Crystal's collision (Crystal
# (x, y) is our (x, y)), drawn as Ecruteak's Gym and Burned Tower are: Sprout Tower's metatiles in
# the Pewter Gym tileset (floor, a wall of posts where a wall touches the floor, darkness further
# out, stairs as ladders, exit mats). Crystal's pits (a fall to the floor below) are dark floor:
# each is a trigger. Jasmine's dais (Crystal's UP_WALL row in front of her) is a raised floor.
OLIVINE_INTERIORS = {f'OlivineLighthouse_{f}F': f'OlivineLighthouse{f}F' for f in range(1, 7)}
OLIVINE_INTERIORS['OlivineCity_Gym'] = 'OlivineGym'


def olivine_room(layout: str, cmap: str | None = None) -> list[list[int]]:
    """LAYOUT drawn from Crystal's map CMAP (default: its OLIVINE_INTERIORS entry)."""
    from gen.common import tower_tiles_METATILE as T
    from gen.unioncave import reachable, crystal_warps
    cmap = cmap or OLIVINE_INTERIORS[layout]
    coll, _ = crystal_collision(cmap)
    w, h = max(x for x, _ in coll) + 1, max(y for _, y in coll) + 1
    walk = reachable(coll, crystal_warps(cmap))
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            c = coll[x, y]
            if (x, y) not in walk:
                near = any((x + dx, y + dy) in walk for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                row.append((T['TOWER_POSTS'] if near else T['TOWER_VOID']) | SOLID)
            elif c.startswith('WARP_CARPET'):
                row.append(T['TOWER_MAT'] | WALK)
            elif c == 'LADDER':
                row.append(T['TOWER_LADDER'] | WALK)
            elif c == 'PIT':
                row.append(T['TOWER_VOID'] | WALK)
            elif c == 'UP_WALL':
                row.append(T['TOWER_DAIS'] | SOLID)
            else:
                row.append(T['TOWER_FLOOR'] | WALK)
        rows.append(row)
    return rows


def gen_olivine_interiors(argv: Sequence[str] = ()) -> None:
    """Generate the Olivine Lighthouse 1F-6F and Olivine Gym layouts (Building + PewterGym tilesets,
    Sprout Tower's tower metatiles)."""
    from gen.common import tower_tiles_METATILE as T, write_layout_bins
    for layout in OLIVINE_INTERIORS:
        rows = olivine_room(layout)
        write_layout_bins(layout, rows, [T['TOWER_VOID'] | SOLID] * 4)
        lid = 'LAYOUT_' + re.sub(r'(?<=[a-z])(?=[A-Z0-9])|_', '_', layout).upper()
        layouts_json_upsert([layout_entry(layout, lid, rows, 'gTileset_Building', 'gTileset_PewterGym')])
        print(layout, lid)
