"""Goldenrod City generators: the city, the Gym, the Game Corner and Whitney's overworld sprite."""
import os
from collections.abc import Sequence
from typing import TYPE_CHECKING
from reclamation import game, render_path
from gen.common import Map, P, SOLID, T, WALK, center, layout_entry, layouts_json_upsert, load, reach, tower_tiles_METATILE, write_layout_bins
if TYPE_CHECKING:
    from PIL import Image


def violet_gym_build(PLAN: list[str]) -> list[list[int]]:
    W, H = len(PLAN[0]), len(PLAN)
    at = lambda x, y: PLAN[y][x] if 0 <= x < W and 0 <= y < H else '#'
    m = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = at(x, y)
            if c == '.':
                v = tower_tiles_METATILE['GYM_WALKWAY'] | WALK
            elif c == 'D':
                v = tower_tiles_METATILE['GYM_MAT'] | WALK
            elif c == 'S':
                v = tower_tiles_METATILE['GYM_STATUE'] | SOLID
            elif y == 0 or (y == 1 and all(ch == '#' for ch in PLAN[1])):
                v = tower_tiles_METATILE['GYM_WALL'] | SOLID
            elif at(x, y - 1) in '.DS' and y > 0:
                v = tower_tiles_METATILE['GYM_SKY_SHADOW'] | SOLID
            else:
                v = tower_tiles_METATILE[('GYM_SKY_A', 'GYM_SKY_PLAIN', 'GYM_SKY_B', 'GYM_SKY_PLAIN')[(x * 3 + y * 5) % 4]] | SOLID
            m[y][x] = v
    return m


# ---------------------------------------------------------------------------------------------
# gen_goldenrod

goldenrod_W, goldenrod_H = 42, 40
# Streets (grey pavement, 2 rows tall): the avenue x19-22 from the Route 35 gate down to the south
# street, then a 2-wide lane x20-21 between trees to the bottom edge (Route 34).
goldenrod_STREETS = [(9, 9, 39, 10), (2, 17, 39, 18), (2, 32, 39, 33), (19, 7, 22, 33), (20, 34, 21, 37)]
goldenrod_LANE_X = (20, 21)
# Buildings: name -> (kind, x, y). Doors are listed in goldenrod_doors().
goldenrod_BUILDINGS = {
    'radio_tower':    ('tower', 2, 2),         # 7x14, door (5,15)
    'underground_n':  ('hut', 9, 4),           # 4x4, door (10,7)
    'name_rater':     ('apt_door_chimney', 13, 3),   # door (14,7)
    'gate':           ('gate', 18, 0),         # Route 35 gate, doors (20,5) (21,5) walked onto
    'gym':            ('gym', 25, 3),          # 8x5, door (28,7)
    'flower_shop':    ('shop', 35, 4),         # 3x4, door (36,7)
    'station':        ('station', 10, 11),     # 8x5, door (11,15)
    'apt_ne1':        ('apt', 25, 11),
    'apt_ne2':        ('apt_chimney', 29, 11),
    'pp_speech':      ('apt_door', 34, 11),    # door (35,15)
    'bills_family':   ('apt_door_chimney', 3, 20),   # door (4,24)
    'game_corner':    ('game_corner', 10, 20), # 7x5 + arch legs, door (13,24)
    'happiness':      ('apt_door', 35, 20),    # door (36,24)
    'dept_store':     ('dept_store', 24, 21),  # 9x11, doors (26,30) (30,30)
    'apt_sw':         ('apt', 3, 26),
    'underground_s':  ('hut', 8, 27),          # door (9,30)
    'pokecenter':     ('center', 13, 26),      # door (15,30)
    'bike_shop':      ('apt_door_chimney', 35, 26),  # door (36,30)
}
goldenrod_SIGNS = {
    'station': (12, 16), 'radio_tower': (4, 16), 'dept_store': (23, 31), 'gym': (24, 8),
    'city': (23, 19), 'bike_shop': (34, 30), 'game_corner': (16, 25), 'name_rater': (13, 8),
    'underground_n': (9, 8), 'underground_s': (12, 30), 'pokecenter': (18, 30), 'flower_shop': (34, 7),
}
goldenrod_FLOWERS = [(38, 5), (39, 5), (38, 6), (39, 6)]   # the flower shop's bed
# White fence runs (x0, x1, y) along the top row of the Game Corner and the flower shop, whose
# Celadon top rows have that fence drawn behind the roof.
goldenrod_FENCES = [(8, 18, 20), (34, 39, 4)]
_goldenrod_cel = []


def goldenrod_cel() -> list[list[int]]:
    """Celadon City's blocks (60x40): the only source of secondary metatiles here."""
    if not _goldenrod_cel:
        _goldenrod_cel.append(load('CeladonCity', 60))
    return _goldenrod_cel[0]


def goldenrod_rect(src: list[list[int]], sx: int, sy: int, w: int, h: int) -> list[list[int]]:
    return [list(src[sy + j][sx:sx + w]) for j in range(h)]


def goldenrod_apt(chimney: bool = False, door: bool = False, pairs: int = 1) -> list[list[int]]:
    """Celadon's small green apartment block, 4x5 (2 + 2*pairs wide). Door (if any) at
    (x+1, y+4): Celadon only draws its door frame at the left end of a block."""
    c = goldenrod_cel()
    # the roof's top row: Celadon draws it on pavement (y25) or on grass (y17); ours stand on grass
    top = goldenrod_rect(c, 44 if chimney else 48, 17, 4, 1) + goldenrod_rect(c, 36 if chimney else 32, 26, 4, 2)
    bot = goldenrod_rect(c, 36 if door else 32, 28, 4, 2)
    rows = top + bot
    plain = goldenrod_rect(c, 48, 17, 4, 1) + goldenrod_rect(c, 32, 26, 4, 4)
    out = []
    for j, r in enumerate(rows):
        mid = [plain[j][1], plain[j][2]] * pairs
        if door and j >= 3:
            mid[:2] = [r[1], r[2]]                 # the door and its right frame
        if chimney and j < 3 and pairs == 1:
            mid = [r[1], r[2]]
        out.append([r[0]] + mid + [r[3]])
    return out


def goldenrod_tower(floors: int = 8) -> list[list[int]]:
    """Celadon's purple-striped condominium (7 wide) stretched to a tower: roof rows, `floors`
    rows of windows, the door rows of the one with a front door. Door at (x+3, bottom)."""
    c = goldenrod_cel()
    return goldenrod_rect(c, 18, 4, 7, 4) + goldenrod_rect(c, 18, 8, 7, 1) * floors + goldenrod_rect(c, 27, 10, 7, 2)


def goldenrod_shape(kind: str) -> list[list[int]]:
    c = goldenrod_cel()
    if kind == 'tower':
        return goldenrod_tower()
    if kind == 'hut':                          # Route 5's Underground Path hut (primary tiles)
        return goldenrod_rect(load('Route5', 48), 30, 28, 4, 4)
    if kind == 'gate':                         # Route 5's gate building, south face (primary tiles)
        return goldenrod_rect(load('Route5', 48), 22, 33, 6, 7)
    if kind == 'gym':                          # Celadon Gym (primary tiles)
        return goldenrod_rect(c, 8, 26, 8, 5)
    if kind == 'shop':                         # Celadon's Game Corner prize house
        return goldenrod_rect(c, 38, 17, 3, 4)
    if kind == 'game_corner':
        return goldenrod_rect(c, 31, 17, 7, 5)
    if kind == 'dept_store':
        return goldenrod_rect(c, 9, 5, 9, 11)
    if kind == 'station':
        return goldenrod_apt(door=True, pairs=3)
    if kind.startswith('apt'):
        return goldenrod_apt(chimney='chimney' in kind, door='door' in kind)
    raise ValueError(kind)


def goldenrod_doors() -> dict[str, list[tuple[int, int]]]:
    """name -> list of door tiles (warp tiles). All are pressed toward from the tile below,
    except the gate's, which are walked onto."""
    B = goldenrod_BUILDINGS
    off = {'tower': [(3, 13)], 'hut': [(1, 3)], 'gate': [(2, 5), (3, 5)], 'gym': [(3, 4)], 'shop': [(1, 3)],
           'game_corner': [(3, 4)], 'dept_store': [(2, 9), (6, 9)], 'station': [(1, 4)], 'center': [(2, 4)],
           'apt_door': [(1, 4)], 'apt_door_chimney': [(1, 4)]}
    return {n: [(x + dx, y + dy) for dx, dy in off[k]] for n, (k, x, y) in B.items() if k in off}


def goldenrod_plan() -> list[str]:
    W, H = goldenrod_W, goldenrod_H
    rows = [['.'] * W for _ in range(H)]

    def fill(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                rows[y][x] = ch
    fill(0, 0, 1, H - 1, T)
    fill(W - 2, 0, W - 1, H - 1, T)
    fill(0, 0, W - 1, 1, T)
    fill(0, 34, W - 1, H - 1, T)
    gx = goldenrod_BUILDINGS['gate'][1]
    fill(gx, 0, gx + 5, 1, '.')                # under the gate stamp
    for x0, y0, x1, y1 in goldenrod_STREETS:
        fill(x0, y0, x1, y1, P)
    lx = goldenrod_LANE_X
    fill(lx[0], H - 2, lx[1], H - 1, '.')      # the lane's last rows are grass, as Route 34's lane
    for x, y in goldenrod_SIGNS.values():
        rows[y][x] = 'S'
    return [''.join(r) for r in rows]


def goldenrod_build() -> Map:
    mp = Map(goldenrod_plan(), ground='pavement')
    mp.build()
    c = goldenrod_cel()
    for name, (kind, x, y) in goldenrod_BUILDINGS.items():
        if kind == 'center':
            center(mp, x, y)
            continue
        for j, r in enumerate(goldenrod_shape(kind)):
            for i, v in enumerate(r):
                mp.m[y + j][x + i] = v
        if kind == 'gate':                     # Route 5's fence posts beside the steps: grass here
            for gx in (x, x + 5):
                mp.m[y + 6][gx] = mp.cell(gx, y + 6)
        if kind == 'game_corner':              # the arch's two legs below the entrance
            mp.m[y + 5][x + 2], mp.m[y + 5][x + 4] = c[22][33], c[22][35]
        if kind == 'dept_store':               # the street's top edge opens under both doors
            for dx in (2, 6):
                for i, t in enumerate((0x317, 0x16E, 0x31F)):
                    mp.m[y + 11][x + dx - 1 + i] = t | WALK
    gx, gy = goldenrod_SIGNS['gym']            # the Gym's own 2-tile sign (as Celadon's)
    mp.m[gy - 1][gx], mp.m[gy][gx] = c[30][16], c[31][16]
    for x, y in goldenrod_FLOWERS:
        mp.m[y][x] = 0x004 | WALK
    for x0, x1, y in goldenrod_FENCES:
        for x in range(x0, x1 + 1):
            if mp.m[y][x] & 0x3FF in (0x008, 0x009, 0x010, 0x011):
                mp.m[y][x] = 0x0E7 | SOLID
    return mp


def goldenrod_check(mp: Map) -> None:
    m = mp.m
    cel_ids = {v & 0x3FF for r in goldenrod_cel() for v in r}
    bad = [(x, y, hex(v & 0x3FF)) for y, r in enumerate(m) for x, v in enumerate(r)
           if (v & 0x3FF) >= 0x280 and (v & 0x3FF) not in cel_ids]
    assert not bad, ('secondary metatiles not from Celadon City', bad)
    lane = (goldenrod_LANE_X[0], goldenrod_H - 1)
    seen, allw = reach(m, lane)
    for name, doors in goldenrod_doors().items():
        for x, y in doors:
            front = (x, y) if name == 'gate' else (x, y + 1)
            assert front in seen, ('door not reachable', name, (x, y))
    for name, (x, y) in goldenrod_SIGNS.items():
        assert m[y][x] & 0xC00, ('sign not solid', name)
        assert any(p in seen for p in ((x, y + 1), (x - 1, y), (x + 1, y))), ('sign not readable', name)
    assert allw == seen, ('walkable tiles cut off', sorted(allw - seen))
    for y in (0, goldenrod_H - 1):
        assert all(m[y][x] & 0xC00 for x in range(goldenrod_W) if x not in goldenrod_LANE_X and not (y == 0 and
                   goldenrod_BUILDINGS['gate'][1] <= x < goldenrod_BUILDINGS['gate'][1] + 6)), ('open edge', y)


def gen_goldenrod(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/GoldenrodCity (General + CeladonCity tilesets).

    Crystal's Goldenrod street plan in FireRed sizes (42x40): the avenue x19-22 from the Route 35
    gate (top edge, doors (20,5) (21,5) walked onto) down to the 2-wide lane x20-21 at the bottom
    edge (Route 34); east-west streets on y9-10, y17-18 and y32-33. Radio Tower west, Gym north,
    Game Corner middle, Dept. Store and Pokemon Center south. Buildings are Celadon City's (or
    primary metatiles): goldenrod_BUILDINGS and goldenrod_doors() list them and their doors,
    goldenrod_SIGNS the sign tiles. Legend: the jmap helpers in tools/reclamation.py.
    """
    mp = goldenrod_build()
    goldenrod_check(mp)
    mp.write('GoldenrodCity')
    layouts_json_upsert([layout_entry('GoldenrodCity', 'LAYOUT_GOLDENROD_CITY', mp.m, 'gTileset_General', 'gTileset_CeladonCity')])
    for name, doors in goldenrod_doors().items():
        print('  %-14s door %s' % (name, ' '.join('(%d,%d)' % d for d in doors)))


# ---------------------------------------------------------------------------------------------
# gen_goldenrod_gym

# Crystal's GoldenrodGym (10x9 blocks = 20x18) walkability, one sky row added below; the flower
# boxes of Crystal's maze are open sky here. Coordinates are Crystal's. Crystal's floor at (0,14)
# (0,15), shut in beside the left statue, is sky too.
goldenrod_gym_PLAN = [
    '####################',
    '##................##',
    '.......#####........',
    '..######....######..',
    '...###.#..###.###..#',
    '.#..#....##....#....',
    '.#..#.........#.....',
    '....#..#..#...#.##..',
    '.####..#..#...#..##.',
    '..#...........##..#.',
    '...##.#.##..#...#.#.',
    '.#..#..........##.#.',
    '..#.##........#...#.',
    '#....#..........##..',
    '##..#.#.####..###.#.',
    '#S..S.###..##.#.....',
    '#......##....##.#...',
    '..DD......##......##',
    '####################',
]
goldenrod_gym_WHITNEY = (8, 3)
goldenrod_gym_TRAINERS = {'Lass Carrie': (9, 13), 'Lass Bridget': (9, 6),
                          'Beauty Victoria': (0, 2), 'Beauty Samantha': (19, 5)}
goldenrod_gym_GUIDE = (5, 15)


def gen_goldenrod_gym(argv: Sequence[str] = ()) -> None:
    """Generate Goldenrod Gym on Crystal's floor plan (20x18 plus one sky row), drawn like
    Violet Gym: Crystal's maze of walkways between flower boxes, as plank walkways over open sky.
    Coordinates are Crystal's: mat (2,17) (3,17), statues (1,15) (4,15), Whitney (8,3).
    """
    P_ = goldenrod_gym_PLAN
    walk = lambda x, y: P_[y][x] in '.D'
    for x, y in list(goldenrod_gym_TRAINERS.values()) + [goldenrod_gym_WHITNEY, goldenrod_gym_GUIDE]:
        assert walk(x, y), ('person on sky', x, y)
    m = violet_gym_build(P_)
    seen, allw = reach(m, (2, 16))
    assert {goldenrod_gym_WHITNEY, goldenrod_gym_GUIDE} | set(goldenrod_gym_TRAINERS.values()) <= seen
    out = write_layout_bins('GoldenrodCity_Gym', m, [tower_tiles_METATILE['GYM_SKY_PLAIN'] | SOLID] * 4)
    print('wrote', out, len(P_[0]), 'x', len(P_))
    assert allw == seen, ('walkway cut off', sorted(allw - seen))
    layouts_json_upsert([layout_entry('GoldenrodCity_Gym', 'LAYOUT_GOLDENROD_CITY_GYM', m, 'gTileset_Building', 'gTileset_PewterGym')])


def gen_goldenrod_game_corner(argv: Sequence[str] = ()) -> None:
    """Generate Goldenrod's Game Corner: Celadon's Game Corner without Team Rocket's poster
    (11,0-1) and the hideout stairwell (15-17,2), which become plain wall and floor.
    The purple counter in front of where the stairs were stays, without the stair rail on its top.
    """
    m = load('CeladonCity_GameCorner', 18)
    m[0][11], m[1][11] = m[0][10], m[1][10]          # poster -> wall
    for x in (15, 16, 17):
        m[2][x] = m[2][13]                           # stairs -> floor along the wall
    m[3][16] = m[3][17] = m[3][15]                   # the stair rail over the counter top -> plain top
    assert m[2][13] & 0x3FF == 0x292 and m[0][10] & 0x3FF == 0x281, 'Celadon Game Corner changed'
    out = write_layout_bins('GoldenrodCity_GameCorner', m, 'CeladonCity_GameCorner')
    print('wrote', out, len(m[0]), 'x', len(m))
    layouts_json_upsert([layout_entry('GoldenrodCity_GameCorner', 'LAYOUT_GOLDENROD_CITY_GAME_CORNER', m,
                                      'gTileset_Building', 'gTileset_GameCorner')])


PEOPLE = game('graphics', 'object_events', 'pics', 'people')
PALDIR = game('graphics', 'object_events', 'palettes')
HEX = '0123456789ABCDEF'


def read_pal(name: str) -> list[int]:
    lines = open(os.path.join(PALDIR, name + '.pal')).read().split()
    vals = [int(v) for v in lines[3:]]
    return vals[:48]


def load_frames(name: str) -> tuple[list[list[list[int]]], list[int]]:
    from PIL import Image
    im = Image.open(os.path.join(PEOPLE, name + '.png'))
    n = im.size[0] // 16
    return [[[im.getpixel((f * 16 + x, y)) for x in range(16)] for y in range(32)] for f in range(n)], im.getpalette()[:48]


# ---- shared by the overworld sprite generators (Elm, the rivals, Falkner, Bugsy, Farfetch'd).
# Each generator keeps its own pixels, palette, close-up framing and extra previews.

def sprite_sheet(frames: list[list[list[int]]], pal: list[int]) -> Image.Image:
    """Frames (rows of colour indices, all one size) side by side as an indexed image."""
    from PIL import Image
    h, w = len(frames[0]), len(frames[0][0])
    im = Image.new('P', (w * len(frames), h), 0)
    im.putpalette(pal + [0] * (768 - len(pal)))
    for f, fr in enumerate(frames):
        for y in range(h):
            for x in range(w):
                im.putpixel((f * w + x, y), fr[y][x])
    return im


def export_sprite(frames: list[list[list[int]]], pal: list[int], out: str, title: str,
                  scale: int = 10) -> tuple[Image.Image, Image.Image]:
    """Write the game's sheet to OUT (4-bit indexed, index 0 transparent) and an enlarged RGB
    preview to renders/TITLE_sheet.png. Returns (indexed sheet, RGB sheet) for further previews."""
    from PIL import Image
    im = sprite_sheet(frames, pal)
    im.save(out, bits=4, transparency=0)
    rgb = im.convert('RGB')
    rgb.resize((rgb.width * scale, rgb.height * scale), Image.NEAREST).save(render_path(title + '_sheet.png'))
    return im, rgb


def sprite_closeup(rgb: Image.Image, bg: tuple[int, ...], title: str, top: int, scale: int = 20) -> None:
    """renders/TITLE_closeup.png: the three standing poses (south, north, west) from row TOP down,
    on a 48x24 background of colour BG, enlarged SCALE times."""
    from PIL import Image
    close = Image.new('RGB', (48, 24), bg)
    for i in range(3):
        close.paste(rgb.crop((i * 16, top, i * 16 + 16, 32)), (i * 16, 0))
    close.resize((48 * scale, 24 * scale), Image.NEAREST).save(render_path(title + '_closeup.png'))


def print_frames(frames: list[list[list[int]]], first_row: int) -> None:
    """Print the frames side by side as hex from FIRST_ROW down ('.' = transparent)."""
    for y in range(first_row, len(frames[0])):
        print('  '.join(''.join('.' if p == 0 else HEX[p] for p in fr[y]) for fr in frames))


def indices_used(frames: list[list[list[int]]]) -> list[int]:
    return sorted({p for fr in frames for r in fr for p in r})


# ---------------------------------------------------------------------------------------------
# gen_whitney_sprite

whitney_sprite_PAL = 'npc_pink'
# woman_1 is drawn in npc_green; these remap its indices into npc_pink (5-7 pinks, 8-A blues,
# B-D greys, E white). Head: olive hair -> pink, green hair ties and plum outline -> dark pink.
whitney_sprite_HEAD_REMAP = {7: 6, 6: 5, 10: 7, 9: 7, 13: 7}
# top half of the dress -> white top with grey shading; hair hanging behind the neck stays hair
whitney_sprite_TOP_REMAP = {11: 14, 12: 11, 13: 12, 7: 6}
# bottom half -> blue denim skirt; green shoes -> dark pink
whitney_sprite_SKIRT_REMAP = {11: 9, 12: 9, 13: 10, 9: 7, 10: 7}
# first body row (collar) and first skirt row of each frame: standing frames vs walk frames
whitney_sprite_ROWS = {f: (24, 27) if f in (0, 1, 2) else (25, 28) for f in range(9)}


def whitney_sprite_build() -> list[list[list[int]]]:
    src, _ = load_frames('woman_1')
    new = []
    for f, fr in enumerate(src[:9]):
        body, skirt = whitney_sprite_ROWS[f]
        rows = []
        for y, row in enumerate(fr):
            remap = (whitney_sprite_HEAD_REMAP if y < body else
                     whitney_sprite_TOP_REMAP if y < skirt else whitney_sprite_SKIRT_REMAP)
            rows.append([remap.get(p, p) for p in row])
        new.append(rows)
    return new


def gen_whitney_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the WHITNEY overworld sheet (9 frames, 16x32, npc_pink palette).

    A repaint of FireRed's woman_1 sheet (hair in two bunches at the sides): the hair
    becomes bright pink, the dress a white top over a blue denim skirt, the shoes dark
    pink. Sibling of gen_prof_elm_sprite.py, whose helpers it reuses.
    graphics/object_events/pics/people/whitney.png  (OBJ_EVENT_GFX_WHITNEY)
    """
    pal = read_pal(whitney_sprite_PAL)
    frames = whitney_sprite_build()
    out = os.path.join(PEOPLE, 'whitney.png')
    im, rgb = export_sprite(frames, pal, out, 'Whitney')
    sprite_closeup(rgb, tuple(pal[:3]), 'Whitney', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 12)
