"""Route 35 generator."""
import os
import struct
from collections.abc import Sequence
from reclamation import GAME
from gen.common import SOLID, WATER, Map, layout_entry, layouts_json_upsert, load, reach

# ---------------------------------------------------------------------------------------------
# gen_route35

# Crystal's Route 35 cell for cell, shifted 2 right for a tree margin each side (Crystal (x, y)
# is our (x+2, y)). Legend as in gen.common, plus f = wooden fence. Row 32 down is the Goldenrod
# gate, Route 5's building (as on Route 34), whose entry tiles (11,32) (12,32) lead into
# Route35_GoldenrodGate. Top left is the National Park gate, Route 6's building, door (4,5) (5,5).
# Top right, the lane x18-19 goes on to Route 36; a guard stops the player there until it is built.
route35_PLAN = [
    'TT......TTTTTTTTTT..TTTT',   # 0   National Park gate building x2-7 y0-5 (stamped)
    'TT......TTTTTTTTTT..TTTT',   # 1   Route 36 guard (18,1), his trigger (19,1)
    'TT......TTTTTTTTTT..TTTT',   # 2
    'TT......TTTTTTTTTT..TTTT',   # 3
    'TT......TTTTTTTTTT..TTTT',   # 4
    'TT......TTTTTTTTTT..TTTT',   # 5
    'TT........TTTTTTTT..TTTT',   # 6
    'TT.S......TTTTTTTT..TTTT',   # 7   route sign (3,7)
    'TT........""""""""""TTTT',   # 8
    'TT........""""""""""TTTT',   # 9
    'TTff....ffTTTTTTTT""TTTT',   # 10  the fenced lane x4-7 starts
    'TT.f....f.TTTTTTTT""TTTT',   # 11
    'TT.f....f.TTTTTTTT""TTTT',   # 12
    'TT.f....f.TTTTTTTT""TTTT',   # 13
    'TT.f....f.TTTTTTTT""TTTT',   # 14
    'TT.f....f.TTTTTTTT""TTTT',   # 15
    'TT.f....f.......TT""TTTT',   # 16  TM (15,16)
    'TT.f....f.......TT""TTTT',   # 17
    'TT.f....fffffff.TT""TTTT',   # 18
    'TT.f..........f.TT""TTTT',   # 19
    'TT.f..........f.TT""TTTT',   # 20
    'TT.f..........f.TT""TTTT',   # 21
    'TT.f..........f.TT""TTTT',   # 22
    'TT.fffffff....f.TT""TTTT',   # 23
    'TT....~~~~....f.TT""TTTT',   # 24  the pond x6-9 y24-31
    'TT....~~~~....f.TT""TTTT',   # 25
    'TT....~~~~....f.....TTTT',   # 26
    'TT....~~~~....f.....TTTT',   # 27
    'TTTTTT~~~~....f...TTTTTT',   # 28
    'TTTTTT~~~~....f...TTTTTT',   # 29
    'TTTTTT~~~~....f.TTTTTTTT',   # 30
    'TTTTTT~~~~...Sf.TTTTTTTT',   # 31  route sign (13,31)
    'TT....................TT',   # 32  gate x9-14 y32-39 (stamped), entry tiles (11,32) (12,32)
    'TT....................TT',   # 33
    'TTfffffff......fffffffTT',   # 34
    'TT....................TT',   # 35
    'TTTTTTTT........TTTTTTTT',   # 36
    'TTTTTTTT........TTTTTTTT',   # 37
    'TTTTTTTT........TTTTTTTT',   # 38
    'TTTTTTTT........TTTTTTTT',   # 39
]
route35_GATE = (9, 32)              # Route 5's gate (as on Route 34): entry tiles (11,32) (12,32)
route35_PARK_GATE = (2, 0)          # Route 6's gate: door (4,5) (5,5)
# Wooden fence of the General tileset (as round Route 34's Day Care yard). A vertical run's posts
# stand in the left half of their tiles (F0) or the right half (F1); its corners must match, or
# the run looks shifted half a tile (play-test 2026-12-04). FireRed pairs NW/SW corners with F0
# and NE/SE corners with F1, as an enclosure's west and east sides.
FENCE_H = 0x0E6
FENCE_V = {'left': 0x0F0, 'right': 0x0F1}
FENCE_TOP = {'left': 0x0E8, 'right': 0x0E9}      # a run's top end, turning west or east
FENCE_BOTTOM = {'left': 0x0F8, 'right': 0x0F9}


def fence_tiles(plan: list[str]) -> dict[tuple[int, int], int]:
    """The fence metatile for every f in the plan. Each vertical run takes the side of its top
    corner (an east-pointing top corner, NW, means the left side), else of its bottom corner;
    both its corners are then drawn for that side, so a Z of fence becomes a T at one end."""
    f = lambda i, j: 0 <= j < len(plan) and 0 <= i < len(plan[0]) and plan[j][i] == 'f'
    out = {(x, y): FENCE_H for y, row in enumerate(plan) for x, c in enumerate(row) if c == 'f'}
    for x in range(len(plan[0])):
        y = 0
        while y < len(plan):
            if not (f(x, y) and f(x, y + 1)):
                y += 1
                continue
            top = y
            while f(x, y + 1):
                y += 1
            ends = [(top, FENCE_TOP), (y, FENCE_BOTTOM)]
            side = 'left'
            for j, _ in ends:
                if f(x - 1, j) != f(x + 1, j):
                    side = 'right' if f(x - 1, j) else 'left'
                    break
            for j in range(top, y + 1):
                out[x, j] = FENCE_V[side]
            for j, corner in ends:
                if f(x - 1, j) or f(x + 1, j):
                    out[x, j] = corner[side]
            y += 1
    return out


# The pond's south shore runs under the gate's west bollard at (9,32): a metatile of both, the
# shore lip (0x133) below and the bollard (0x0EE's top layer) above, added to the PalletTown
# secondary tileset after its 89 own metatiles (a rerun rewrites it, as append_tileset does).
PALLET_TS = os.path.join(GAME, 'data/tilesets/secondary/pallet_town')
PALLET_ORIG_METATILES = 89
LIP_BOLLARD = 0x280 + PALLET_ORIG_METATILES
LIP_BOLLARD_META = [0x10EF, 0x10FF, 0x27C, 0x27D, 0x0000, 0x200E, 0x0000, 0x201F]


def add_lip_bollard() -> None:
    for fn, fmt, new in (('metatiles.bin', '<8H', LIP_BOLLARD_META), ('metatile_attributes.bin', '<I', [0])):
        path = os.path.join(PALLET_TS, fn)
        size = struct.calcsize(fmt)
        d = open(path, 'rb').read()[:PALLET_ORIG_METATILES * size]
        assert len(d) == PALLET_ORIG_METATILES * size
        open(path, 'wb').write(d + struct.pack(fmt, *new))


def route35_build() -> Map:
    mp = Map([r.replace('f', '.') for r in route35_PLAN])
    mp.build()
    for (x, y), t in fence_tiles(route35_PLAN).items():
        mp.m[y][x] = t | SOLID
    for y in range(35, 40):          # below the fence, beside the gate: nobody can get there
        for x in (8, 15):
            mp.m[y][x] |= SOLID
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, *route35_GATE)
    assert mp.m[32][9] & 0x3FF == 0x0EE and mp.m[31][9] & WATER, 'the bollard under the pond corner'
    mp.m[32][9] = mp.m[32][9] & ~0x3FF | LIP_BOLLARD
    for y in (38, 39):               # the gate's far door, which Goldenrod's side has instead
        for x in range(10, 14):
            mp.m[y][x] |= SOLID
    mp.stamp(load('Route6', 24), 10, 0, 6, 6, *route35_PARK_GATE)
    return mp


def gen_route35(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/Route35 (General + PalletTown tilesets).

    Crystal's Route 35 with a tree margin each side: the Goldenrod gate at the bottom, the
    fenced lanes and the pond in the middle, the long strip of tall grass up the east side, the
    National Park gate top left (Route 6's building, door (4,5) (5,5)) and the lane on to
    Route 36 top right (x18-19), where a guard waits until Route 36 is built.
    """
    mp = route35_build()
    seen, _ = reach(mp.m, (11, 31))
    for spot in [(4, 6), (5, 6), (18, 2), (15, 16), (15, 30)]:
        assert spot in seen, ('cut off', spot)
    assert (2, 11) not in seen and (3, 26) not in seen, 'the west bank beyond the pond needs Surf, as in Crystal'
    add_lip_bollard()
    mp.write('Route35')
    layouts_json_upsert([layout_entry('Route35', 'LAYOUT_ROUTE35', mp.m, 'gTileset_General', 'gTileset_PalletTown')])
