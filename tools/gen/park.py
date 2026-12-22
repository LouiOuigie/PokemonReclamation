"""National Park generator."""
from collections.abc import Sequence
from gen.common import Map, SOLID, gate_ew, no_cut_trees, layout_entry, layouts_json_upsert, load, reach
from reclamation import crystal_terrain

# ---------------------------------------------------------------------------------------------
# gen_national_park

# Crystal's National Park cell for cell (Crystal (x, y) is our (x, y)), two columns wider and two
# rows taller so FireRed's gate buildings fit: Route 8's east-west gate on the east side (its
# west door (34,18) is Crystal's (33,18)) and Route 5's gate at the bottom (entry tiles (10,47)
# (11,47), as in Crystal). Read from Crystal's terrain like Route 36: walkable stays ground,
# tall grass stays tall grass, solid becomes 2x2 trees where they fit, else one-cell bushes
# (Crystal's fences become hedges). The fountain in the middle becomes a pond. Walkable cells
# nobody can reach (outside the east fence) become solid.
W, H = 42, 56
EAST_GATE = (34, 15)
SOUTH_GATE = (8, 47)
SIGNS = [(14, 44), (27, 31), (12, 4)]
FOUNTAIN = (range(12, 24), range(14, 24))       # x, y box of the fountain cross


def park_plan() -> list[str]:
    t = crystal_terrain('NationalPark')
    open_ = {p for p, k in t.items() if k in ('walk', 'grass')}
    seen, todo = {(10, 47)}, [(10, 47)]
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in open_ and n not in seen:
                seen.add(n)
                todo.append(n)
    xs, ys = FOUNTAIN
    pond = {(x, y) for x in xs for y in ys if (x, y) not in seen}
    rows = []
    for y in range(H):
        row = ''
        for x in range(W):
            bx, by = x & ~1, y & ~1
            solid = lambda p: p not in seen and p not in pond
            if (x, y) in SIGNS:
                row += 'S'
            elif (x, y) in pond:
                row += '~'
            elif (x, y) in seen:
                row += '"' if t[x, y] == 'grass' else '.'
            elif by + 1 < H and all(solid((bx + i, by + j)) for i in (0, 1) for j in (0, 1)):
                row += 'T'
            else:
                row += 'F'
        rows.append(row)
    return rows


def park_build() -> Map:
    mp = Map(no_cut_trees(park_plan(), [(*EAST_GATE, 8, 6), (*SOUTH_GATE, 6, 8)]))
    mp.build()
    gate_ew(mp, *EAST_GATE)
    x, y = EAST_GATE
    mp.m[y + 3][x + 7] |= SOLID              # its east door: the Route 36 side is inside
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, *SOUTH_GATE)
    x, y = SOUTH_GATE
    for j in (6, 7):                         # its far door: the Route 35 side is inside the gate
        for i in range(1, 5):
            mp.m[y + j][x + i] |= SOLID
    return mp


def gen_national_park(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/NationalPark (General + PalletTown tilesets; the contest
    map NationalPark_BugContest uses the same layout).

    Crystal's park read from its terrain: the Route 36 gate on the east side (door (34,18)),
    the Route 35 gate at the bottom (entry (10,47) (11,47)), the pond in the middle.
    """
    mp = park_build()
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (10, 47))
    for spot in [(34, 18), (1, 43), (35, 12), (6, 47), (20, 30), (12, 5)]:
        assert spot in seen, ('cut off', spot)
    assert all(t & 0x3FF < 0x280 for row in mp.m for t in row), 'the park uses a secondary metatile'
    mp.write('NationalPark')
    layouts_json_upsert([layout_entry('NationalPark', 'LAYOUT_NATIONAL_PARK', mp.m, 'gTileset_General', 'gTileset_PalletTown')])
