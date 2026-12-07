"""Team Rocket's hideout under Mahogany Town: Crystal's three basement floors cell for cell."""
from collections.abc import Sequence
from gen.common import SOLID, WALK, layout_entry, layouts_json_upsert, write_layout_bins
from gen.unioncave import crystal_warps
from tbd import crystal_collision

# ---------------------------------------------------------------------------------------------
# gen_rocket_base_b1f, gen_rocket_base_b2f, gen_rocket_base_b3f

# Crystal's floors are 30x18 cells (Crystal (x, y) is our (x, y)), drawn with FireRed's own
# Rocket Hideout tiles (Building + SilphCo). The floor is Crystal's floor, all of it reached from
# the warps once the locked doors are open (asserted).
#
# FireRed draws two kinds of wall, and Crystal's walls are split between them:
# - A wall mass at least 2x2 cells (the map's outer walls) is a room wall: a teal wall face
#   above the floor (two cells, or one where the wall is one cell deep), black void with a white
#   border beside the floor, and the room's bottom edge drawn in the last floor row, as FireRed does.
# - A wall one cell thick (Crystal's inner walls) is a teal partition, as in FireRed's B2F/B3F
#   maze: end caps, corners and crossings picked from its partition neighbours.
# Crystal's solid furniture is drawn as FireRed's: Persian statues (the security cameras),
# crates, computers, lockers (Crystal's bookshelves), plants, tables, desks, the radio transmitter.
# Every stairway and the warp panel is Silph Co's warp pad (one cell, warps when stepped on, as
# Crystal's stairs do; FireRed's staircases are 3x3 and would cover cells that Crystal has as
# floor). A warp on plain floor in Crystal (B1F (25,2), where the trap panel lands you) stays floor.
# The locked doors are an orange shutter in the partition row, shut until a script opens it.

FLOOR, SHADE = 0x281, 0x282                          # plain floor; shaded below a wall face, beside a border
EDGE, EDGE_SHADE = 0x29A, 0x299                      # last floor row: the room's bottom edge (and shaded)
EDGE_CORNER_W, EDGE_CORNER_E = 0x2B4, 0x2B3          # the bottom edge turning down a border below
VOID = 0x008
FACE_HI, FACE_LO, FACE_ONE = 0x289, 0x291, 0x289     # wall face: upper cell, lower cell, one cell deep
FACE_END = {('hi', 'e'): 0x2DE, ('lo', 'e'): 0x2E6, ('hi', 'w'): 0x2DF, ('lo', 'w'): 0x2E7}  # floor beside it
BORDER_W, BORDER_E = 0x290, 0x294                    # border with floor to its east / west
BORDER_SW, BORDER_SE = 0x298, 0x29C                  # its bottom end
BORDER_NW, BORDER_NE = 0x288, 0x28C                  # its top end, beside a wall face
PAD = 0x390                                          # Silph Co's warp pad, MB_REGULAR_WARP
SHUTTER = 0x318, 0x319                               # the locked door, left and right cell
# partition piece by which neighbours are partition too (a door between two bars gets their end caps,
# so the doorway looks right open or shut)
PARTITION = {'': 0x2E5, 'e': 0x2A5, 'w': 0x29F, 'ew': 0x2A7, 's': 0x29D, 'n': 0x2AE, 'ns': 0x29E,
             'se': 0x28D, 'sw': 0x28E, 'ne': 0x295, 'nw': 0x296}
CROSS = 0x2A6                                        # four neighbours
HIDEOUT_LOOK = dict(FLOOR=FLOOR, SHADE=SHADE, EDGE=EDGE, EDGE_SHADE=EDGE_SHADE, EDGE_CORNER_W=EDGE_CORNER_W,
                    EDGE_CORNER_E=EDGE_CORNER_E, VOID=VOID, FACE_HI=FACE_HI, FACE_LO=FACE_LO, FACE_ONE=FACE_ONE,
                    FACE_END=FACE_END, BORDER_W=BORDER_W, BORDER_E=BORDER_E, BORDER_SW=BORDER_SW,
                    BORDER_SE=BORDER_SE, BORDER_NW=BORDER_NW, BORDER_NE=BORDER_NE, PAD=PAD, SHUTTER=SHUTTER,
                    PARTITION=PARTITION, CROSS=CROSS)

STATUE = [[0x240], [0x248]]
PLANT = [[0x300], [0x308]]
COMPUTERS = [[0x305, 0x306, 0x307], [0x30D, 0x30E, 0x30F]]
LOCKERS_WALL = [[0x2C6, 0x2C7], [0x2D6, 0x2D7]]      # against a wall face (teal behind the top)
LOCKERS_FLOOR = [[0x2CE, 0x2CF], [0x2D6, 0x2D7]]     # free-standing (floor behind the top)
CRATE = 0x099
# Silph Co's grey office table, one row deep (left end, middle, right end). Its white desks are
# four rows deep and Crystal's desks one, so a white desk row looked cut off (the project owner's
# note); its big grey meeting table read as a blank rectangle and is two of these instead.
DESK = [0x2C0, 0x2C1, 0x2C2]
DESK_SHORT = [[DESK[0], DESK[2]]]                     # two cells wide
# the radio transmitter, 6x6: two of Silph Co's generators over a bank of computers
TRANSMITTER = [[0x3A5, 0x3A6, 0x3A7] * 2, [0x3AD, 0x3AE, 0x3AF] * 2, [0x3B5, 0x3B6, 0x3B7] * 2,
               [0x3BD, 0x3BE, 0x3BF] * 2, COMPUTERS[0] * 2, COMPUTERS[1] * 2]


def obj(x0: int, y0: int, rows: list[list[int]]) -> dict[tuple[int, int], int]:
    """A piece of furniture with its top-left cell at (x0, y0)."""
    return {(x0 + dx, y0 + dy): m for dy, row in enumerate(rows) for dx, m in enumerate(row)}


def objs(*pieces: dict[tuple[int, int], int]) -> dict[tuple[int, int], int]:
    out: dict[tuple[int, int], int] = {}
    for p in pieces:
        assert not out.keys() & p.keys(), ('furniture overlaps', out.keys() & p.keys())
        out |= p
    return out


B1F_FURNITURE = objs(
    *(obj(x, y, STATUE) for x, y in [(6, 0), (24, 0), (24, 4), (8, 14), (22, 14)]),  # the cameras
    obj(8, 6, [[CRATE] * 6] * 2), obj(26, 10, [[CRATE] * 2] * 2),
    obj(18, 10, [r[:2] for r in COMPUTERS]),                    # the secret switch is (19, 11)
    obj(20, 10, LOCKERS_FLOOR),                                 # Crystal's bookshelves
    obj(13, 12, PLANT), obj(14, 12, PLANT))
B2F_FURNITURE = objs(
    obj(12, 4, TRANSMITTER),
    obj(24, 6, [r + r[:1] for r in COMPUTERS]),
    obj(24, 8, DESK_SHORT))
B3F_FURNITURE = objs(
    obj(8, 0, [r[:2] for r in COMPUTERS]), obj(10, 0, [r * 2 for r in LOCKERS_WALL]),
    obj(8, 2, DESK_SHORT), obj(11, 3, [DESK, DESK]),
    obj(8, 6, PLANT), obj(13, 6, PLANT), obj(2, 12, PLANT), obj(2, 14, PLANT),
    obj(4, 12, [r * 2 for r in LOCKERS_FLOOR]), obj(9, 13, [DESK, DESK]),
    obj(20, 6, [DESK * 2]), obj(20, 10, [DESK * 2]))

# The locked doors. Crystal's changeblock swaps the 2x2 block at the door's top-left cell, but
# only one row of it is wall while shut (the other is floor before and after): these cells.
B2F_DOOR = [(14, 12), (15, 12)]
B3F_DOOR = [(10, 9), (11, 9)]
# Opened: setmetatile X, Y, ID, FALSE for each cell of the 2x2 block (the floor row is unchanged).
B2F_DOOR_OPEN = {(14, 12): FLOOR, (15, 12): FLOOR, (14, 13): FLOOR, (15, 13): FLOOR}
B3F_DOOR_OPEN = {(10, 8): FLOOR, (11, 8): FLOOR, (10, 9): FLOOR, (11, 9): FLOOR}

FLOORS = {  # our layout: (Crystal map, furniture, locked door cells, door-open metatiles)
    'TeamRocketBase_B1F': ('TeamRocketBaseB1F', B1F_FURNITURE, [], {}),
    'TeamRocketBase_B2F': ('TeamRocketBaseB2F', B2F_FURNITURE, B2F_DOOR, B2F_DOOR_OPEN),
    'TeamRocketBase_B3F': ('TeamRocketBaseB3F', B3F_FURNITURE, B3F_DOOR, B3F_DOOR_OPEN),
}
Cell = tuple[int, int]
N, S, E, WEST = (0, -1), (0, 1), (1, 0), (-1, 0)


def add(p: Cell, d: Cell) -> Cell:
    return p[0] + d[0], p[1] + d[1]


def flood(open_: set[Cell], starts: list[Cell]) -> set[Cell]:
    seen, todo = set(starts), list(starts)
    while todo:
        p = todo.pop()
        for d in (N, S, E, WEST):
            q = add(p, d)
            if q in open_ and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


def hideout_floor(layout: str, spec: tuple | None = None, height: int | None = None, look: dict | None = None,
                  top: int = 0, walled: frozenset[Cell] = frozenset(), warp_tiles: dict[Cell, int] | None = None,
                  islands: frozenset[Cell] = frozenset(),
                  ) -> tuple[list[list[int]], list[str]]:
    """The block grid of one floor (doors shut) and its plan, one letter a cell. SPEC is
    (Crystal map, furniture, locked door cells, door-open metatiles) for a map not in FLOORS (the
    Goldenrod Underground's rooms); HEIGHT keeps only Crystal's top rows. LOOK replaces metatiles
    of HIDEOUT_LOOK (the Radio Tower's office look). TOP wall rows go above Crystal's map (FireRed
    walls are two cells high), moving its cells down; WALLED cells (ours) become wall, as where a
    staircase picture stands on Crystal's floor; WARP_TILES draws those warps (default PAD); ISLANDS are
    floor no warp reaches (behind the Radio Tower's reception counter)."""
    L = HIDEOUT_LOOK | (look or {})
    cmap, furniture, door, door_open = spec or FLOORS[layout]
    if isinstance(cmap, str):
        coll, cwarps = crystal_collision(cmap)[0], crystal_warps(cmap)
    else:                                                   # a plan of our own (the Radio Tower), in Crystal's terms
        (coll, cwarps), cmap = cmap, layout
    W, H = max(coll)[0] + 1, (height or max(coll)[1] + 1) + top
    coll = {(x, y + top): c for (x, y), c in coll.items() if y + top < H}
    coll |= {(x, y): 'WALL' for x in range(W) for y in range(top)}
    coll |= {p: 'WALL' for p in walled}
    steps = ('LADDER', 'WARP_PANEL', 'DOOR', 'WARP_CARPET_DOWN', 'STAIRCASE')
    crystal_walk = {p for p, c in coll.items() if c == 'FLOOR' or c in steps}
    assert set(coll.values()) <= {'FLOOR', 'WALL', 'COUNTER', 'BOOKSHELF', 'PC', *steps}, cmap
    warps = [(x, y + top) for x, y in cwarps if y + top < H]
    pads = [p for p in warps if coll[p] != 'FLOOR']          # stairs and the panel; the rest only land you
    assert all(p not in crystal_walk for p in door), ('door not shut in Crystal', cmap)
    walk = (flood(crystal_walk | set(door), warps) | islands) - set(door)
    assert walk == crystal_walk, ('Crystal floor out of reach', cmap, sorted(crystal_walk - walk))
    assert not walk & furniture.keys(), ('furniture on the floor', cmap, walk & furniture.keys())

    inside = lambda p: 0 <= p[0] < W and 0 <= p[1] < H
    wall = lambda p: not inside(p) or (p not in walk and p not in furniture and p not in door)
    thick = lambda p: wall(p) and any(all(wall((p[0] + ox + i, p[1] + oy + j)) for i in (0, 1) for j in (0, 1))
                                      for ox in (-1, 0) for oy in (-1, 0))
    partition = lambda p: inside(p) and wall(p) and not thick(p)
    open_ = lambda p: inside(p) and not thick(p)            # floor, furniture, door or partition

    def face(p: Cell) -> str | None:
        """'lo' for a room wall cell with floor below, 'hi' for the room wall cell above that."""
        if not (inside(p) and thick(p)):
            return None
        if open_(add(p, S)):
            return 'lo'
        q = add(p, S)
        return 'hi' if inside(q) and thick(q) and open_(add(q, S)) else None

    def room_wall(p: Cell) -> int:
        f = face(p)
        if f:
            for side, d in (('e', E), ('w', WEST)):
                if add(p, d) in walk:
                    return L['FACE_END'][f, side]
            return L['FACE_HI'] if f == 'hi' else L['FACE_LO'] if face(add(p, N)) == 'hi' else L['FACE_ONE']
        if open_(add(p, E)):
            return L['BORDER_W'] if open_(add(p, (1, 1))) else L['BORDER_SW']
        if open_(add(p, WEST)):
            return L['BORDER_E'] if open_(add(p, (-1, 1))) else L['BORDER_SE']
        for d, top, side in ((E, L['BORDER_NW'], L['BORDER_W']), (WEST, L['BORDER_NE'], L['BORDER_E'])):
            if face(add(p, d)):
                return top if face(add(add(p, d), N)) is None else side
        return L['VOID']

    def partition_piece(p: Cell) -> int:
        key = ''.join(k for k, d in (('n', N), ('s', S), ('e', E), ('w', WEST)) if partition(add(p, d)))
        if len(key) == 3:                                   # a T: the straight bar it leans on
            return L['PARTITION']['ns' if 'ns' in key else 'ew']
        return L['PARTITION'].get(key, L['CROSS'])

    def floor(p: Cell) -> int:
        below = add(p, S)
        if inside(below) and thick(below):
            m = room_wall(below)
            if m in (L['BORDER_W'], L['BORDER_SW']):
                return L['EDGE_CORNER_W']
            if m in (L['BORDER_E'], L['BORDER_SE']):
                return L['EDGE_CORNER_E']
            return L['EDGE_SHADE'] if thick(add(p, WEST)) else L['EDGE']
        return L['SHADE'] if face(add(p, N)) or thick(add(p, WEST)) else L['FLOOR']

    rows, plan = [], []
    for y in range(H):
        row, line = [], ''
        for x in range(W):
            p = (x, y)
            if p in pads:
                b, c = WALK | (warp_tiles or {}).get(p, L['PAD']), 'W'
            elif p in walk:
                b, c = WALK | floor(p), '.'
            elif p in door:                                 # a shutter: left and right cell
                b, c = SOLID | L['SHUTTER'][add(p, WEST) in door and add(p, E) not in door], 'D'
            elif p in furniture:
                b, c = SOLID | furniture[p], 'F'
            elif thick(p):
                b, c = SOLID | room_wall(p), '#'
            else:
                b, c = SOLID | partition_piece(p), '='
            row.append(b)
            line += c
        rows.append(row)
        plan.append(line)

    # Walkability is Crystal's cell for cell, and so is what the warps reach, doors shut and open.
    ours = {(x, y) for y in range(H) for x in range(W) if not rows[y][x] & 0xC00}
    assert ours == crystal_walk, ('walkable cells differ', cmap, sorted(ours ^ crystal_walk))
    opened = {p for p, m in door_open.items() if p in door}
    if door_open:                                           # the 2x2 block holds the door cells
        assert set(door_open) == {add(min(door_open), (dx, dy)) for dx in (0, 1) for dy in (0, 1)} >= set(door)
    assert all(rows[y][x] & 0x3FF == m for (x, y), m in door_open.items() if (x, y) not in door), 'door floor row'
    for extra in (set(), opened):
        assert flood(ours | extra, warps) | islands == flood(crystal_walk | extra, warps) | islands, ('reach differs', cmap, extra)
    return rows, plan


def gen_floor(layout: str) -> None:
    rows, plan = hideout_floor(layout)
    print(layout, '(. floor, W warp pad, # room wall, = partition, F furniture, D locked door)')
    for line in plan:
        print(line)
    write_layout_bins(layout, rows, [SOLID | VOID] * 4)
    layouts_json_upsert([layout_entry(layout, 'LAYOUT_TEAM_ROCKET_BASE_' + layout.split('_')[1],
                                      rows, 'gTileset_Building', 'gTileset_SilphCo')])


def gen_rocket_base_b1f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/TeamRocketBase_B1F (Building + SilphCo tilesets)."""
    gen_floor('TeamRocketBase_B1F')


def gen_rocket_base_b2f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/TeamRocketBase_B2F (Building + SilphCo tilesets)."""
    gen_floor('TeamRocketBase_B2F')


def gen_rocket_base_b3f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/TeamRocketBase_B3F (Building + SilphCo tilesets)."""
    gen_floor('TeamRocketBase_B3F')
