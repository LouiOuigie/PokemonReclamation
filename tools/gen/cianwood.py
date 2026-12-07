"""Route 40, Route 41 and Cianwood City generator: Crystal's sea west of Olivine, cell for cell."""
from collections.abc import Sequence
from gen.common import SOLID, WALK, layout_entry, layouts_json_upsert, no_cut_trees, reach, shore_lips, viridian, write_layout_bins
from gen.olivine import SeaMap, olivine_plan, boxes, house4, olivine_room, part, stamp_all, terrain_plan
from tbd import crystal_collision


# ---------------------------------------------------------------------------------------------
# sea_plan

# terrain_plan, then Crystal's sea features: every BUOY cell (the lines of rocks fencing the
# currents) is our one-cell rock 'R', every WHIRLPOOL a whirlpool 'W' (solid until HM09, ADR 0008),
# and every CAVE mouth (the Whirl Islands, not built yet) a bush. Crystal's UP_WALL cliff edges
# are solid, so the cliff tops behind them (Crystal's mountains, FLOOR inside) are never reached
# and become trees.
def sea_plan(cmap: str, starts: list[tuple[int, int]], signs: Sequence[tuple[int, int]] = (),
             solid: Sequence[tuple[int, int]] = (), walk: Sequence[tuple[int, int]] = ()) -> list[list[str]]:
    coll, _ = crystal_collision(cmap)
    cliffs = [p for p, c in coll.items() if c == 'UP_WALL']
    rows = [list(r) for r in terrain_plan(cmap, starts, signs, list(solid) + cliffs, walk)]
    for (x, y), c in coll.items():
        if c == 'BUOY':
            rows[y][x] = 'R'
        elif c == 'WHIRLPOOL':
            rows[y][x] = 'W'
        elif c == 'CAVE':
            rows[y][x] = 'F'
    return rows


def surf_reach(m: list[list[int]], start: tuple[int, int]) -> set[tuple[int, int]]:
    """Every cell reached on foot or by Surf (no collision; land or water), ledges not hopped."""
    W, H = len(m[0]), len(m)
    ok = lambda x, y: 0 <= x < W and 0 <= y < H and not m[y][x] & 0xC00 and m[y][x] >> 12 in (1, 3)
    assert ok(*start), ('start not passable', start)
    seen, q = {start}, [start]
    while q:
        x, y = q.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if ok(*n) and n not in seen:
                seen.add(n)
                q.append(n)
    return seen


# Beyond the map's edge, open sea (General's 0x12B), as Crystal's border block $35 for these maps:
# Route 40's sea below Olivine and the far side of Route 41 would otherwise show a wall of trees.
SEA_BORDER = [0x12B | SOLID] * 4


def write(mp: SeaMap, name: str, lid: str) -> None:
    mp.check()
    write_layout_bins(name, mp.m, SEA_BORDER)
    print('wrote', name, mp.W, 'x', mp.H)
    layouts_json_upsert([layout_entry(name, lid, mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_route40

# Route 40 (20x36): the beach west of Olivine (connected to its west edge, Route 40's y 0 is
# Olivine's y -18), then open sea south to Route 41 (Route 41's x 30 is Route 40's x 0). Crystal's
# Battle Tower gate stands at the top as a shut house (its door (9,5) is solid, with a sign: the
# Battle Tower waits). Crystal's sign (14,10); the three Rock Smash rocks are objects.
R40_GATE = (8, 2)
R40_SIGNS = [(14, 10), (9, 5)]


def route40_plan() -> list[str]:
    rows = sea_plan('Route40', [(19, 6)], R40_SIGNS)
    return no_cut_trees([''.join(r) for r in rows], [(*R40_GATE, 4, 4)])


def gen_route40(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route40 (General + ViridianCity tilesets, as Olivine)."""
    mp = SeaMap(route40_plan(), down=(route41_plan(), -30), right=(olivine_plan(), -18))
    mp.build()
    gate = [r[:] for r in house4()]
    gate[3][1] = (gate[3][1] & 0x3FF) | SOLID          # shut: its door is the sign
    mp.stamp(gate, 0, 0, 4, 4, *R40_GATE)
    for row in mp.plan:
        print(row)
    seen = surf_reach(mp.m, (19, 6))
    for spot in [(9, 6), (14, 11), (8, 10), (7, 12), (10, 35)]:
        assert spot in seen, ('cut off', spot)
    write(mp, 'Route40', 'LAYOUT_ROUTE40')


# ---------------------------------------------------------------------------------------------
# gen_route41

# Route 41 (50x54): open sea with the four Whirl Islands, each fenced by a line of rocks with a
# whirlpool in its one gap, which HM09 calms (ADR 0008). Each island's rocky mound (Crystal's
# mountain, 8x4 with the cave mouth in its south face) is drawn as FireRed draws the Seafoam
# Islands on Route 20: General's rock mound with a cave door.
WHIRL_ISLAND_CAVES = [(12, 17), (36, 19), (12, 37), (36, 45)]      # Crystal's warps, NW NE SW SE
MOUND = [(0x06B, 0x06C, 0x06D),      # the top's outline: west end, middle, east end
         (0x073, 0x071, 0x075),      # the top
         (0x07B, 0x07C, 0x07D),      # its south rim
         (0x078, 0x079, 0x07A)]      # the face
MOUND_DOOR = 0x0A9                   # MB_CAVE_DOOR


def route41_plan() -> list[str]:
    return shore_lips([''.join(r) for r in sea_plan('Route41', [(0, 1)])])


def whirl_island_mound(mp: SeaMap, cave: tuple[int, int]) -> None:
    """Draw the mound over the island's 8x4 block of 'F' cells whose south row holds CAVE."""
    cx, cy = cave
    x0 = min(x for x in range(cx, -1, -1) if all(mp.plan[cy][i] == 'F' for i in range(x, cx + 1)))
    x1 = max(x for x in range(cx, mp.W) if all(mp.plan[cy][i] == 'F' for i in range(cx, x + 1)))
    assert (x1 - x0 + 1, mp.plan[cy - 3][x0], mp.plan[cy - 4][x0] != 'F') == (8, 'F', True), ('mound shape', cave)
    for row, tiles in zip(range(cy - 3, cy + 1), MOUND):
        for x in range(x0, x1 + 1):
            mp.m[row][x] = SOLID | tiles[0 if x == x0 else 2 if x == x1 else 1]
    mp.m[cy][cx] = WALK | MOUND_DOOR


def gen_route41(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route41 (General + ViridianCity tilesets)."""
    mp = SeaMap(route41_plan(), up=(route40_plan(), 30), left=(cianwood_plan(), 0))
    mp.build()
    for row in mp.plan:
        print(row)
    for cave in WHIRL_ISLAND_CAVES:
        whirl_island_mound(mp, cave)
    seen = surf_reach(mp.m, (0, 1))
    for spot in [(32, 1), (0, 20), (25, 30), (40, 52)]:       # Route 40, Cianwood, the middle, the south
        assert spot in seen, ('cut off', spot)
    for x, y in WHIRL_ISLAND_CAVES:                           # the islands: shut off by their whirlpools
        assert (x, y + 1) not in seen, ('island reachable without HM09', (x, y))
    write(mp, 'Route41', 'LAYOUT_ROUTE41')


# ---------------------------------------------------------------------------------------------
# gen_cianwood

# Cianwood City (30x54) on Crystal's footprints, as Olivine: Viridian's Gym and Pokemon Center,
# Viridian's green house cut to 4 wide for Mania's house, the Pharmacy, the Photo Studio, the Lugia
# speech house and the Poke Seer's house. The cliffs above and below the town are trees; Suicune's
# ledge (10,14) north of the town stays. Route 41 connects east (same rows).
CIANWOOD_SIGNS = [(20, 34), (7, 45), (19, 47), (8, 32), (8, 24)]   # city, Gym, Pharmacy, Photo Studio, Seer


def cianwood_buildings() -> dict:
    h = house4()
    gym = part(viridian(), 33, 6, 6, 5)             # door (3, 4)
    center = [[0x17B | WALK, 0x17C | WALK, 0x17D | WALK, 0x17E | WALK, 0x17F | WALK]] + \
        part(viridian(), 24, 23, 5, 4)              # door (2, 4)
    return {
        'manias_house': (h, (16, 38), (17, 41)),
        'gym': (gym, (5, 39), (8, 43)),
        'pokemon_center': (center, (21, 39), (23, 43)),
        'pharmacy': (h, (14, 44), (15, 47)),
        'photo_studio': (h, (8, 28), (9, 31)),
        'lugia_house': (h, (14, 34), (15, 37)),
        'poke_seers_house': (h, (4, 14), (5, 17)),
    }


def cianwood_plan() -> list[str]:
    # Crystal's one-cell ledge under Suicune (10,15) is a bush: Suicune stands above it at (10,14)
    rows = sea_plan('CianwoodCity', [(20, 44), (29, 20)], CIANWOOD_SIGNS, [(10, 15)])
    return shore_lips(no_cut_trees([''.join(r) for r in rows], boxes(cianwood_buildings())), boxes(cianwood_buildings()))


def gen_cianwood(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/CianwoodCity (General + ViridianCity tilesets, as Olivine)."""
    mp = SeaMap(cianwood_plan(), right=(route41_plan(), 0))
    mp.build()
    stamp_all(mp, cianwood_buildings())
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (20, 44))
    for name, (_, _, (x, y)) in cianwood_buildings().items():
        assert (x, y + 1) in seen, ('door cut off', name)
    for spot in [(11, 16), (11, 21), (11, 14)]:               # Suicune's watch spot, Eusine, below Suicune
        assert spot in seen, ('cut off', spot)
    assert (29, 20) in surf_reach(mp.m, (20, 44)), 'the town is cut off from the sea'
    write(mp, 'CianwoodCity', 'LAYOUT_CIANWOOD_CITY')


# ---------------------------------------------------------------------------------------------
# gen_cianwood_gym

def gen_cianwood_gym(argv: Sequence[str] = ()) -> None:
    """Generate Chuck's Gym (CianwoodCity_Gym) from Crystal's collision, drawn as Olivine's Gym is
    (Building + PewterGym tilesets, Sprout Tower's tower metatiles; Crystal's Gym is a tower map
    too). Its Strength boulders are objects."""
    from gen.common import tower_tiles_METATILE as T, write_layout_bins
    rows = olivine_room('CianwoodCity_Gym', 'CianwoodGym')
    write_layout_bins('CianwoodCity_Gym', rows, [T['TOWER_VOID'] | SOLID] * 4)
    layouts_json_upsert([layout_entry('CianwoodCity_Gym', 'LAYOUT_CIANWOOD_CITY_GYM', rows, 'gTileset_Building', 'gTileset_PewterGym')])
