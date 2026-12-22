"""Route 37 generator."""
from collections.abc import Sequence
from gen.common import Map, layout_entry, layouts_json_upsert, reach
from reclamation import crystal_terrain

# ---------------------------------------------------------------------------------------------
# gen_route37

# Crystal's Route 37 cell for cell (Crystal (x, y) is our (x, y)), read from its terrain like
# Route 36: walkable stays ground, tall grass stays tall grass, solid becomes 2x2 trees where a
# whole one fits (aligned to even x and y), else a one-cell bush. Crystal's ledges are flagged on
# the cell you stand on before the hop, FireRed's on the cell you hop over, so each Crystal ledge
# cell becomes ground and the solid cell below it becomes the ledge. Crystal's three fruit trees
# are left out (no berry trees yet): their cells are ground already.
W, H = 20, 18
SIGNS = [(5, 3)]


def route37_plan() -> list[str]:
    t = crystal_terrain('Route37')
    kind = dict(t)
    for (x, y), k in t.items():
        if k == 'ledge':
            assert t[x, y + 1] == 'solid', ('ledge without a drop', x, y)
            kind[x, y], kind[x, y + 1] = 'walk', 'ledge'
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
            elif not solid(x, y):
                row += '"' if kind[x, y] == 'grass' else '.'
            elif all(solid(bx + i, by + j) for i in (0, 1) for j in (0, 1)):
                row += 'T'
            else:
                row += 'F'
        rows.append(row)
    return rows


def gen_route37(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/Route37 (General + ViridianCity tilesets, as Route 36).

    Crystal's Route 37 read from its terrain: Route 36 below (x5-15 at the bottom), the road
    north to Ecruteak (x7-13, top), the ledges down from the top, the east pocket.
    """
    from gen.ecruteak import ecruteak_plan
    mp = Map(route37_plan(), up=(ecruteak_plan(), -10))      # Ecruteak's x 10 is our x 0
    mp.build()
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (8, 17))
    for spot in [(10, 0), (16, 8), (6, 12), (5, 4), (4, 2)]:
        assert spot in seen, ('cut off', spot)
    # Route 36 is drawn beside it with Route 37's tilesets and the other way round: same pair.
    assert all(t & 0x3FF < 0x280 for row in mp.m for t in row), 'Route 37 uses a secondary metatile'
    mp.write('Route37')
    layouts_json_upsert([layout_entry('Route37', 'LAYOUT_ROUTE37', mp.m, 'gTileset_General', 'gTileset_ViridianCity')])
