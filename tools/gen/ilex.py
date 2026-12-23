"""Ilex Forest generator (the forest, its trees and shrine, the Route 34 gate, and the GS BALL's icon)."""
import os, struct
from collections.abc import Iterable, Sequence
from reclamation import CRYSTAL, GAME, Renderer, game, Tileset, tileset_dirs
from gen.common import Map, SOLID, WALK, WATER, append_tileset, layout_entry, layouts_json_upsert, load, write_layout_bins


# ---------------------------------------------------------------------------------------------
# gen_ilex_forest

ilex_forest_PLAN = [
    'HHHHHHTTTTTTooo.......""""ooTT',  # 0
    'HHHHHHTTTTTT....oooooo""""..TT',  # 1
    'HHHHHHTTTTTTTT.oTTTTTT....TTTT',  # 2
    'HHHHHHTTTTTTTT.oTTTTTTv.vvTTTT',  # 3
    'HHHHHHTTTT""...oTTTTTT"".....o',  # 4
    'HHHHHHTTTT""ooooTTTTTT""oooo..',  # 5
    '".""oooo""""TTTTooTTTT.oTTTTo.',  # 6
    '""""....""".TTTTo.TTTT.oTTTTo.',  # 7
    '""""~~~~~~TTTTTTo.""oo.oTTTTo.',  # 8
    '""""~~~~~~TTTTTToo""...oTTTTo.',  # 9
    'TTTT~~~~~~"""".......oTTTTTTo.',  # 10
    'TTTT~~~~~~"""".oooooooTTTTTT..',  # 11
    'TTTT~~~~...oo.TTTTTTTTTTTTo..o',  # 12
    'TTTT~~~~""ooo.TTTTTTTTTTTT...o',  # 13
    'TTo......oTTo.<.o.TTTT."....TT',  # 14
    'TT..""""ooTTo.<...TTTT""ooooTT',  # 15
    'oo..TT""ooTTTTTTo......oTTTTTT',  # 16
    'o..STT""..TTTTTTooooooooTTTTTT',  # 17
    '""..TTTTTTTTTTTTTTTTTTTTTTTTTT',  # 18
    '"".oTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 19
    '.oTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 20
    '.oTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 21
    '.oTTTTo.P.TTTToooooo""<....>".',  # 22
    '.oTTTTo...TTTTo.....""wvv.ve""',  # 23
    '..........TTTTo.TTTT..........',  # 24
    'ooooooooCoTTTTo.TTTTooooooooo.',  # 25
    'TTTTTTTT.oTTTT""TTTTTTTTTTTTo.',  # 26
    'TTTTTTTT.oTTTT""TTTTTTTTTTTTo.',  # 27
    'TT"""....oTTTT"""""""".oTTTT""',  # 28
    'TT"""""".oTTTT"."""""".oTTTT""',  # 29
    'TT""TTTT.oTTTT""TTTTTT""oooo""',  # 30
    'TT""TTTT.oTTTT."TTTTTT."....."',  # 31
    'oo""TTTT.oTTTT.oTTTT.".oTTTT""',  # 32
    '..""TTTT.oTTTT.oTTTT"".oTTTT""',  # 33
    '""TTTTTT"""""".oTTTT""oooooo.o',  # 34
    '""TTTTTT"".""".oTTTT"".......o',  # 35
    '""TTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 36
    '""TTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 37
    '""ooTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 38
    '""oHHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 39
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 40
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 41
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 42
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 43
    'TToHHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 44
    'TTooTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 45
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 46
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 47
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 48
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 49
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 50
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 51
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 52
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 53
]
ilex_forest_W, ilex_forest_H = 30, 54
FOREST_TS = os.path.join(GAME, 'data/tilesets/secondary/viridian_forest')
ilex_forest_ORIG_TILES, ilex_forest_ORIG_METATILES = 112, 43          # Viridian Forest's own; ours are appended
SHRINE = 0x280 + ilex_forest_ORIG_METATILES               # 0x2AB
SHRINE_PAL = 10                               # greys, tans and a pale yellow
SHRINE_GROUND = 0x008                         # its bottom layer: the ground at (8,22)
SHRINE_ART = (                                # palette 10 indices, '.' transparent
    '......7777......',
    '....77455477....',
    '..774555555477..',
    '.74555555555547.',
    '7445555555555447',
    '7777777777777777',
    '...7DDDDDDDD7...',
    '...7D777777D7...',
    '...7D766667D7...',
    '...7D76BB67D7...',
    '...7D766667D7...',
    '...7E766667E7...',
    '..777777777777..',
    '.73333333333337.',
    '.74444444444447.',
    '.77777777777777.',
)
NORTH_GATE = ((0x044, 0x045, 0x045, 0x045, 0x045, 0x046),     # roof
              (0x04C, 0x04D, 0x04D, 0x04D, 0x04D, 0x04E),
              (0x183, 0x184, 0x184, 0x184, 0x184, 0x185),     # windows
              (0x1B6, 0x1B5, 0x1B5, 0x1B5, 0x1B5, 0x1B7),
              (0x188, 0x189, 0x18A, 0x05D, 0x05D, 0x05E),     # Viridian Forest's gate door, 1 wide
              (0x190, 0x191, 0x192, 0x065, 0x065, 0x066))
NORTH_DOOR = (1, 5)          # 0x191 MB_CAVE_DOOR, warp 0 -> Route34IlexForestGate
SOUTH_GATE = (3, 39)         # Route 8's gate columns 0-6; east arrow warp (3,42), warp 1
GATE34_COUNTER = {(7, 2): 0x282 | WALK, (8, 2): 0x282 | WALK,   # floor (was a plant)
                  (7, 3): 0x2EC | WALK, (8, 3): 0x2EC | WALK,   # counter top: the teacher stands here
                  (7, 4): 0x2A5 | SOLID, (8, 4): 0x2A5 | SOLID}  # counter front, MB_COUNTER


def ilex_forest_at(x: int, y: int, out: str = 'T') -> str:
    return ilex_forest_PLAN[y][x] if 0 <= x < ilex_forest_W and 0 <= y < ilex_forest_H else out


def ilex_forest_tree(x: int, y: int) -> int:
    return forest_tree(x + PAD, y + PAD)


def ledge(x: int, y: int) -> int:
    c = ilex_forest_at(x, y)
    if c == 'v':
        l, r = ilex_forest_at(x - 1, y), ilex_forest_at(x + 1, y)
        if l in 'vw' and r in 've':
            return 0x087
        if l in 'vw':
            return 0x0B1                            # right end
        if r in 've':
            return 0x0B0                            # left end
        return 0x0B1 if l == 'T' else 0x0B0 if r == 'T' else 0x087   # a single one grows out of a tree
    if c == 'w':
        return 0x08D
    if c == 'e':
        return 0x08E
    if c == '<':
        return 0x085 if ilex_forest_at(x, y - 1) == '<' else 0x083
    return 0x086 if ilex_forest_at(x, y - 1) == '>' else 0x084


PAD = 2
PP = ['T' * (ilex_forest_W + 2 * PAD)] * PAD + ['T' * PAD + r + 'T' * PAD for r in ilex_forest_PLAN] + ['T' * (ilex_forest_W + 2 * PAD)] * PAD
PW, PH = ilex_forest_W + 2 * PAD, ilex_forest_H + 2 * PAD
# Viridian Forest trees, 2 wide (left half on even x): a crown CROWN on the tile above the run, then
# rows A (even y) and B (odd y) alternating, the last A row LAST, and the trunk row BOTTOM.
CROWN, ROW_A, ROW_B, LAST, BOTTOM = (0x288, 0x28A), (0x290, 0x292), (0x298, 0x29A), (0x2A0, 0x2A2), (0x2A3, 0x2A5)


def pat(x: int, y: int) -> str:
    return PP[y][x] if 0 <= x < PW and 0 <= y < PH else 'T'


def ilex_forest_is_tree(x: int, y: int) -> bool:
    return pat(x, y) in 'TH'          # a gate building continues the trees it is stamped over


def forest_tree(x: int, y: int) -> int:
    """Padded coordinates. Crystal's runs start on even and end on odd rows, so a run is always
    A B ... LAST BOTTOM with its crown on the row above (see crowns())."""
    i = x % 2
    if not ilex_forest_is_tree(x, y + 1):
        assert y % 2 == 1 or pat(x, y) == 'H', ('tree run ends on an even row', x, y)
        return BOTTOM[i]
    if not ilex_forest_is_tree(x, y + 2):
        return LAST[i]
    return (ROW_A if y % 2 == 0 else ROW_B)[i]


def pad(m: list[list[int]]) -> list[list[int]]:
    """The built plan inside a PAD-wide ring of trees."""
    return [[m[y - PAD][x - PAD] if PAD <= x < ilex_forest_W + PAD and PAD <= y < ilex_forest_H + PAD else forest_tree(x, y) | SOLID
             for x in range(PW)] for y in range(PH)]


def crown_cells() -> list[tuple[int, int]]:
    """Tiles just above a tree run (padded coordinates): its crown is drawn over what is there."""
    out = []
    for y in range(PH - 1):
        for x in range(PW):
            if pat(x, y + 1) == 'T' and not ilex_forest_is_tree(x, y):
                assert (y + 1) % 2 == 0, ('tree run starts on an odd row', x, y + 1)
                out.append((x, y))
    return out


def _renderer() -> Renderer:
    d = tileset_dirs()
    return Renderer(Tileset(d['gTileset_General']), Tileset(d['gTileset_ViridianForest']))


def _entries(r: Renderer, mid: int) -> tuple[int, ...]:
    ts, i = (r.pri, mid) if mid < 0x280 else (r.sec, mid - 0x280)
    return ts.metatiles[i * 8:i * 8 + 8]


def _quadrant(r: Renderer, mid: int, q: int, layers: Iterable[int] = (0, 1)
              ) -> tuple[list[list[tuple[int, int, int] | None]], list[int]]:
    """16 colours -> RGB of one 8x8 quadrant of a metatile (None = transparent), and the palettes used."""
    px = [[None] * 8 for _ in range(8)]
    pals = []
    for layer in layers:
        e = _entries(r, mid)[layer * 4 + q]
        t, hf, vf, pal = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
        src = r.pri.tile(t) if t < 640 else r.sec.tile(t - 640)
        if any(any(row) for row in src):
            pals.append(pal)
        for y in range(8):
            for x in range(8):
                c = src[7 - y if vf else y][7 - x if hf else x]
                if c:
                    px[y][x] = r.pals[pal][c]
    return px, pals


def _index(px: list[list[tuple[int, int, int] | None]], pal: Sequence[tuple[int, int, int]],
           opaque: bool) -> list[list[int]] | None:
    """RGB pixels -> colour indices of one palette (exact colours only; index 0 = transparent)."""
    out = []
    for row in px:
        o = []
        for c in row:
            if c is None:
                assert not opaque, 'hole in an opaque tile'
                o.append(0)
            else:
                k = [i for i in range(1, 16) if tuple(pal[i]) == tuple(c)]
                if not k:
                    return None
                o.append(k[0])
        out.append(o)
    return out


def crown_metatiles(bases: list[tuple[int, int]]) -> tuple[list[list[list[int]]], list[list[int]]]:
    """For each (base metatile, half): bottom layer = the base flattened into one opaque layer,
    top layer = the Viridian Forest crown's own pixels (what 0x288/0x28A draw over plain ground
    0x008). Layer COVERED, as FireRed's own crowns: people are drawn over it. Over people, it hid
    the Farfetch'd at two of its spots (issue 77)."""
    r = _renderer()
    tiles, metas = [], []

    def add(pix: list[list[int]]) -> int:
        if pix not in tiles:
            tiles.append(pix)
        return ilex_forest_ORIG_TILES + 4 + tiles.index(pix)

    for base, half in bases:
        bottom, top = [], []
        for q in range(4):
            px, pals = _quadrant(r, base, q)
            if pals:
                ix = next((p, g) for p in pals for g in [_index(px, r.pals[p], True)] if g)
                bottom.append((640 + add(ix[1])) | ix[0] << 12)
            else:
                bottom.append(_entries(r, base)[q])
            crown, cp = _quadrant(r, CROWN[half], q)
            ground, _ = _quadrant(r, 0x008, q)
            only = [[c if c != g else None for c, g in zip(cr, gr)] for cr, gr in zip(crown, ground)]
            if any(c for row in only for c in row):
                p = next(p for p in cp if p >= 7 and _index(only, r.pals[p], False))
                top.append((640 + add(_index(only, r.pals[p], False))) | p << 12)
            else:
                top.append(0)
        metas.append(bottom + top)
    return tiles, metas


def write_tileset_extras(crowns: list[tuple[int, int]]) -> None:
    """Append our tiles and metatiles to the Viridian Forest tileset (reruns replace them): the
    shrine SHRINE (4 tiles), then the crown metatiles from SHRINE + 1 on, one per (base, half)."""
    attrs_g = open(os.path.join(GAME, 'data/tilesets/primary/general/metatile_attributes.bin'), 'rb').read()
    ctiles, cmetas = crown_metatiles(crowns)
    ntiles = ilex_forest_ORIG_TILES + 4 + len(ctiles)
    shrine = [[[0 if ch == '.' else int(ch, 16) for ch in SHRINE_ART[(q // 2) * 8 + y][(q % 2) * 8:(q % 2) * 8 + 8]]
               for y in range(8)] for q in range(4)]
    gm = open(os.path.join(GAME, 'data/tilesets/primary/general/metatiles.bin'), 'rb').read()
    metas = list(struct.unpack_from('<4H', gm, SHRINE_GROUND * 16)) + [(640 + ilex_forest_ORIG_TILES + q) | (SHRINE_PAL << 12) for q in range(4)]
    attrs = [1 << 29]                                            # shrine: behaviour 0, layer COVERED
    for (base, half), mt in zip(crowns, cmetas):
        metas += mt
        attrs.append(struct.unpack_from('<I', attrs_g, 4 * base)[0] & ~(3 << 29) | 1 << 29)   # base's behaviour, layer COVERED
    append_tileset(FOREST_TS, ilex_forest_ORIG_TILES, ilex_forest_ORIG_METATILES, shrine + ctiles, metas, attrs)
    print('viridian_forest tileset: %d tiles, %d metatiles (shrine %s, %d crowns)' % (
        ntiles, ilex_forest_ORIG_METATILES + 1 + len(crowns), hex(SHRINE), len(crowns)))


def add_crowns(mp: list[list[int]]) -> list[list[int]]:
    """Put the crowns on the padded map and write the tileset extras they need."""
    cells = crown_cells()
    bases = []
    for x, y in cells:
        key = (mp[y][x] & 0x3FF, x % 2)
        assert key[0] < 0x280, ('crown over a secondary metatile', x, y, hex(key[0]))
        if key not in bases:
            bases.append(key)
        mp[y][x] = (SHRINE + 1 + bases.index(key)) | (mp[y][x] & 0xFC00)
    write_tileset_extras(bases)
    return mp


def ilex_forest_build() -> list[list[int]]:
    pond = Map([''.join('~' if c == '~' else '.' for c in r) for r in ilex_forest_PLAN])
    m = [[0] * ilex_forest_W for _ in range(ilex_forest_H)]
    for y in range(ilex_forest_H):
        for x in range(ilex_forest_W):
            c = ilex_forest_PLAN[y][x]
            if c == 'T':
                v = ilex_forest_tree(x, y) | SOLID
            elif c == 'o':
                v = 0x005 | SOLID                   # round bush
            elif c in '.C':
                v = (0x133 if ilex_forest_at(x, y - 1) == '~' else ((0x008, 0x009), (0x010, 0x011))[y % 2][x % 2]) | WALK
            elif c == '"':
                v = 0x00D | WALK
            elif c == '~':
                v = pond.water(x, y) | WATER
            elif c in 'v<>we':
                v = ledge(x, y) | SOLID
            elif c == 'S':
                v = 0x003 | SOLID
            elif c == 'P':
                v = SHRINE | SOLID
            elif c == 'H':
                v = 0
            else:
                raise ValueError((c, x, y))
            m[y][x] = v
    for j, row in enumerate(NORTH_GATE):
        for i, t in enumerate(row):
            m[j][i] = t | (WALK if (i, j) == NORTH_DOOR else SOLID)
    r8 = load('Route8', 72)
    gx, gy = SOUTH_GATE
    for j in range(6):
        for i in range(7):
            m[gy + j][gx + i] = r8[7 + j][i]
    assert all(m[y][x] for y in range(ilex_forest_H) for x in range(ilex_forest_W)), 'unfilled H cells'
    return m


def gate34() -> list[list[int]]:
    m = load('SaffronCity_NorthSouthEntrance', 9)
    for (x, y), v in GATE34_COUNTER.items():
        m[y][x] = v
    return m


def crystal_check(m: list[list[int]]) -> None:
    """Print every tile whose walkability differs from Crystal's IlexForest (none expected
    beyond the ledges and the Cut tree described above)."""
    cr = CRYSTAL
    coll = [l.split(';')[0].replace('tilecoll', '').strip().split(', ')
            for l in open(os.path.join(cr, 'data/tilesets/forest_collision.asm')) if l.strip().startswith('tilecoll')]
    blk = open(os.path.join(cr, 'maps/IlexForest.blk'), 'rb').read()
    walk_c = {'FLOOR', 'DOOR', 'WARP_CARPET_RIGHT', 'HOP_DOWN', 'HOP_LEFT', 'HOP_DOWN_LEFT', 'HOP_DOWN_RIGHT'}
    expected = {(8, 25)}
    diff = []
    for i, b in enumerate(blk[:15 * 27]):
        for k in range(4):
            x, y = 2 * (i % 15) + k % 2, 2 * (i // 15) + k // 2
            c = coll[b][k]
            cw = 'water' if c == 'WATER' else c in walk_c
            v = m[y][x]
            fw = 'water' if v >> 12 == 1 and not v & 0xC00 else not v & 0xC00
            if cw != fw and (x, y) not in expected:
                diff.append((x, y, c, hex(v)))
    print('walkability differs from Crystal at', diff if diff else 'no tile')


def write_layout(name: str, lid: str, m: list[list[int]], pri: str, sec: str, border: str | Sequence[int]) -> None:
    out = write_layout_bins(name, m, border)
    layouts_json_upsert([layout_entry(name, lid, m, pri, sec)])
    print('wrote', out, len(m[0]), 'x', len(m))


def gen_ilex_forest(argv: Sequence[str] = ()) -> None:
    """Generate Ilex Forest (General + ViridianForest tilesets) and the Route 34 gate's layout.

    tools/reclamation.py gen ilex_forest     layouts IlexForest and Route34IlexForestGate (+ layouts.json),
                                   and the shrine metatile appended to the ViridianForest tileset

    Trees are Viridian Forest's tall trees. They need an odd number of rows to close and Crystal's
    runs are even, so each run's crown (0x288/0x28A) is drawn on the tile above it, over whatever
    is there (ground, tall grass, a bush, a ledge): new metatiles whose bottom layer is that tile
    flattened and whose top layer is the crown, layer COVERED, so people show in front. Behaviour and
    collision stay the base tile's. Small trees ('o') are all round bushes, as Crystal draws them.

    The plan keeps Crystal's tile coordinates 1:1 (15x27 blocks = 30x54 tiles). The layout adds a
    ring of PAD = 2 tree tiles (34x58): Crystal's forest walks right up to the map
    edge, and FireRed's 2x2 border can't close a tree above or beside walkable ground, so trees
    there were cut off. So map.json and scripts use Crystal's coordinates + (2,2). Every tile is
    walkable exactly where Crystal's is (the check at the end compares with pokecrystal), except:
    Crystal's ledges are flagged on the tile you stand on, FireRed's on the tile you jump over, so
    the fence tiles behind Crystal's ledges become FireRed ledges ((22,3) (24,3) (25,3) and
    (23,23) (24,23) (26,23) south, (14,14) (14,15) (22,22) west, (27,22) east); and the Cut tree
    (8,25) is walkable ground under an OBJ_EVENT_GFX_CUT_TREE object (IlexForest/map.json).
    Legend:  T  Viridian Forest tree, 2 tiles wide (left half on even x)
         o  small tree: a round bush
         .  ground   "  tall grass (wild encounters)   ~  pond   C  ground under the Cut tree
         v < >  ledges (jump down / west / east)   w e  bottom corners of a < / > column
         S  sign   P  shrine (our own metatile SHRINE)   H  gate buildings, stamped: north (0-5, 0-5) door (1,5); south =
         Route 8's gate without its east strip, (3,39), arrow door (3,42)
    The Route 34 gate is Saffron's north-south gate with a counter at (7-8, 3-4) for the teacher.
    """
    m = ilex_forest_build()
    crystal_check(m)
    write_layout('IlexForest', 'LAYOUT_ILEX_FOREST', add_crowns(pad(m)), 'gTileset_General', 'gTileset_ViridianForest',
                 [t | SOLID for t in ROW_A + ROW_B])
    write_layout('Route34IlexForestGate', 'LAYOUT_ROUTE34_ILEX_FOREST_GATE', gate34(), 'gTileset_Building',
                 'gTileset_GenericBuilding2', 'SaffronCity_NorthSouthEntrance')


# ---------------------------------------------------------------------------------------------
# gen_gs_ball_icon

GS_BALL_COLOURS = [(180, 180, 180), (56, 48, 40), (176, 120, 24), (232, 176, 40), (248, 224, 104), (255, 250, 216),
                   (128, 136, 152), (184, 192, 208), (224, 232, 240), (255, 255, 255)] + [(0, 0, 0)] * 6
GS_LETTERS = ('###.###', '#...#..', '#.#.###', '#.#...#', '###.###')      # on the gold half


def gen_gs_ball_icon(argv: Sequence[str] = ()) -> None:
    """Draw the GS BALL's bag icon: a gold half with the letters GS, a silver half, lit from the top left."""
    from PIL import Image
    px = [[0] * 24 for _ in range(24)]
    for y in range(24):
        for x in range(24):
            dx, dy = x - 11.5, y - 11.5
            r = (dx * dx + dy * dy) ** .5
            if r > 10.6:
                continue
            light = (((dx + 3.5) ** 2 + (dy + 3.5) ** 2) ** .5)
            shade = 0 if light > 10 else 1 if light > 6 else 2
            px[y][x] = 1 if r > 9.6 or y in (12, 13) else (2 if y < 12 else 6) + shade
            button = (dx * dx + (y - 12.5) ** 2) ** .5
            if button < 2.6:
                px[y][x] = 9 if button < 1.5 else 1
    for y, row in enumerate(GS_LETTERS):
        for x, c in enumerate(row):
            if c == '#':
                px[y + 4][x + 8] = 1
    im = Image.new('P', (24, 24), 0)
    im.putpalette([v for c in GS_BALL_COLOURS for v in c])
    im.putdata([p for row in px for p in row])
    im.save(game('graphics/items/icons/gs_ball.png'), bits=4)
    with open(game('graphics/items/icon_palettes/gs_ball.pal'), 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in GS_BALL_COLOURS))
    print('wrote graphics/items/icons/gs_ball.png')
