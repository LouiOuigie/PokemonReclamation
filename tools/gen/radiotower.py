"""Goldenrod's Radio Tower (1F-5F) and the Goldenrod Underground: the tunnel, Team Rocket's switch
rooms and the warehouse where the Director is held."""
import os
import struct
from collections.abc import Sequence
from gen.common import SOLID, WALK, append_tileset, layout_entry, layouts_json_upsert, write_layout_bins
from gen.hideout import CRATE, COMPUTERS, LOCKERS_WALL, add, hideout_floor, obj, objs
from tbd import GAME

Cell = tuple[int, int]

# ---------------------------------------------------------------------------------------------
# gen_radio_tower_tiles
#
# The Radio Tower is drawn in FireRed's Game Freak office look (Building + Condominiums). Its
# staircases are two cells wide beside a one-cell landing that warps: a down staircase stands left
# of its landing, an up staircase right of it. Crystal has staircases in map corners where that
# side is off the map, so mirrored copies are appended to the Condominiums tileset (no new tiles:
# the same tiles flipped), with landings that warp the other way.
CONDO = 'secondary/condominiums'
CONDO_ORIG_TILES, CONDO_ORIG_METATILES = 0, 215     # tiles: none are added (tiles.png kept whole)
DOWN = {'top': [0x2A2, 0x2A3], 'bottom': [0x2AA, 0x2AB], 'landing': 0x2F0, 'below': 0x2AC}  # left of the landing
UP = {'wall': [0x2AE, 0x2AF], 'top': [0x2B6, 0x2B7], 'bottom': [0x2BE, 0x2BF], 'landing': 0x2F1, 'below': 0x2AD}
MIRROR_FROM = [0x2A3, 0x2A2, 0x2AB, 0x2AA, 0x2AC, 0x2F0,          # down, mirrored: right of its landing
               0x2AF, 0x2AE, 0x2B7, 0x2B6, 0x2BF, 0x2BE, 0x2AD, 0x2F1]  # up, mirrored: left of it
_m = {i: 0x280 + CONDO_ORIG_METATILES + k for k, i in enumerate(MIRROR_FROM)}
DOWN_R = {'top': [_m[0x2A3], _m[0x2A2]], 'bottom': [_m[0x2AB], _m[0x2AA]], 'landing': _m[0x2F0], 'below': _m[0x2AC]}
UP_L = {'wall': [_m[0x2AF], _m[0x2AE]], 'top': [_m[0x2B7], _m[0x2B6]], 'bottom': [_m[0x2BF], _m[0x2BE]],
        'landing': _m[0x2F1], 'below': _m[0x2AD]}
# MB_DOWN_LEFT_STAIR_WARP 0x6F -> DOWN_RIGHT 0x6E; MB_UP_RIGHT_STAIR_WARP 0x6C -> UP_LEFT 0x6D
MIRROR_BEHAVIOUR = {0x2F0: 0x6E, 0x2F1: 0x6D}
# The reception counter's top, as a counter (MB_COUNTER 0x80): the player talks to the staff across it.
COUNTER_TALK = 0x280 + CONDO_ORIG_METATILES + len(MIRROR_FROM)


def _u(path: str, f: str) -> tuple[int, ...]:
    return struct.unpack('<%d%s' % (os.path.getsize(path) // struct.calcsize(f), f), open(path, 'rb').read())


def gen_radio_tower_tiles(argv: Sequence[str] = ()) -> None:
    """Append mirrored staircases and a talk-across counter to pokeTBD/data/tilesets/secondary/condominiums."""
    ts = os.path.join(GAME, 'data/tilesets', CONDO)
    meta, attr = _u(os.path.join(ts, 'metatiles.bin'), 'H'), _u(os.path.join(ts, 'metatile_attributes.bin'), 'I')
    metas, attrs = [], []
    for m in MIRROR_FROM:
        k = m - 0x280
        e = meta[k * 8:k * 8 + 8]
        for layer in (e[:4], e[4:]):                 # top-left, top-right, bottom-left, bottom-right
            metas += [x ^ 0x400 for x in (layer[1], layer[0], layer[3], layer[2])]
        a = attr[k]
        if m in MIRROR_BEHAVIOUR:
            a = (a & ~0x1FF) | MIRROR_BEHAVIOUR[m]
        attrs.append(a)
    k = 0x2D6 - 0x280                                # COUNTER_TALK: the counter top, unflipped
    metas += list(meta[k * 8:k * 8 + 8])
    attrs.append((attr[k] & ~0x1FF) | 0x80)
    from PIL import Image
    ntiles = Image.open(os.path.join(ts, 'tiles.png')).height // 8 * 16
    append_tileset(ts, ntiles, CONDO_ORIG_METATILES, [], metas, attrs)
    print('appended %d metatiles from 0x%X' % (len(attrs), 0x280 + CONDO_ORIG_METATILES))


# ---------------------------------------------------------------------------------------------
# gen_radio_tower_1f ... gen_radio_tower_5f
#
# Crystal's floors are 18x8; ours have one wall row more on top (FireRed's walls are two cells
# high), so Crystal's (x, y) is our (x, y + 1). Walkability is Crystal's cell for cell, except the
# floor a staircase picture stands on (WALLED, beside each landing). Walls, borders and shading
# come from the hideout's drawer with the office's metatiles.
OFFICE = dict(FLOOR=0x281, SHADE=0x282, EDGE=0x29A, EDGE_SHADE=0x299, EDGE_CORNER_W=0x29A, EDGE_CORNER_E=0x299,
              VOID=0x008, FACE_HI=0x289, FACE_LO=0x291, FACE_ONE=0x291,
              FACE_END={(f, s): {'hi': 0x289, 'lo': 0x291}[f] for f in ('hi', 'lo') for s in 'ew'},
              BORDER_W=0x290, BORDER_E=0x294, BORDER_SW=0x298, BORDER_SE=0x29C, BORDER_NW=0x288, BORDER_NE=0x28C,
              SHUTTER=(0x290, 0x290),          # the 3F card-key shutter: a wall until the key opens it
              PARTITION={'': 0x290, 'e': 0x291, 'w': 0x291, 'ew': 0x291, 's': 0x290, 'n': 0x290, 'ns': 0x290,
                         'se': 0x290, 'sw': 0x290, 'ne': 0x290, 'nw': 0x290},
              CROSS=0x290)
PLANT_TOP, PLANT_TOP_WALL, PLANT_POT = 0x2C8, 0x2CA, 0x2D0
DESK = (0x29D, 0x29E, 0x29F)           # yellow office desk: left end, middle, right end
DESK_TOP = (0x295, 0x296, 0x297)        # its computer, drawn on the floor cell behind it
DESK_FRONT = (0x2A5, 0x2A6, 0x2A7)      # its front, drawn on the floor cell in front
SHELF_TOP, SHELF, SHELF_BASE = (0x2ED, 0x2EE), (0x2F5, 0x2F6), (0x2EF, 0x2F7)
POSTER = 0x2FD                          # a notice on the lower wall (Crystal's signs)
MAT, MAT_BELOW = 0x2E9, 0x01B           # the way out (MB_SOUTH_ARROW_WARP), the door frame under it
CARD_SLOT = 0x28B                       # the card-key reader by the 3F shutter
COUNTER = 0x2D6                         # the yellow table's top: the reception counter
BOOTH = (0x2F5, 0x2F6)                  # a studio's equipment (Crystal's walls inside the studio)
STUDIO_WINDOW = (0x2C2, 0x2C3)          # the studio's glass, in its top wall
W = 18


class Floor:
    """One tower floor's furniture, decor (pictures on walkable cells) and staircases."""

    def __init__(self) -> None:
        self.furniture: dict[Cell, int] = {}
        self.decor: dict[Cell, int] = {}
        self.walled: set[Cell] = set()
        self.warp_tiles: dict[Cell, int] = {}

    def put(self, cells: dict[Cell, int]) -> None:
        assert not self.furniture.keys() & cells.keys(), sorted(self.furniture.keys() & cells.keys())
        self.furniture |= cells

    def plant(self, x: int, y: int, on_wall: bool = False) -> None:
        """A potted plant, its leaves at (x, y)."""
        self.put({(x, y): PLANT_TOP_WALL if on_wall else PLANT_TOP, (x, y + 1): PLANT_POT})

    def desk(self, x: int, y: int, n: int = 2, computer: bool = True, front: bool = True) -> None:
        """A desk N cells wide at row y; its computer behind it and its front are drawn on the floor."""
        pick = lambda t, i: t[0] if i == 0 else t[2] if i == n - 1 else t[1]
        self.put({(x + i, y): pick(DESK, i) for i in range(n)})
        if computer:
            self.decor |= {(x + i, y - 1): pick(DESK_TOP, i) for i in range(n)}
        if front:
            self.decor |= {(x + i, y + 1): pick(DESK_FRONT, i) for i in range(n)}

    def shelf(self, x: int, y: int, n: int = 2) -> None:
        """Bookshelves N wide: their top in the wall row y - 1, the shelves at y, their foot at y + 1."""
        self.put({(x + i, y - 1): SHELF_TOP[i % 2] for i in range(n)} | {(x + i, y): SHELF[i % 2] for i in range(n)})
        self.decor |= {(x + i, y + 1): SHELF_BASE[i % 2] for i in range(n)}

    def stairs(self, x: int, kind: dict, side: str) -> None:
        """A staircase whose landing (the warp) is (x, 1), its picture on SIDE ('l' or 'r') in
        rows 0-2 (an up staircase) or 1-2 (down)."""
        px = x - 2 if side == 'l' else x + 1
        self.warp_tiles[x, 1] = kind['landing']
        self.decor[x, 2] = kind['below']
        cells = {(px + i, 1): kind['top'][i] for i in (0, 1)} | {(px + i, 2): kind['bottom'][i] for i in (0, 1)}
        if 'wall' in kind:
            cells |= {(px + i, 0): kind['wall'][i] for i in (0, 1)}
        self.put(cells)
        self.walled |= {(px, 2), (px + 1, 2)}

    def poster(self, x: int) -> None:
        self.put({(x, 1): POSTER})


def floor_1f() -> Floor:
    f = Floor()
    f.stairs(15, UP, 'r')                       # to 2F
    f.put({(0, 2): DESK[1]})                    # the receptionist's computer (Crystal's PC)
    for x in (5, 6, 7, 9, 10, 11):
        f.plant(x, 1, on_wall=True)
    f.poster(3)
    f.poster(13)
    f.put({(x, 6): COUNTER for x in (4, 13)} | {(x, 6): COUNTER_TALK for x in range(5, 13)}
          | {(x, y): COUNTER for x in (4, 13) for y in (7, 8)})
    return f


def floor_2f() -> Floor:
    f = Floor()
    f.stairs(0, UP, 'r')                        # to 3F
    f.stairs(15, DOWN, 'l')                     # to 1F
    f.shelf(9, 2, 3)
    f.poster(3)
    f.poster(5)
    for y in (5, 7):
        f.plant(0, y)
    f.put({(4, 5): SHELF_TOP[0], (5, 5): SHELF_TOP[1], (4, 6): SHELF[0], (5, 6): SHELF[1]})
    f.plant(6, 5)
    f.plant(7, 5)
    f.put({(5, 7): DESK[1]})                    # a small table
    f.put({(15, 6): DESK[1], (16, 6): BOOTH[0], (15, 7): BOOTH[0], (16, 7): BOOTH[1]})   # the studio
    return f


def floor_3f() -> Floor:
    f = Floor()
    f.stairs(0, DOWN_R, 'r')                    # to 2F
    f.stairs(7, UP, 'r')                        # to 4F (west)
    f.stairs(17, UP_L, 'l')                     # to 4F (east, past the card-key shutter)
    for x in (11, 12, 13):
        f.plant(x, 1, on_wall=True)
    f.poster(3)
    f.put({(14, 3): CARD_SLOT})
    for x, y in ((3, 4), (7, 4), (2, 7), (6, 7), (10, 7)):
        f.desk(x, y)
    f.plant(0, 7)
    f.plant(13, 7)
    return f


def floor_4f() -> Floor:
    f = Floor()
    f.stairs(0, UP, 'r')                        # to 5F (west)
    f.stairs(9, DOWN, 'l')                      # to 3F (west)
    f.stairs(12, UP, 'r')                       # to 5F (east)
    f.stairs(17, DOWN, 'l')                     # to 3F (east)
    for x in (3, 4, 5):
        f.plant(x, 1, on_wall=True)
    for x, y in ((5, 4), (1, 6), (7, 6)):
        f.desk(x, y)
    f.put({(15, 6): DESK[1], (16, 6): BOOTH[0], (15, 7): BOOTH[0], (16, 7): BOOTH[1]})   # the studio
    return f


def floor_5f() -> Floor:
    f = Floor()
    f.stairs(0, DOWN_R, 'r')                    # to 4F (west)
    f.stairs(12, DOWN, 'l')                     # to 4F (east)
    f.plant(5, 1, on_wall=True)
    f.plant(8, 1, on_wall=True)
    f.plant(9, 1, on_wall=True)
    f.shelf(16, 2, 2)
    f.poster(3)
    f.desk(1, 4)
    f.put({(3, 5): SHELF_TOP[0], (3, 6): SHELF[0]})   # the Director's cabinet
    f.desk(4, 6, computer=False)
    f.put({(11, 6): DESK[1], (12, 6): BOOTH[0], (11, 7): BOOTH[0], (12, 7): BOOTH[1]})   # the studio
    return f


TOWER = {1: floor_1f, 2: floor_2f, 3: floor_3f, 4: floor_4f, 5: floor_5f}
CARD_KEY_DOOR = [(15, 4), (15, 5), (15, 6)]     # 3F: Crystal's shutter column, wall until the key is used
CARD_KEY_OPEN = {p: 0x281 for p in CARD_KEY_DOOR}


def tower_floor(n: int) -> tuple[list[list[int]], list[str]]:
    f = TOWER[n]()
    door = CARD_KEY_DOOR if n == 3 else []
    behind_counter = frozenset((x, y) for x in range(5, 13) for y in (7, 8)) if n == 1 else frozenset()
    rows, plan = hideout_floor(f'RadioTower_{n}F', (f'RadioTower{n}F', f.furniture, door, {}), look=OFFICE, top=1,
                               walled=frozenset(f.walled), warp_tiles=f.warp_tiles, islands=behind_counter)
    for x in range(W):                            # the top wall: what Crystal has between its furniture
        for y, m in ((0, OFFICE['FACE_HI']), (1, OFFICE['FACE_LO'])):
            if (x, y) not in f.furniture and plan[y][x] in '#=':
                rows[y][x] = SOLID | m
    for (x, y), m in f.decor.items():
        assert not rows[y][x] & SOLID, ('decor on a solid cell', n, x, y)
        rows[y][x] = WALK | m
    if n == 1:                                    # the way out: a mat over the door frame below
        for x in (2, 3):
            rows[8][x] = WALK | MAT
        rows.append([SOLID | (MAT_BELOW if x in (2, 3) else OFFICE['VOID']) for x in range(W)])
        plan.append(''.join('m' if x in (2, 3) else ' ' for x in range(W)))
    return rows, plan


def gen_tower(n: int) -> None:
    rows, plan = tower_floor(n)
    name = f'RadioTower_{n}F'
    print(name, '(. floor, W stairs landing, # wall, = partition, F furniture, D card-key shutter)')
    for line in plan:
        print(line)
    write_layout_bins(name, rows, [SOLID | OFFICE['VOID']] * 4)
    layouts_json_upsert([layout_entry(name, f'LAYOUT_RADIO_TOWER_{n}F', rows, 'gTileset_Building',
                                      'gTileset_Condominiums')])


def gen_radio_tower_1f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/RadioTower_1F (Building + Condominiums tilesets)."""
    gen_tower(1)


def gen_radio_tower_2f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/RadioTower_2F (Building + Condominiums tilesets)."""
    gen_tower(2)


def gen_radio_tower_3f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/RadioTower_3F (Building + Condominiums tilesets)."""
    gen_tower(3)


def gen_radio_tower_4f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/RadioTower_4F (Building + Condominiums tilesets)."""
    gen_tower(4)


def gen_radio_tower_5f(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/RadioTower_5F (Building + Condominiums tilesets)."""
    gen_tower(5)


# ---------------------------------------------------------------------------------------------
# gen_goldenrod_switch_rooms, gen_goldenrod_warehouse
#
# Team Rocket's rooms under the Department Store, in the hideout's look (Building + SilphCo):
# Crystal's terrain cell for cell. The switch rooms are Crystal's GoldenrodUndergroundSwitch-
# RoomEntrances without its two entrance huts (rows 18 on: our huts are FireRed's Underground
# Path entrances). Its eleven shutters (Crystal's ugdoor_def) are wall until the switches open
# them: doors 1-6 are 2x2 blocks in the thick walls between the corridors, doors 7-11 one-cell
# columns in the partitions (only the left cell of Crystal's 2x2 block was wall).
UG_DOORS: list[list[Cell]] = (
    [[(x + i, y + j) for j in (0, 1) for i in (0, 1)] for x, y in ((16, 6), (10, 6), (2, 6), (2, 10), (10, 10), (16, 10))]
    + [[(x, y), (x, y + 1)] for x, y in ((12, 8), (6, 8), (12, 12), (6, 12), (18, 12))])
SWITCHES = [(16, 1), (10, 1), (2, 1)]             # Crystal's bg events, switches 1-3, in the top wall
EMERGENCY_SWITCH = (20, 11)


def switch_rooms() -> tuple[list[list[int]], list[str]]:
    one = [[COMPUTERS[0][1]], [COMPUTERS[1][1]]]   # one computer cell over its base
    furniture = objs(*(obj(x, y - 1, one) for x, y in SWITCHES), obj(EMERGENCY_SWITCH[0], 10, one))
    door = [p for d in UG_DOORS for p in d]
    return hideout_floor('GoldenrodUnderground_SwitchRooms',
                         ('GoldenrodUndergroundSwitchRoomEntrances', furniture, door, {}), height=18)


# The warehouse: Crystal's crates as FireRed's (the walls between them are partitions).
WAREHOUSE_CRATES = [(2, 2, 2, 4), (10, 2, 4, 2), (10, 6, 4, 2), (10, 8, 2, 2), (6, 14, 2, 2), (12, 14, 6, 2)]


def warehouse() -> tuple[list[list[int]], list[str]]:
    furniture = objs(*(obj(x, y, [[CRATE] * w] * h) for x, y, w, h in WAREHOUSE_CRATES))
    return hideout_floor('GoldenrodUnderground_Warehouse', ('GoldenrodUndergroundWarehouse', furniture, [], {}))


def gen_rooms(name: str, lid: str, rows: list[list[int]], plan: list[str]) -> None:
    print(name, '(. floor, W warp pad, # room wall, = partition, F furniture, D shutter)')
    for line in plan:
        print(line)
    write_layout_bins(name, rows, [SOLID | 0x008] * 4)
    layouts_json_upsert([layout_entry(name, lid, rows, 'gTileset_Building', 'gTileset_SilphCo')])


def gen_goldenrod_switch_rooms(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/GoldenrodUnderground_SwitchRooms (Building + SilphCo tilesets)."""
    gen_rooms('GoldenrodUnderground_SwitchRooms', 'LAYOUT_GOLDENROD_UNDERGROUND_SWITCH_ROOMS', *switch_rooms())


def gen_goldenrod_warehouse(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/GoldenrodUnderground_Warehouse (Building + SilphCo tilesets)."""
    gen_rooms('GoldenrodUnderground_Warehouse', 'LAYOUT_GOLDENROD_UNDERGROUND_WAREHOUSE', *warehouse())


# ---------------------------------------------------------------------------------------------
# gen_goldenrod_underground
#
# The shopping tunnel between Goldenrod's two Underground huts, in FireRed's Underground Path
# look (Building + UndergroundPath). That tileset draws only a straight tunnel, so this is not
# Crystal's L-shaped map: a tunnel 8 cells wide and Crystal's 36 long, its north stairs top right
# and its south stairs bottom left as FireRed's, and Crystal's side passage to the locked basement
# door is a third staircase on the east side (TUNNEL_BASEMENT), shut (solid landing) until the
# BASEMENT KEY opens it.
TUNNEL_H = 36
TUNNEL_TOP = [[0x283, 0x284, 0x285, 0x285, 0x285, 0x285, 0x286, 0x287],
              [0x28B, 0x28C, 0x29D, 0x28D, 0x28D, 0x2AE, 0x2AF, 0x28F],
              [0x293, 0x294, 0x295, 0x295, 0x295, 0x2B6, 0x2B7, 0x297],
              [0x293, 0x288, 0x289, 0x289, 0x2C3, 0x2BE, 0x2BF, 0x297],
              [0x293, 0x288, 0x289, 0x289, 0x289, 0x2C6, 0x2C7, 0x297]]
TUNNEL_ROW = [0x293, 0x288, 0x289, 0x289, 0x289, 0x289, 0x28A, 0x297]
TUNNEL_BOTTOM = [[0x293, 0x2AC, 0x289, 0x289, 0x289, 0x289, 0x28A, 0x297],
                 [0x293, 0x2B4, 0x2B5, 0x289, 0x289, 0x289, 0x28A, 0x297],
                 [0x293, 0x2BC, 0x2BD, 0x2C2, 0x289, 0x289, 0x28A, 0x297],
                 [0x29B, 0x2C4, 0x2C5, 0x289, 0x289, 0x289, 0x29E, 0x29F],
                 [0x2A3, 0x2A4, 0x2A5, 0x2A5, 0x2A5, 0x2A5, 0x2A6, 0x2A7]]
TUNNEL_SOLID = {0x283, 0x284, 0x285, 0x286, 0x287, 0x28B, 0x28C, 0x29D, 0x28D, 0x28F, 0x2AE, 0x2AF, 0x293, 0x297,
                0x2B6, 0x2B7, 0x2BE, 0x2BF, 0x2C6, 0x2C7, 0x2B4, 0x2B5, 0x2BC, 0x2BD, 0x29B, 0x2C4, 0x2C5, 0x29F,
                0x2A3, 0x2A4, 0x2A5, 0x2A6, 0x2A7}
TUNNEL_NORTH, TUNNEL_SOUTH = (4, 3), (3, 33)        # the landings (warps) of the hut stairs
TUNNEL_BASEMENT = (4, 9)                            # the basement staircase's landing (locked)
TUNNEL_BASEMENT_OPEN = 0x2C3


def tunnel() -> list[list[int]]:
    rows = [list(r) for r in TUNNEL_TOP] + [list(TUNNEL_ROW) for _ in range(TUNNEL_H - 10)] + [list(r) for r in TUNNEL_BOTTOM]
    bx, by = TUNNEL_BASEMENT
    for dy, pair in enumerate(([0x2B6, 0x2B7], [0x2BE, 0x2BF], [0x2C6, 0x2C7]), -1):
        rows[by + dy][5:7] = pair
    rows[by][bx] = TUNNEL_BASEMENT_OPEN
    out = [[m | (SOLID if m in TUNNEL_SOLID else WALK) for m in row] for row in rows]
    out[by][bx] = SOLID | TUNNEL_BASEMENT_OPEN
    assert len(out) == TUNNEL_H and rows[TUNNEL_NORTH[1]][TUNNEL_NORTH[0]] == 0x2C3
    assert rows[TUNNEL_SOUTH[1]][TUNNEL_SOUTH[0]] == 0x2C2
    return out


def gen_goldenrod_underground(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/GoldenrodUnderground (Building + UndergroundPath tilesets)."""
    rows = tunnel()
    for row in rows:
        print(''.join('#' if b & SOLID else '.' for b in row))
    write_layout_bins('GoldenrodUnderground', rows, 'UndergroundPath_NorthSouthTunnel')
    layouts_json_upsert([layout_entry('GoldenrodUnderground', 'LAYOUT_GOLDENROD_UNDERGROUND', rows,
                                      'gTileset_Building', 'gTileset_UndergroundPath')])
