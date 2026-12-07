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
# of its landing, an up staircase right of it. The tower has staircases in map corners where that
# side is off the map, so mirrored copies are appended to the Condominiums tileset (no new tiles:
# the same tiles flipped), with landings that warp the other way.
CONDO = 'secondary/condominiums'
CONDO_ORIG_TILES, CONDO_ORIG_METATILES = 0, 215     # tiles: none are added (tiles.png kept whole)
DOWN = {'wall': [0x2A4, 0x291], 'top': [0x2A2, 0x2A3], 'bottom': [0x2AA, 0x2AB], 'landing': 0x2F0, 'below': 0x2AC,
        'shadow': [0x285, 0x286]}                                   # left of the landing
UP = {'wall': [0x2AE, 0x2AF], 'top': [0x2B6, 0x2B7], 'bottom': [0x2BE, 0x2BF], 'landing': 0x2F1, 'below': 0x2AD,
      'shadow': [0x287, 0x285]}
MIRROR_FROM = [0x2A3, 0x2A2, 0x2AB, 0x2AA, 0x2AC, 0x2F0,          # down, mirrored: right of its landing
               0x2AF, 0x2AE, 0x2B7, 0x2B6, 0x2BF, 0x2BE, 0x2AD, 0x2F1,  # up, mirrored: left of it
               0x2A4]                                             # the down staircase's post in the wall
_m = {i: 0x280 + CONDO_ORIG_METATILES + k for k, i in enumerate(MIRROR_FROM)}
DOWN_R = {'wall': [0x291, _m[0x2A4]], 'top': [_m[0x2A3], _m[0x2A2]], 'bottom': [_m[0x2AB], _m[0x2AA]],
          'landing': _m[0x2F0], 'below': _m[0x2AC], 'shadow': [0x287, 0x285]}
UP_L = {'wall': [_m[0x2AF], _m[0x2AE]], 'top': [_m[0x2B7], _m[0x2B6]], 'bottom': [_m[0x2BF], _m[0x2BE]],
        'landing': _m[0x2F1], 'below': _m[0x2AD], 'shadow': [0x285, 0x286]}
# MB_DOWN_LEFT_STAIR_WARP 0x6F -> DOWN_RIGHT 0x6E; MB_UP_RIGHT_STAIR_WARP 0x6C -> UP_LEFT 0x6D
MIRROR_BEHAVIOUR = {0x2F0: 0x6E, 0x2F1: 0x6D}
# The reception counter, a U open to the bottom wall, built from the round table's own tiles: its
# top edge (bevelled at the two corners), its plain top for the arms, and its front rim where a
# piece ends toward the viewer. MB_COUNTER 0x80: the player talks to the staff across any piece.
_TOP, _FLAT, _RIM = [0x11E6, 0x15E6], [0x11EB, 0x15EB], [0x11FB, 0x15FB]
_COUNTER_TILES = [[0x11E4, 0x11E5] + _FLAT, [0x15E5, 0x15E4] + _FLAT,   # corners: left, right
                  _TOP + _RIM, _FLAT + _FLAT, _FLAT + _RIM]             # the long side, an arm, an arm's end
COUNTER_CORNER_L, COUNTER_CORNER_R, COUNTER_SIDE, COUNTER_ARM, COUNTER_ARM_END = (
    0x280 + CONDO_ORIG_METATILES + len(MIRROR_FROM) + k for k in range(5))
# 1F's rug (HeartGold's lies before the counter): the office's doormat, three cells wide and half a
# rug tall, with a copy flipped top to bottom below it. The copies have no door behaviour.
_RUG_FROM = [0x2E8, 0x2E9, 0x2EA]
RUG_TOP = [0x280 + CONDO_ORIG_METATILES + len(MIRROR_FROM) + 5 + k for k in range(3)]
RUG_BOTTOM = [m + 3 for m in RUG_TOP]
ARCH = RUG_BOTTOM[2] + 1            # 3F's archway: floor the player walks on, the wall's upper face drawn over them
STOOL = 0x2B3
CHAIR_E, CHAIR_W = (0x2CC, 0x2D4), (0x2CB, 0x2D3)       # an armchair facing east / west (FireRed puts 0x2CB east of its table)
TABLE_SMALL = ((0x2C5, 0x2C7), (0x2D5, 0x2D7), (0x2DD, 0x2DF))   # the round table's two ends, without its middle


def _u(path: str, f: str) -> tuple[int, ...]:
    return struct.unpack('<%d%s' % (os.path.getsize(path) // struct.calcsize(f), f), open(path, 'rb').read())


def gen_radio_tower_tiles(argv: Sequence[str] = ()) -> None:
    """Append mirrored staircases and the reception counter to pokeTBD/data/tilesets/secondary/condominiums."""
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
    k = 0x2D6 - 0x280                                # the counter: the table top's carpet under new tops
    floor = list(meta[8:12])                         # 0x281's plain carpet (the table's own is shaded)
    for top in _COUNTER_TILES:
        metas += floor + top
        attrs.append((attr[k] & ~0x1FF) | 0x80)
    for flip in (False, True):                       # the rug's top row, then its bottom row
        for m in _RUG_FROM:
            e = meta[(m - 0x280) * 8:][:8]
            top = [e[6] ^ 0x800, e[7] ^ 0x800, e[4] ^ 0x800, e[5] ^ 0x800] if flip else list(e[4:])
            metas += list(e[:4]) + top
            attrs.append(attr[m - 0x280] & ~0x1FF)
    metas += list(meta[(0x282 - 0x280) * 8:][:4]) + list(meta[(0x289 - 0x280) * 8:][:4])
    attrs.append(0)                                  # layer type 0: the top layer covers people
    from PIL import Image
    ntiles = Image.open(os.path.join(ts, 'tiles.png')).height // 8 * 16
    append_tileset(ts, ntiles, CONDO_ORIG_METATILES, [], metas, attrs)
    print('appended %d metatiles from 0x%X' % (len(attrs), 0x280 + CONDO_ORIG_METATILES))


# ---------------------------------------------------------------------------------------------
# gen_radio_tower_1f ... gen_radio_tower_5f
#
# Crystal's floor plans (18 wide: which rooms, where the staircases and the studios are) laid out
# the way FireRed lays out its own office building, Celadon's Condominiums, because that tileset's
# furniture has FireRed's sizes and Crystal's cell-for-cell plan cut it in pieces (the project
# owner's playtest):
# - the top wall is two cells high and each floor has eight floor rows (Crystal: seven);
# - a staircase's landing is the first floor cell (x, 2), its picture two cells beside it in rows
#   1-3 with a side wall (or the next staircase) behind it; two staircases side by side share their landings, pictures outward, as FireRed's do;
# - inner walls are two cells thick (the drawer's room walls; FireRed has no thin partitions);
# - bookshelves, pictures and the card reader hang in a wall face, which is two cells high.
# Walls, borders and shading come from the hideout's drawer with the office's metatiles.
OFFICE = dict(FLOOR=0x281, SHADE=0x282, EDGE=0x2A1, EDGE_SHADE=0x2A0, EDGE_CORNER_W=0x29A, EDGE_CORNER_E=0x299,
              VOID=0x008, FACE_HI=0x289, FACE_LO=0x291, FACE_ONE=0x291,
              FACE_END={('hi', 'e'): 0x2A8, ('lo', 'e'): 0x2B0, ('hi', 'w'): 0x2A9, ('lo', 'w'): 0x2B1},
              BORDER_W=0x290, BORDER_E=0x294, BORDER_SW=0x298, BORDER_SE=0x29C, BORDER_NW=0x288, BORDER_NE=0x28C)
PLANT, PLANT_SHADED, PLANT_WALL = (0x2C8, 0x2D0), (0x2C9, 0x2D1), (0x2CA, 0x2D1)   # leaves, pot
DESK = (0x29D, 0x29E, 0x29F)           # yellow office desk: left end, its computer, right end
DESK_TOP = (0x295, 0x296, 0x297)        # the computer's top, drawn on the floor cell behind it
DESK_FRONT = (0x2A5, 0x2A6, 0x2A7)      # its front, drawn on the floor cell in front
SHELF, SHELF_FOOT = ((0x2ED, 0x2EE), (0x2F5, 0x2F6)), (0x2EF, 0x2F7)
PICTURE = ((0x2B8, 0x2B9), (0x2C0, 0x2C1))
CARD_READER = (0x28B, 0x293)            # FireRed's wall telephone
POSTER = 0x2FD                          # a notice on the lower wall (Crystal's signs)
MAT, MAT_BELOW = 0x2E9, 0x01B           # the way out (MB_SOUTH_ARROW_WARP), the door frame under it
W, H = 18, 10


class Floor:
    """One tower floor: its walls ('#' in PLAN) and what stands in it."""

    def __init__(self, *walls: tuple[range, range]) -> None:
        """WALLS: (columns, rows) of each inner wall; rows 0-1 are the top wall."""
        solid = {(x, y) for x in range(W) for y in (0, 1)} | {(x, y) for xs, ys in walls for x in xs for y in ys}
        self.plan = [''.join('#' if (x, y) in solid else '.' for x in range(W)) for y in range(H)]
        self.furniture: dict[Cell, int] = {}      # solid, on the floor
        self.decor: dict[Cell, int] = {}          # pictures on floor the player walks on
        self.shadows: dict[Cell, int] = {}        # shading under a staircase, where nothing else is
        self.art: dict[Cell, int] = {}            # what hangs in a wall
        self.warp_tiles: dict[Cell, int] = {}     # the staircases' landings
        self.islands: set[Cell] = set()           # floor no staircase reaches (behind the counter)

    def put(self, cells: dict[Cell, int]) -> None:
        assert not self.furniture.keys() & cells.keys(), sorted(self.furniture.keys() & cells.keys())
        self.furniture |= cells

    def hang(self, x: int, y: int, rows: Sequence[Sequence[int]]) -> None:
        """Pieces in a wall, their top-left cell at (x, y)."""
        cells = {(x + i, y + j): m for j, row in enumerate(rows) for i, m in enumerate(row)}
        assert not self.art.keys() & cells.keys() and all(self.plan[q][p] == '#' for p, q in cells), ('not free wall', x, y)
        self.art |= cells

    def plant(self, x: int, y: int, kind: tuple[int, int] = PLANT) -> None:
        """A potted plant, its pot at (x, y): its leaves hang in the wall above, or the player walks behind them."""
        if kind == PLANT_WALL:
            self.hang(x, y - 1, [[kind[0]]])
        else:
            self.decor[x, y - 1] = kind[0]
        self.put({(x, y): kind[1]})

    def desk(self, x: int, y: int, n: int = 3) -> None:
        """A desk N cells wide at row y; its computer's top and its front are drawn on the floor."""
        pick = lambda t, i: t[0] if i == 0 else t[2] if i == n - 1 else t[1]
        self.put({(x + i, y): pick(DESK, i) for i in range(n)})
        self.decor |= {(x + i, y - 1): pick(DESK_TOP, i) for i in range(n)}
        self.decor |= {(x + i, y + 1): pick(DESK_FRONT, i) for i in range(n)}

    def shelf(self, x: int, y: int = 0) -> None:
        """A bookshelf, two cells wide, in the wall face whose upper row is y; its foot on the floor below."""
        self.hang(x, y, SHELF)
        self.decor |= {(x + i, y + 2): SHELF_FOOT[i] for i in (0, 1)}

    def stairs(self, x: int, kind: dict, side: str) -> None:
        """A staircase whose landing (the warp) is (x, 2), its picture on SIDE ('l' or 'r') in rows 1-3."""
        px = x - 2 if side == 'l' else x + 1
        out = px - 1 if side == 'l' else px + 2      # a staircase leans on a side wall; open, it juts into the room
        assert not 0 <= out < W or self.plan[2][out] == '#' or (out, 2) in self.furniture, ('staircase not at a wall', x)
        self.warp_tiles[x, 2] = kind['landing']
        self.decor[x, 3] = kind['below']
        self.hang(px, 1, [kind['wall']])
        self.put({(px + i, y): kind[k][i] for y, k in ((2, 'top'), (3, 'bottom')) for i in (0, 1)})
        self.shadows |= {(px + i, 4): kind['shadow'][i] for i in (0, 1)}

    def poster(self, x: int) -> None:
        self.hang(x, 1, [[POSTER]])


def floor_1f() -> Floor:
    f = Floor()
    f.stairs(15, UP, 'r')                       # to 2F
    for x in (5, 6, 7, 9, 10, 11):
        f.plant(x, 2, PLANT_WALL)
    f.poster(3)
    f.poster(13)
    f.put({(4, 7): COUNTER_CORNER_L, (13, 7): COUNTER_CORNER_R} | {(x, 7): COUNTER_SIDE for x in range(5, 13)}
          | {(x, 8): COUNTER_ARM for x in (4, 13)} | {(x, 9): COUNTER_ARM_END for x in (4, 13)})
    f.islands |= {(x, y) for x in range(5, 13) for y in (8, 9)}
    f.put({(x, 8): STOOL for x in (7, 9, 11)})  # the staff's stools, as in HeartGold
    pick = lambda t, x: t[0] if x == 4 else t[2] if x == 13 else t[1]
    f.decor |= {(x, y): pick(row, x) for y, row in ((5, RUG_TOP), (6, RUG_BOTTOM)) for x in range(4, 14)}
    for k, y in enumerate((8, 9)):              # visitors' seats: two armchairs at a small table
        f.put({(14, y): CHAIR_E[k], (17, y): CHAIR_W[k]})
    f.put({(15 + i, 7 + k): TABLE_SMALL[k][i] for k in range(3) for i in (0, 1)})
    return f


def floor_2f() -> Floor:
    f = Floor((range(14, 18), range(5, 7)))     # the studio's wall
    f.stairs(2, UP_L, 'l')                      # to 3F
    f.stairs(15, DOWN_R, 'r')                   # to 1F
    f.plant(3, 2, PLANT_WALL)                   # beside the landing: one way off it, which the black belt blocks
    f.shelf(8)
    f.shelf(10)
    f.poster(4)
    f.poster(6)
    f.plant(0, 7, PLANT_SHADED)
    f.plant(0, 9, PLANT_SHADED)
    f.desk(4, 6)
    f.hang(15, 5, PICTURE)                      # the studio
    f.desk(15, 8)
    return f


# 3F: the way to the east stairs' room is plain wall until the KEYCARD opens an archway in it: the
# player walks under the wall's upper face (ARCH) on floor, between two wall ends.
CARD_KEY_OPEN = {(15, 5): (0x2A8, True), (15, 6): (0x2B0, True), (16, 5): (ARCH, False), (16, 6): (0x282, False),
                 (17, 5): (0x2A9, True), (17, 6): (0x2B1, True)}       # cell: (metatile, solid)
CARD_KEY_READER = (14, 6)


def floor_3f() -> Floor:
    f = Floor((range(12, 14), range(2, 5)), (range(12, 18), range(5, 7)))   # round the east stairs' room
    f.stairs(2, DOWN, 'l')                      # to 2F
    f.stairs(9, UP, 'r')                        # to 4F (west)
    f.stairs(15, UP, 'r')                       # to 4F (east, past the card-key door)
    f.plant(4, 2, PLANT_WALL)
    f.plant(5, 2, PLANT_WALL)
    f.poster(3)
    f.hang(CARD_KEY_READER[0], 5, [[CARD_READER[0]], [CARD_READER[1]]])
    for x, y in ((2, 5), (7, 5), (1, 8), (5, 8)):
        f.desk(x, y)
    f.plant(0, 9, PLANT_SHADED)
    f.plant(12, 9)
    return f


def floor_4f() -> Floor:
    f = Floor((range(10, 12), range(2, H)), (range(14, 18), range(5, 7)))   # between the halves; the studio's wall
    f.stairs(2, UP_L, 'l')                      # to 5F (west)
    f.stairs(7, DOWN_R, 'r')                    # to 3F (west)
    f.stairs(14, DOWN, 'l')                     # to 3F (east)
    f.stairs(15, UP, 'r')                       # to 5F (east)
    for x in (3, 4, 5):
        f.plant(x, 2, PLANT_WALL)
    for x, y in ((4, 5), (1, 8), (6, 8)):
        f.desk(x, y)
    f.hang(15, 5, PICTURE)                      # the studio
    f.desk(15, 8)
    return f


def floor_5f() -> Floor:
    f = Floor((range(6, 8), range(2, H)), (range(8, 17), range(5, 7)))   # the Director's office; the studio's wall
    f.stairs(2, DOWN, 'l')                      # to 4F (west)
    f.stairs(10, DOWN, 'l')                     # to 4F (east)
    f.plant(3, 2, PLANT_WALL)                   # beside the landing: one way off it, where the false DIRECTOR stops the player
    f.poster(4)
    f.desk(3, 5)
    f.plant(5, 9)
    f.plant(11, 2, PLANT_WALL)
    f.plant(12, 2, PLANT_WALL)
    f.shelf(16)
    f.hang(9, 5, PICTURE)                       # the studio
    f.shelf(12, 5)
    f.plant(8, 9, PLANT_SHADED)
    return f


TOWER = {1: floor_1f, 2: floor_2f, 3: floor_3f, 4: floor_4f, 5: floor_5f}


def tower_floor(n: int) -> tuple[list[list[int]], list[str]]:
    f = TOWER[n]()
    mats = [(2, 9), (3, 9)] if n == 1 else []
    coll = {(x, y): 'WALL' if c == '#' or (x, y) in f.furniture else 'FLOOR' for y, row in enumerate(f.plan) for x, c in enumerate(row)}
    assert all(f.plan[y][x] == '.' for x, y in f.furniture.keys() | f.decor.keys() | f.warp_tiles.keys()), 'furniture in a wall'
    coll |= {p: 'STAIRCASE' for p in f.warp_tiles}
    rows, plan = hideout_floor(f'RadioTower_{n}F', ((coll, [*f.warp_tiles, *mats]), f.furniture, [], {}), look=OFFICE,
                               warp_tiles=f.warp_tiles, islands=frozenset(f.islands - f.furniture.keys()))
    assert not any('=' in line for line in plan), ('a wall one cell thick: the office look has none', n, plan)
    for (x, y), m in f.art.items():
        rows[y][x] = SOLID | m
    for (x, y), m in (f.shadows | f.decor).items():
        if (x, y) in f.shadows.keys() - f.decor.keys() and (rows[y][x] & SOLID or rows[y][x] & 0x3FF not in (OFFICE['FLOOR'], OFFICE['SHADE'])):
            continue                              # a wall's edge or furniture is there
        assert not rows[y][x] & SOLID, ('decor on a solid cell', n, x, y)
        rows[y][x] = WALK | m
    if n == 1:                                    # the way out: a mat over the door frame below
        for x, y in mats:
            rows[y][x] = WALK | MAT
        rows.append([SOLID | (MAT_BELOW if (x, H - 1) in mats else OFFICE['VOID']) for x in range(W)])
        plan.append(''.join('m' if (x, H - 1) in mats else ' ' for x in range(W)))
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
# look (Building + UndergroundPath). That tileset draws a tunnel and its end walls, so this is not
# Crystal's L-shaped map: a tunnel 8 cells wide and Crystal's 36 long, its north stairs top right
# and its south stairs bottom left as FireRed's. Crystal's side passage to the locked basement door
# leaves through the east wall near the north end (CORRIDOR_ROWS): the tunnel's own end walls
# turned sideways, the door in its wall face (TUNNEL_BASEMENT), solid until the BASEMENT KEY opens it.
# Five metatiles are appended to the tileset: the house door of the Building tileset on the tunnel's
# wall face, a dark doorway that warps (MB_CAVE_DOOR), and three joins where the tunnel's wall (half
# a cell wide) meets the passage's corners.
UG = 'secondary/underground_path'
UG_ORIG_METATILES = 72
TUNNEL_W, TUNNEL_H = 16, 36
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
TUNNEL_WALK = {0x288, 0x289, 0x28A, 0x294, 0x295, 0x296, 0x29E, 0x2AC, 0x2C2, 0x2C3}   # floor and the two landings
TUNNEL_NORTH, TUNNEL_SOUTH = (4, 3), (3, 33)        # the landings (warps) of the hut stairs
BASEMENT_DOOR_SHUT, TUNNEL_BASEMENT_OPEN = 0x280 + UG_ORIG_METATILES, 0x280 + UG_ORIG_METATILES + 1
JOIN_TOP, JOIN_FACE, JOIN_BOTTOM = (0x280 + UG_ORIG_METATILES + 2 + k for k in range(3))
TUNNEL_BASEMENT = (13, 8)                           # the basement door, in the side passage's wall
CORRIDOR_ROWS = [                                   # from x = 6: the tunnel's last floor column, its wall, the passage
    (7, [0x28A, JOIN_TOP, 0x284, 0x285, 0x285, 0x285, 0x285, 0x285, 0x286, 0x287]),
    (8, [0x28A, JOIN_FACE, 0x28C, 0x29D, 0x28D, 0x28D, 0x29D, BASEMENT_DOOR_SHUT, 0x28E, 0x28F]),
    (9, [0x289, 0x295, 0x295, 0x295, 0x295, 0x295, 0x295, 0x295, 0x296, 0x297]),
    (10, [0x289, 0x289, 0x289, 0x289, 0x289, 0x289, 0x289, 0x289, 0x28A, 0x297]),
    (11, [0x289, 0x289, 0x289, 0x289, 0x289, 0x289, 0x289, 0x289, 0x29E, 0x29F]),
    (12, [0x28A, JOIN_BOTTOM, 0x2A4, 0x2A5, 0x2A5, 0x2A5, 0x2A5, 0x2A5, 0x2A6, 0x2A7])]


def gen_underground_door() -> None:
    ts = os.path.join(GAME, 'data/tilesets', UG)
    meta, attr = _u(os.path.join(ts, 'metatiles.bin'), 'H'), _u(os.path.join(ts, 'metatile_attributes.bin'), 'I')
    building = _u(os.path.join(GAME, 'data/tilesets/primary/building/metatiles.bin'), 'H')
    face = list(meta[(0x28D - 0x280) * 8:][:4])
    door, dark = list(building[0x007 * 8 + 4:][:4]), [building[0x008 * 8]] * 4
    from PIL import Image
    ntiles = Image.open(os.path.join(ts, 'tiles.png')).height // 8 * 16
    joins = []                                      # the tunnel's wall (left half) meeting the passage's corner (right half)
    for corner in (0x283, 0x28B, 0x2A3):
        w, c = meta[(0x297 - 0x280) * 8:][:8], meta[(corner - 0x280) * 8:][:8]
        joins += [w[0], c[1], w[2], c[3], w[4], c[5], w[6], c[7]]
    append_tileset(ts, ntiles, UG_ORIG_METATILES, [], face + door + face + dark + joins,
                   [0x20000000, 0x20000060] + [attr[0x297 - 0x280]] * 3)


def tunnel() -> list[list[int]]:
    rows = [list(r) for r in TUNNEL_TOP] + [list(TUNNEL_ROW) for _ in range(TUNNEL_H - 10)] + [list(r) for r in TUNNEL_BOTTOM]
    rows = [r + [0x008] * (TUNNEL_W - len(r)) for r in rows]
    for y, pieces in CORRIDOR_ROWS:
        rows[y][6:] = pieces
    assert len(rows) == TUNNEL_H and all(len(r) == TUNNEL_W for r in rows)
    assert rows[TUNNEL_NORTH[1]][TUNNEL_NORTH[0]] == 0x2C3 and rows[TUNNEL_SOUTH[1]][TUNNEL_SOUTH[0]] == 0x2C2
    assert rows[TUNNEL_BASEMENT[1]][TUNNEL_BASEMENT[0]] == BASEMENT_DOOR_SHUT
    return [[m | (WALK if m in TUNNEL_WALK else SOLID) for m in row] for row in rows]


def gen_goldenrod_underground(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/GoldenrodUnderground (Building + UndergroundPath tilesets)."""
    gen_underground_door()
    rows = tunnel()
    for row in rows:
        print(''.join('#' if b & SOLID else '.' for b in row))
    write_layout_bins('GoldenrodUnderground', rows, 'UndergroundPath_NorthSouthTunnel')
    layouts_json_upsert([layout_entry('GoldenrodUnderground', 'LAYOUT_GOLDENROD_UNDERGROUND', rows,
                                      'gTileset_Building', 'gTileset_UndergroundPath')])
