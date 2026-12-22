"""Route 36 generator."""
from collections.abc import Sequence
from gen.common import SOLID, Map, gate_ew, no_cut_trees, layout_entry, layouts_json_upsert, load, reach
from reclamation import crystal_terrain

# ---------------------------------------------------------------------------------------------
# gen_route36

# Crystal's Route 36 cell for cell, shifted 2 right for a tree margin (Crystal (x, y) is our
# (x+2, y)), with 4 rows added below for the Ruins of Alph gate building. The plan is read from
# Crystal's terrain: walkable stays ground, tall grass stays tall grass, and solid becomes trees
# where a whole 2x2 FireRed tree fits (aligned to even x and y), else a one-cell bush (Crystal's
# trees are one cell, FireRed's two by two). Signs and the two gates are placed by hand.
W, H = 64, 22
PARK_GATE = (13, 5)         # Route 8's east-west gate: east door (20,8) = Crystal's (18,8)
RUINS_GATE = (47, 13)       # Route 5's gate (as on Routes 34, 35): entry tiles (49,13) (50,13)
SIGNS = [(31, 1), (23, 7), (47, 11), (57, 7)]   # Crystal (29,1) (21,7) (45,11) (55,7)
LANE = (18, 19)             # Route 35's lane up into Route 36, x18-19 at the bottom
VIOLET_ROWS = range(7, 11)  # the road east into Violet City


def route36_plan() -> list[str]:
    t = crystal_terrain('Route36')
    solid = [[True] * W for _ in range(H)]
    grass = set()
    for (cx, cy), k in t.items():
        solid[cy][cx + 2] = k == 'solid'
        if k == 'grass':
            grass.add((cx + 2, cy))
    for y in VIOLET_ROWS:                 # the margin east of Crystal's edge, on to Violet
        solid[y][62] = solid[y][63] = False
    for y in range(14, H):                # Route 35's lane, two wide (Crystal's is one, beside a tree)
        for x in LANE:
            solid[y][x] = False
    for y in (16, 17):                    # below the Ruins cliff: walkable in Crystal, but unreachable
        for x in range(53, 59):
            solid[y][x] = True
    rows = []
    for y in range(H):
        row = ''
        for x in range(W):
            bx, by = x & ~1, y & ~1
            if (x, y) in SIGNS:
                row += 'S'
            elif not solid[y][x]:
                row += '"' if (x, y) in grass else '.'
            elif by + 1 < H and all(solid[by + j][bx + i] for i in (0, 1) for j in (0, 1)):
                row += 'T'
            else:
                row += 'F'
        rows.append(row)
    return rows


def route36_build() -> Map:
    plan = no_cut_trees(route36_plan(), [(*PARK_GATE, 8, 6), (*RUINS_GATE, 6, 8)])
    mp = Map(plan)
    mp.build()
    gate_ew(mp, *PARK_GATE)
    x, y = PARK_GATE
    mp.m[y + 3][x] |= SOLID                  # its west door: the National Park side is inside
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, *RUINS_GATE)
    x, y = RUINS_GATE
    for j in (6, 7):                         # its far door: the Ruins side is inside the gate
        for i in range(1, 5):
            mp.m[y + j][x + i] |= SOLID
    return mp


def gen_route36(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/Route36 (General + ViridianCity tilesets, as Violet City).

    Crystal's Route 36 read from its terrain: the National Park gate top left (Route 8's
    building, east door (20,8)), Route 35's lane up from the bottom (x18-19), the lane north to
    Route 37 (x27-34, top), the Sudowoodo corridor, the Ruins of Alph gate bottom right (Route
    5's building, entry (49,13) (50,13)) and the road east into Violet City (rows 7-10).
    """
    mp = route36_build()
    for row in mp.plan:
        print(row)
    seen, _ = reach(mp.m, (18, 21))
    for spot in [(21, 8), (30, 0), (49, 12), (63, 8), (37, 9)]:
        assert spot in seen, ('cut off', spot)
    # A connected map is drawn with this map's tilesets, so Route 36 borrows Violet City's
    # secondary tileset (its houses show at the east edge) and uses none of its metatiles itself.
    assert all(t & 0x3FF < 0x280 for row in mp.m for t in row), 'Route 36 uses a secondary metatile'
    mp.write('Route36')
    layouts_json_upsert([layout_entry('Route36', 'LAYOUT_ROUTE36', mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


# ---------------------------------------------------------------------------------------------
# gen_sudowoodo_sprite
#
# Crystal's "weird tree" (gfx/sprites/sudowoodo.png: two 16x16 frames, upright and leaning) in
# FireRed's npc_green palette (Farfetch'd's): the leaf balls green, the trunk brown. FireRed's
# frames are face down, face up, face left (face right is left flipped): upright, upright,
# leaning, so turning it left and right makes it shake.
SUDOWOODO_OUT = 'graphics/object_events/pics/pokemon/sudowoodo.png'
SUDOWOODO_PAL_FROM = 'graphics/object_events/pics/pokemon/farfetchd.png'
#            outline  dark  light   (npc_green indices)
SUDO_LEAF = {0: 10, 85: 9, 170: 8}
SUDO_TRUNK = {0: 13, 85: 4, 170: 6}


def gen_sudowoodo_sprite(argv: Sequence[str] = ()) -> None:
    """Generate game/graphics/object_events/pics/pokemon/sudowoodo.png (OBJ_EVENT_GFX_SUDOWOODO)."""
    import os
    from PIL import Image
    from reclamation import CRYSTAL, GAME
    src = Image.open(os.path.join(CRYSTAL, 'gfx/sprites/sudowoodo.png')).convert('L')
    out = Image.new('P', (48, 16), 0)
    out.putpalette(Image.open(os.path.join(GAME, SUDOWOODO_PAL_FROM)).getpalette())
    for f, sy in enumerate((0, 0, 16)):
        for y in range(16):
            for x in range(16):
                v = src.getpixel((x, sy + y))
                if v == 255:
                    continue                       # transparent
                leaf = y <= 7 and (x <= 5 or x >= 10)
                out.putpixel((f * 16 + x, y), (SUDO_LEAF if leaf else SUDO_TRUNK)[v])
    path = os.path.join(GAME, SUDOWOODO_OUT)
    out.save(path)
    print('wrote', path)
