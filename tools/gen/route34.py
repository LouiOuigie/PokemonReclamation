"""Route 34 generator."""
from collections.abc import Sequence
from gen.common import G, Map, P, R, SOLID, T, house, layout_entry, layouts_json_upsert, load, reach, seg


# ---------------------------------------------------------------------------------------------
# gen_route34

route34_W = '~'
route34_PLAN = (
    [seg((T, 10), (G, 2), (T, 12))] * 4 +                                   # 0-3   lane to Goldenrod x10-11
    [seg((T, 8), (G, 14), 'TT')] * 2 +                                      # 4-5
    [seg('TT', (route34_W, 6), (R, 2), (G, 12), 'TT')] * 4 +                # 6-9   route sign, Camper Todd
    [seg('TT', (route34_W, 6), (G, 4), (P, 10), 'TT')] * 8 +                # 10-17 Day Care house x13-20 y11-16
    [seg('TT', (route34_W, 6), (G, 14), 'TT')] * 2 +                        # 18-19 Day Care yard x14-21 y18-23
    [seg('TT', (route34_W, 8), (G, 12), 'TT')] * 4 +                        # 20-23 the water widens, as in Crystal
    [seg('TT', (route34_W, 8), (G, 4), (R, 6), (G, 2), 'TT')] * 4 +         # 24-27
    [seg('TT', (route34_W, 6), (G, 14), 'TT')] * 2 +                        # 28-29 narrows again (shore lip above the grass)
    [seg('TT', (route34_W, 6), (R, 4), (G, 4), (R, 4), (G, 2), 'TT')] * 4 +  # 30-33 left patch against the water
    [seg('TT', (route34_W, 6), (G, 14), 'TT')] * 6 +                        # 34-39
    [seg('TT', (route34_W, 6), (T, 4), (G, 10), 'TT')] * 2 +                # 40-41
    [seg('TT', (G, 6), (T, 4), (G, 6), (T, 6))] +                           # 42    beach's shore lip; gate x12-17 y42-49
    [seg('TT', (P, 6), (T, 4), (G, 6), (T, 6))] * 5 +                       # 43-47 the Cooltrainers' beach (Surf)
    [seg((T, 12), (G, 6), (T, 6))] * 2                                      # 48-49
)
route34_HOUSE = (13, 11)            # Day Care: door (16,15), mailbox (14,15)
route34_YARD = (14, 18, 8, 6)       # fenced yard x, y, w, h
route34_GATE = (12, 42)             # Route 5's gate, entry tiles (14,42) (15,42)
route34_SIGNS = [(14, 6), (11, 15), (13, 39)]   # route sign, Day Care sign, trainer tips
# wooden fence of the General tileset (as round Four Island's Day Care yard)
FENCE = dict(nw=0x0E8, n=0x0E6, ne=0x0E9, w=0x0F0, e=0x0F1, sw=0x0F8, s=0x0E6, se=0x0F9)


def fence_ring(mp: Map, x: int, y: int, w: int, h: int) -> None:
    """A closed wooden fence round the w x h rectangle at (x, y); the inside keeps its tiles."""
    for i in range(w):
        for j in range(h):
            side = ('n' if j == 0 else 's' if j == h - 1 else '') + ('w' if i == 0 else 'e' if i == w - 1 else '')
            if side:
                mp.m[y + j][x + i] = FENCE[side] | SOLID


def route34_build() -> Map:
    rows = [list(r) for r in route34_PLAN]
    for x, y in route34_SIGNS:
        rows[y][x] = 'S'
    mp = Map([''.join(r) for r in rows])
    mp.build()
    house(mp, *route34_HOUSE)
    fence_ring(mp, *route34_YARD)
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, *route34_GATE)
    return mp


def gen_route34(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/Route34 (General + PalletTown tilesets).

    Crystal's Route 34 in FireRed sizes, top to bottom: the lane to Goldenrod City (x10-11, a
    guard stops you until Goldenrod is built), the Day Care house and its fenced yard, open
    grass with the trainers, the Ilex Forest gate at the bottom (Route 5's gate, entry tiles
    (14,42) (15,42)), and down the west side the water that leads to the Cooltrainers' beach
    (x2-7, y43-47), reachable only by Surf. Legend: the jmap helpers in tools/reclamation.py.
    """
    mp = route34_build()
    seen, allw = reach(mp.m, (14, 41))
    beach = {(x, y) for (x, y) in allw if x < 8 and y > 41}
    yx, yy, yw, yh = route34_YARD
    closed = {(x, y) for (x, y) in allw if (yx < x < yx + yw - 1 and yy < y < yy + yh - 1) or y > 42}
    assert (10, 0) in seen and (16, 16) in seen, 'lane or Day Care door cut off'
    assert not beach & seen, 'the beach must need Surf'
    assert allw - seen == beach | closed, sorted(allw - seen - beach - closed)
    mp.write('Route34')
    layouts_json_upsert([layout_entry('Route34', 'LAYOUT_ROUTE34', mp.m, 'gTileset_General', 'gTileset_PalletTown')])
