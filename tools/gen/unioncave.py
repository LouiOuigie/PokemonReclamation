"""Union Cave generator."""
import re
from collections.abc import Sequence
from gen.common import layout_entry, layouts_json_upsert, write_layout_bins
from reclamation import CRYSTAL, crystal_collision, read

# ---------------------------------------------------------------------------------------------
# gen_union_cave

# Crystal's three floors cell for cell (Crystal (x, y) is our (x, y), each floor 20x36), drawn
# with FireRed's cave tiles (General + Cave, as Victory Road) and General's pond water.
#
# Crystal draws its caves as raised floors ringed by rock, set in a lower floor that runs out to
# the map's edge. Most of that lower floor can't be reached (it is scenery, walkable only in the
# collision table), so the floor here is what a player can actually reach: a flood from the warps
# under Crystal's movement rules. Crystal's UP_WALL is a wall along a cell's top edge (no stepping
# between it and the cell above); FireRed has no edge walls, so an UP_WALL cell with floor or
# water above becomes solid, a cliff face below the upper floor.
#
# Everything not reached is rock. Rock touching the floor is a rim facing it (Victory Road's
# tiles, picked from which neighbours are floor); a lone solid cell inside the floor, or a wall
# one cell thick, is a boulder; rock further out is the cave's rock top.

FLOORS = {  # our layout: (Crystal map, down-ladder warps, up-ladder warps)
    'UnionCave_1F': ('UnionCave1F', [(5, 19), (3, 33)], []),
    'UnionCave_B1F': ('UnionCaveB1F', [(17, 31)], [(7, 19), (3, 33)]),
    'UnionCave_B2F': ('UnionCaveB2F', [], [(5, 3)]),
}

WALK = 0x3000                 # elevation 3, no collision
WATER = 0x1000                # elevation 1 (surfing)
SOLID = 0x0400                # collision, elevation 0

FLOOR, ROCK_TOP, BOULDER, BOULDERS = 0x281, 0x291, 0x282, 0x283
DOWN_LADDER, UP_LADDER, LADDER_TOP = 0x2AF, 0x297, 0x28E
EXIT, EXIT_MAT, MAT_LEFT, MAT_RIGHT = 0x287, 0x2C9, 0x2C8, 0x2CA     # south arrow warp, mouth
JUMP_EAST, JUMP_WEST = 0x2A9, 0x2A8
# a south ledge on the dark floor, by which sides it runs on (west end, east end, middle); Cave's
# 0x2BE/0x2BF/0x2C2 are the same ledge on the light rock top, which looks out of place here
JUMP_SOUTH = {'': 0x2C1, 'e': 0x2BC, 'w': 0x2BD, 'ew': 0x2C1}
HOLE, ICE = 0x286, 0x34B                                              # MB_FALL_WARP; Seafoam Islands' ice (MB_ICE)
CAVE_DOOR = 0x294                                                     # an opening in a wall's face
FALL_TOP, FALL, FALL_FOOT = 0x127, 0x12F, 0x137                       # General's waterfall
# rim: which sides (n, s, e, w) are floor -> metatile (Victory Road's)
RIM = {'s': 0x299, 'n': 0x289, 'e': 0x292, 'w': 0x290,
       'se': 0x29A, 'sw': 0x298, 'ne': 0x28A, 'nw': 0x288}
RIM_DIAGONAL = {'se': 0x29B, 'sw': 0x29C, 'ne': 0x2A3, 'nw': 0x2A4}   # only a corner is floor
# General's pond: which sides are land -> metatile (rocky lip on the far and side banks; the
# near bank, land to the south, has none in FireRed)
SHORE = {'': 0x12B, 'n': 0x123, 'nw': 0x120, 'ne': 0x121, 'w': 0x12A, 'e': 0x12C,
         's': 0x12B, 'sw': 0x12A, 'se': 0x12C}
SHORE_INNER = {'ne': 0x130, 'nw': 0x131}                               # only a corner is land

N, S, E, W = (0, -1), (0, 1), (1, 0), (-1, 0)
HOPS = {'HOP_RIGHT': (E,), 'HOP_LEFT': (W,), 'HOP_DOWN': (S,), 'HOP_DOWN_RIGHT': (S, E), 'HOP_DOWN_LEFT': (S, W)}


def crystal_warps(cmap: str) -> list[tuple[int, int]]:
    return [(int(x), int(y)) for x, y in
            re.findall(r'warp_event\s+(\d+),\s+(\d+)', read(f'{CRYSTAL}/maps/{cmap}.asm'))]


def crystal_rocks(cmap: str, w: int) -> set[tuple[int, int]]:
    """Cells Crystal draws as a round rock (its cave tiles $0C $0D $1C $1D)."""
    meta = open(f'{CRYSTAL}/data/tilesets/cave_metatiles.bin', 'rb').read()
    blk = open(f'{CRYSTAL}/maps/{cmap}.blk', 'rb').read()
    out = set()
    for i, b in enumerate(blk):
        for qx in (0, 1):
            for qy in (0, 1):
                t = [meta[b * 16 + (2 * qy + dy) * 4 + 2 * qx + dx] for dy in (0, 1) for dx in (0, 1)]
                if t == [0x0C, 0x0D, 0x1C, 0x1D]:
                    out.add((2 * (i % (w // 2)) + qx, 2 * (i // (w // 2)) + qy))
    return out


def reachable(coll: dict[tuple[int, int], str], starts: list[tuple[int, int]], climb: bool = False) -> set[tuple[int, int]]:
    """Cells a player reaches from STARTS under Crystal's rules (walls, UP_WALL edges, ledges
    hopped one way, waterfalls ridden down only unless CLIMB (HM07), surfing allowed)."""
    def step(p: tuple[int, int], d: tuple[int, int]) -> tuple[int, int] | None:
        q = (p[0] + d[0], p[1] + d[1])
        if d in HOPS.get(coll[p], ()):
            return (p[0] + 2 * d[0], p[1] + 2 * d[1])
        if q not in coll or coll[q] == 'WALL' or (-d[0], -d[1]) in HOPS.get(coll[q], ()):
            return None
        if d == S and coll[q] == 'UP_WALL' or d == N and coll[p] == 'UP_WALL':
            return None
        if d == N and coll[q] == 'WATERFALL' and not climb:
            return None
        return q
    seen, todo = set(starts), list(starts)
    while todo:
        p = todo.pop()
        for d in (N, S, E, W):
            q = step(p, d)
            if q is not None and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


def union_cave_floor(layout: str) -> tuple[list[list[int]], set[tuple[int, int]]]:
    return cave_floor(layout, *FLOORS[layout])


def cave_floor(layout: str, cmap: str, downs: list[tuple[int, int]], ups: list[tuple[int, int]],
               remap: dict[str, str] | None = None, pad: int = 0, climb: bool = False,
               walls: Sequence[tuple[int, int]] = ()) -> tuple[list[list[int]], set[tuple[int, int]]]:
    """The block grid of one cave floor, and the cells a player can stand on or surf. DOWNS and UPS
    say which of Crystal's ladder warps lead down and up (they look different in FireRed). REMAP
    turns other collision kinds into cave ones, for a cave Crystal draws with an outdoor tileset
    (the Dragon's Den's B1F); its round rocks are then not read. PAD adds that many cells of rock
    around Crystal's map, so floor that runs to Crystal's edge gets a rim like any other; the grid
    and the cells returned are then PAD further right and down than Crystal's coordinates. CLIMB: the
    player has HM07, so what lies above a waterfall is reached (Tohjo Falls). WALLS: Crystal cells to
    read as rock (the open ground Crystal draws outside a cave's mouth, Victory Road)."""
    coll, ts = crystal_collision(cmap)
    coll = {p: 'WALL' if p in set(walls) else (remap or {}).get(c, c) for p, c in coll.items()}
    assert ts in ('CAVE', 'DARK_CAVE', 'ICE_PATH') or remap, ts
    w0 = max(x for x, _ in coll) + 1
    w, h = w0 + 2 * pad, max(y for _, y in coll) + 1 + 2 * pad
    shift = lambda cells: [(x + pad, y + pad) for x, y in cells]
    coll = {(x, y): 'WALL' for x in range(w) for y in range(h)} | {(x + pad, y + pad): c for (x, y), c in coll.items()}
    downs, ups = shift(downs), shift(ups)
    warps = shift(crystal_warps(cmap))
    reach = reachable(coll, warps, climb)
    falls = {p for p in reach if coll[p] == 'WATERFALL'}
    water = {p for p in reach if coll[p] == 'WATER'} | falls
    floor = reach - water
    cliffs = {p for p in floor if coll[p] == 'UP_WALL' and (p[0], p[1] - 1) in reach}
    # Crystal draws a cliff along a whole run of UP_WALL cells; where the cell above one of them is
    # a ledge or rock instead of floor it is still part of that cliff, not a notch in it
    for x, y in sorted(cliffs):
        for dx in (-1, 1):
            q = (x + dx, y)
            while q in floor and coll[q] == 'UP_WALL' and q not in warps:
                cliffs.add(q)
                q = (q[0] + dx, y)
    floor -= cliffs             # UP_WALL under floor or water: the cliff face below it
    jumps = {(x + dx, y + dy): (dx, dy) for x, y in floor for dx, dy in HOPS.get(coll[x, y], ())}
    assert all(coll[p] == 'WALL' and (p[0] + d[0], p[1] + d[1]) in floor for p, d in jumps.items()), (cmap, jumps)
    ladder_tops = {(x, y - 1) for x, y in ups}
    floor -= ladder_tops
    open_ = floor | water | set(jumps)       # the cells you stand or surf on
    exits = [p for p in warps if coll[p] == 'WARP_CARPET_DOWN']
    doors = [p for p in warps if coll[p] == 'CAVE']
    pits = [p for p in warps if coll[p] == 'PIT']                      # holes the player falls through
    landings = [p for p in warps if coll[p] in ('FLOOR', 'ICE')]       # where a fall from above lands
    ice = {p for p in floor if coll[p] == 'ICE'}
    mats = {(x, y + 1) for x, y in exits}
    assert set(warps) == set(downs) | set(ups) | set(exits) | set(doors) | set(pits) | set(landings), (cmap, warps)
    assert all(coll[p] == 'LADDER' for p in downs + ups)

    # Crystal's rocks beside the floor stay rocks, and the rims around them treat them as floor
    rocks = {(x, y) for x, y in (set() if remap else set(shift(crystal_rocks(cmap, w0)))) - open_
             if any((x + dx, y + dy) in open_ for dx in (-1, 0, 1) for dy in (-1, 0, 1))}

    def is_open(x: int, y: int) -> bool:
        return (x, y) in open_ or (x, y) in rocks

    def deep(x: int, y: int) -> bool:          # rock with no floor beside it, or off the map
        return not (0 <= x < w and 0 <= y < h) or not any(
            is_open(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    def sides(x: int, y: int, test) -> str:
        return ''.join(k for k, (dx, dy) in (('n', N), ('s', S), ('e', E), ('w', W)) if test(x + dx, y + dy))

    def rock(x: int, y: int) -> int:
        if (x, y) in rocks:
            return BOULDER
        around = sides(x, y, is_open)
        # a rim's light top is the edge of the rock behind it; with no such rock beside it (a short
        # wall in the open floor), it shows as a light patch on the floor: rubble instead
        backed = any(deep(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        if not around:
            diag = [k for k, dx, dy in (('ne', 1, -1), ('nw', -1, -1), ('se', 1, 1), ('sw', -1, 1)) if is_open(x + dx, y + dy)]
            if not diag:
                return ROCK_TOP
            if not backed:
                return BOULDERS
            if len(diag) == 1:
                return RIM_DIAGONAL[diag[0]]
            common = set.intersection(*(set(k) for k in diag))       # se + sw: floor to the south
            return RIM[common.pop()] if len(common) == 1 else BOULDERS
        if (x, y) in cliffs:                     # Crystal's UP_WALL: the upper floor's edge
            return RIM['s'] if backed or any((x + dx, y) in cliffs for dx in (-1, 1)) else BOULDERS
        key = ''.join(sorted(around, key='nsew'.index))
        if not backed or key not in RIM:         # a wall one cell thick: rubble
            return BOULDERS
        return RIM[key]

    def shore(x: int, y: int) -> int:
        land = lambda a, b: (a, b) not in water
        key = ''.join(sorted(sides(x, y, land), key='nsew'.index))
        key = {'ns': 'n', 'nse': 'ne', 'nsw': 'nw'}.get(key, key)
        if key == '':
            for k, dx in (('ne', 1), ('nw', -1)):
                if land(x + dx, y - 1):
                    return SHORE_INNER[k]
        assert key in SHORE, ('pond shape', layout, x, y, key)
        return SHORE[key]

    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            p = (x, y)
            if p in downs:
                b = WALK | DOWN_LADDER
            elif p in ups:
                b = WALK | UP_LADDER
            elif p in ladder_tops:
                b = SOLID | LADDER_TOP
            elif p in exits:
                b = WALK | EXIT
            elif p in mats:
                b = SOLID | EXIT_MAT
            elif p in doors:
                b = WALK | CAVE_DOOR
            elif p in pits:
                b = WALK | HOLE
            elif p in ice:
                b = WALK | ICE
            elif p in jumps:                    # FireRed's ledges are solid; the jump crosses them
                if jumps[p] == S:
                    b = SOLID | JUMP_SOUTH[''.join(k for k, dx in (('e', 1), ('w', -1)) if jumps.get((x + dx, y)) == S)]
                else:
                    b = SOLID | (JUMP_EAST if jumps[p] == E else JUMP_WEST)
            elif p in floor:
                b = WALK | FLOOR
            elif p in falls:
                above, below = (x, y - 1) in falls, (x, y + 1) in falls
                b = WATER | (FALL if above and below else FALL_FOOT if above else FALL_TOP)
            elif p in water:
                b = WATER | shore(x, y)
            else:
                b = SOLID | rock(x, y)
            row.append(b)
        rows.append(row)
    for x, y in doors:                   # an opening needs rock beside it and behind it
        if not rows[y - 1][x] & SOLID:   # a wall one cell thick (B1F): rubble behind and beside, as other thin walls
            rows[y - 1][x] = SOLID | BOULDERS
            open_.discard((x, y - 1))
        for dx in (-1, 1):
            assert rows[y][x + dx] & SOLID, ('door beside floor', layout, x, y)
            rows[y][x + dx] = SOLID | (RIM['s'] if rows[y - 1][x + dx] & SOLID and rows[y - 1][x + dx] & 0x3FF != BOULDERS
                                       else BOULDERS)
    for x, y in mats:                    # the mouth's sides, where the wall runs on beside it
        for dx, side in ((-1, MAT_LEFT), (1, MAT_RIGHT)):
            if rows[y][x + dx] & 0x3FF == RIM['n']:
                rows[y][x + dx] = SOLID | side
    return rows, open_


def gen_union_cave(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/UnionCave_1F, _B1F and _B2F (General + Cave tilesets).

    Crystal's three floors read from its collision: the floor a player reaches, rock rims around
    it, boulders, General's pond water with shoreline, whole ladders, the cave mouths.
    """
    for layout in FLOORS:
        rows, open_ = union_cave_floor(layout)
        letters = {FLOOR: '.', ROCK_TOP: ' ', BOULDER: 'o', BOULDERS: 'o', DOWN_LADDER: 'D', UP_LADDER: 'U',
                   LADDER_TOP: '^', EXIT: 'X', EXIT_MAT: '_', JUMP_EAST: '>'}
        print(layout)
        for row in rows:
            print(''.join(letters.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
        write_layout_bins(layout, rows, [SOLID | ROCK_TOP] * 4)
        layouts_json_upsert([layout_entry(layout, 'LAYOUT_UNION_CAVE_' + layout.split('_')[1],
                                          rows, 'gTileset_General', 'gTileset_Cave')])
