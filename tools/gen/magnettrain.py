"""The Magnet Train: its tileset, the station (one layout, a map in Goldenrod and one in Saffron), and
the station's door in Saffron City."""
import json, os, shutil, struct
from collections.abc import Sequence
from gen.common import SOLID, WALK, layout_entry, layouts_json_upsert, load, write_layout_bins
from gen.hideout import hideout_floor
from gen.radiotower import MAT, MAT_BELOW, OFFICE
from gen.route27 import add_to_group, warp
from gen.route45 import obj
from reclamation import GAME, Tileset, crystal_collision, render, tileset_dirs

# ---------------------------------------------------------------------------------------------
# The tileset and the station
#
# Crystal's two stations are one room, 20x18 cells (Crystal (x, y) is our (x, y)): a brick wall, a
# platform either side of the track with the train on it, a fence with a gate where the officer
# stands, and below it a hall with seats and the way out.
#
# FireRed has no train, so the upper half (rows 0-9: wall, platforms, track, train, fence and gate)
# and the hall's seats are Crystal's own pixels, each cell a metatile, in colours of ours: Crystal
# draws with four shades, and each shade becomes a colour of a ramp chosen by what the cell is
# (steel for the building, blue and white for the train, red for the seats), all in one palette.
# The hall itself is FireRed's office look, as the Radio Tower (the hideout's wall drawer).
#
# gTileset_MagnetTrain is a copy of FireRed's Condominiums tileset (the office look's). Its
# tiles.png is shared with Silph Co, whose tiles the office look does not use: ours overwrite those.
# Palette 10 is the only one of the secondary's six that Condominiums' metatiles leave unused.
SRC = 'data/tilesets/secondary/condominiums'
DST = 'data/tilesets/secondary/magnet_train'
CRYSTAL_MAP, W, H = 'GoldenrodMagnetTrainStation', 20, 18
PAL = 10
RAMPS = {  # Crystal's four shades, darkest first
    'steel': [(41, 49, 65), (98, 106, 123), (164, 172, 189), (230, 234, 238)],
    'train': [(41, 49, 65), (57, 98, 189), (148, 197, 246), (255, 255, 255)],
    'seat': [(74, 24, 32), (172, 49, 57), (238, 106, 98), (255, 222, 205)],
}
SEATS = [(x, y) for y in (10, 12) for x in range(4, 8)]
TRAIN = (4, 4)                                          # the parked train's top left cell; it is 10x2
WINDOW = (56, 8, 104, 23)                               # the opening, on the train's 160x32 picture
RAIL = 29                                               # the rail's row, drawn in another shade beside the train's nose
CABIN = [(255, 238, 164), (246, 205, 98), (205, 131, 65)]         # lamp light, wall, seat backs
GATE = (9, 9)                                           # the officer's cell, the only way through the fence
TRAIN_DOORS = [(6, 5), (11, 5)]


def outside_train(px: list[list[int]], track: list[int]) -> set[tuple[int, int]]:
    """The pixels of the train's 160x32 picture beside its outline: from each side, the run of the track's shade."""
    out = set()
    for y in range(32):
        for xs in (range(160), range(159, -1, -1)):
            edge = px[y][xs[0]]
            if edge == track[y] or y == RAIL:
                for x in xs:
                    if px[y][x] != edge:
                        break
                    out.add((x, y))
    return out


def in_window(x: int, y: int) -> tuple[bool, int] | None:
    """The middle car's window: (is it a post, the CABIN colour behind), or None outside it."""
    x0, y0, x1, y1 = WINDOW
    if not (x0 <= x < x1 and y0 - 1 <= y <= y1):
        return None
    return y in (y0 - 1, y1) or x in (x0, x0 + 15, x1 - 16, x1 - 1), 0 if y < y0 + 4 else 1 if y < y1 - 5 else 2


def ramp(x: int, y: int) -> str:
    return 'train' if y in (4, 5) and 4 <= x <= 13 else 'seat' if (x, y) in SEATS else 'steel'


def build() -> list[list[int]]:
    """Write gTileset_MagnetTrain's files and return the station's block rows."""
    src, dst = os.path.join(GAME, SRC), os.path.join(GAME, DST)
    os.makedirs(os.path.join(dst, 'palettes'), exist_ok=True)
    for n in range(16):
        shutil.copyfile(os.path.join(src, 'palettes/%02d.pal' % n), os.path.join(dst, 'palettes/%02d.pal' % n))
    cols = [(255, 0, 255)] + [c for r in RAMPS.values() for c in r] + CABIN
    with open(os.path.join(dst, 'palettes/%02d.pal' % PAL), 'w', newline='') as fh:
        fh.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))

    condo = Tileset(tileset_dirs()['gTileset_Condominiums'])
    kept = len(condo.attrs)
    free = sorted(set(range(384)) - {(v & 0x3FF) - 640 for v in condo.metatiles if v & 0x3FF >= 640} - {0})
    from PIL import Image
    png = Image.open(os.path.join(src, 'tiles.png'))
    px = png.load()

    shot = render(CRYSTAL_MAP, W // 2, H // 2, 'train_station', 1)
    assert shot.size == (W * 16, H * 16), shot.size
    shades = sorted(set(shot.getdata()))
    assert len(shades) == 4, shades
    tiles: list[tuple] = []
    metas: list[int] = []
    cells: dict[tuple[int, int], int] = {}
    seen: dict[tuple, int] = {}

    def tile(g: tuple) -> int:
        if g not in tiles:
            tiles.append(g)
        return 640 + free[tiles.index(g)]

    # the train as the ride draws it: the track beside its nose in steel, and the middle car's lit window
    tx, ty = TRAIN[0] * 16, TRAIN[1] * 16
    px_train = [[shades.index(shot.getpixel((tx + i, ty + j))) for i in range(160)] for j in range(32)]
    track = [shades.index(shot.getpixel((tx + 160 + 8, ty + j))) for j in range(32)]
    beside = outside_train(px_train, track)

    def colour(i: int, j: int, base: int) -> int:
        at = (i - tx, j - ty)
        shade = shades.index(shot.getpixel((i, j)))
        if not (0 <= at[0] < 160 and 0 <= at[1] < 32):
            return base + shade
        if at in beside:
            return 1 + track[at[1]]
        pane = in_window(*at)
        return base + shade if not pane else base if pane[0] else 13 + pane[1]

    for y in range(H):
        for x in range(W):
            if y > 9 and (x, y) not in SEATS:
                continue
            base = 1 + 4 * list(RAMPS).index(ramp(x, y))
            g = tuple(tuple(colour(x * 16 + i, y * 16 + j, base) for i in range(16)) for j in range(16))
            if g not in seen:
                seen[g] = 0x280 + kept + len(seen)
                metas.extend(tile(tuple(row[qx:qx + 8] for row in g[qy:qy + 8])) | PAL << 12 for qy in (0, 8) for qx in (0, 8))
                metas.extend([0, 0, 0, 0])
            cells[x, y] = seen[g]
    assert len(tiles) <= len(free) and 0x280 + kept + len(seen) <= 0x400, (len(tiles), len(free), len(seen))
    for k, g in enumerate(tiles):
        t = free[k]
        for j in range(8):
            for i in range(8):
                px[(t % 16) * 8 + i, (t // 16) * 8 + j] = g[j][i]
    png.save(os.path.join(dst, 'tiles.png'), bits=4)
    with open(os.path.join(dst, 'metatiles.bin'), 'wb') as fh:
        fh.write(struct.pack('<%dH' % (len(condo.metatiles) + len(metas)), *condo.metatiles, *metas))
    with open(os.path.join(dst, 'metatile_attributes.bin'), 'wb') as fh:
        fh.write(struct.pack('<%dI' % (kept + len(seen)), *condo.attrs, *[0] * len(seen)))
    print('magnet_train tileset: %d tiles over Silph Co\'s, %d metatiles from %s' % (len(tiles), len(seen), hex(0x280 + kept)))

    # The hall, by the office drawer: everything above the fence is wall to it, but the gate.
    crystal = crystal_collision(CRYSTAL_MAP)[0]
    mats = [p for p, c in crystal.items() if c == 'WARP_CARPET_DOWN']
    assert sorted(mats) == [(8, 17), (9, 17)] and crystal[GATE] == 'FLOOR', mats
    assert all(crystal[p] == 'UP_WALL' for p in SEATS) and all(crystal[p] == 'DOOR' for p in TRAIN_DOORS)
    hall = {p: 'FLOOR' if p == GATE else 'WALL' if p[1] <= 9 or c == 'UP_WALL' else c for p, c in crystal.items()}
    rows, plan = hideout_floor('MagnetTrainStation', ((hall, mats), {p: cells[p] for p in SEATS}, [], {}), look=OFFICE,
                               warp_tiles={p: MAT for p in mats})
    assert not any('=' in line for line in plan), ('a wall one cell thick: the office look has none', plan)
    for (x, y), m in cells.items():                      # Crystal's cells: walked on where Crystal's are floor
        if y <= 9:
            rows[y][x] = (WALK if crystal[x, y] == 'FLOOR' else SOLID) | m
    rows.append([SOLID | (MAT_BELOW if (x, H - 1) in mats else OFFICE['VOID']) for x in range(W)])
    return rows


def station_map(city: str, mapsec: str, music: str, back: tuple[str, int], people: list[dict]) -> None:
    name = city + 'City_MagnetTrainStation'
    officer = obj('POLICEMAN', *GATE, name + '_EventScript_Officer') | {"local_id": 'LOCALID_%s_STATION_OFFICER' % city.upper()}
    m = {"id": 'MAP_%s_CITY_MAGNET_TRAIN_STATION' % city.upper(), "name": name, "layout": 'LAYOUT_MAGNET_TRAIN_STATION',
         "music": music, "region_map_section": mapsec, "requires_flash": False, "weather": "WEATHER_NONE",
         "map_type": "MAP_TYPE_INDOOR", "allow_cycling": False, "allow_escaping": False, "allow_running": False,
         "show_map_name": False, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
         "object_events": [officer] + people,
         "warp_events": [warp(8, 17, *back) | {"elevation": 3}, warp(9, 17, *back) | {"elevation": 3}],
         "coord_events": [], "bg_events": []}
    d = os.path.join(GAME, 'data/maps', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group(name)


# The station's door in Saffron City: FireRed's Saffron has no station, so the west house of the
# north-west row (Crystal's station stands in that corner) gets the front of the house beside it,
# which has a door (COPYCAT's), and a sign stands at its left.
SAFFRON_HOUSE, SAFFRON_DOORED = 17, 21                  # the houses' west columns; their fronts are rows 13-14
SAFFRON_DOOR, SAFFRON_SIGN, SIGN = (18, 14), (16, 14), 0x002


def saffron_door() -> None:
    w = 66
    rows = load('SaffronCity', w)
    for y in (13, 14):
        rows[y][SAFFRON_HOUSE:SAFFRON_HOUSE + 4] = rows[y][SAFFRON_DOORED:SAFFRON_DOORED + 4]
    rows[SAFFRON_SIGN[1]][SAFFRON_SIGN[0]] = rows[14][29]                 # the city sign's block
    assert rows[14][29] & 0x3FF == SIGN, hex(rows[14][29])
    with open(os.path.join(GAME, 'data/layouts/SaffronCity/map.bin'), 'wb') as fh:
        fh.write(struct.pack('<%dH' % (w * len(rows)), *[b for r in rows for b in r]))


def gen_magnet_train(argv: Sequence[str] = ()) -> None:
    """Generate gTileset_MagnetTrain, the station's layout, its two map.json files and Saffron's station door."""
    rows = build()
    write_layout_bins('MagnetTrainStation', rows, [SOLID | OFFICE['VOID']] * 4)
    layouts_json_upsert([layout_entry('MagnetTrainStation', 'LAYOUT_MAGNET_TRAIN_STATION', rows, 'gTileset_Building',
                                      'gTileset_MagnetTrain')])
    # the doors back out are the cities' last warps (added to their map.json by hand)
    station_map('Goldenrod', 'MAPSEC_GOLDENROD_CITY', 'MUS_GOLDENROD_CITY', ('MAP_GOLDENROD_CITY', GOLDENROD_WARP),
                [obj('GENTLEMAN', 11, 14, 'GoldenrodCity_MagnetTrainStation_EventScript_Gentleman', 'WANDER_AROUND')
                 | {"movement_range_x": 1, "movement_range_y": 2}])   # Crystal's wanders 2 each way: ours keeps off the way to the gate
    station_map('Saffron', 'MAPSEC_SAFFRON_CITY', 'MUS_PEWTER', ('MAP_SAFFRON_CITY', SAFFRON_WARP),
                [obj('GYM_GUY', 11, 14, 'SaffronCity_MagnetTrainStation_EventScript_GymGuy', 'WANDER_AROUND')
                 | {"movement_range_x": 1, "movement_range_y": 1},
                 obj('WOMAN_1', 8, 11, 'SaffronCity_MagnetTrainStation_EventScript_Teacher', 'FACE_LEFT')])
    saffron_door()


GOLDENROD_WARP, SAFFRON_WARP = 0, 15                    # set below from the cities' map.json
for _city, _door in (('GoldenrodCity', (11, 15)), ('SaffronCity', SAFFRON_DOOR)):
    _warps = json.load(open(os.path.join(GAME, 'data/maps', _city, 'map.json')))['warp_events']
    _n = [i for i, w in enumerate(_warps) if (w['x'], w['y']) == _door]
    assert len(_n) == 1, (_city, 'needs one warp at its station door', _door)
    if _city == 'GoldenrodCity':
        GOLDENROD_WARP = _n[0]
    else:
        SAFFRON_WARP = _n[0]


# ---------------------------------------------------------------------------------------------
# The ride (src/magnet_train.c): Crystal's scene, the train between two fences and rows of trees.
#
# Three pictures: the scenery (BG3, runs past), the cabin behind the train's window (BG1) and the train
# (BG2, with a hole for the window); the player's sprite stands between the last two. Fence, track and
# train are Crystal's pixels in the station's ramps; the trees are FireRed's. FireRed's player is taller
# than Crystal's, so the middle car's window is 15 pixels high (Crystal's is 6).
RIDE = 'graphics/magnet_train'
TRAIN_Y = 64                                            # the train's top on the screen


def gen_magnet_train_ride(argv: Sequence[str] = ()) -> None:
    """Generate the Magnet Train's ride scene: graphics/magnet_train (tiles, palettes, three tilemaps)."""
    from PIL import Image
    from reclamation import CRYSTAL, Renderer
    sheet = Image.open(os.path.join(CRYSTAL, 'gfx/tilesets/train_station.png')).convert('L')
    shades = sorted(set(sheet.getdata()))
    assert len(shades) == 4, shades

    def crystal_tile(n: int) -> list[list[int]]:
        return [[shades.index(sheet.getpixel((n % 16 * 8 + i, n // 16 * 8 + j))) for i in range(8)] for j in range(8)]

    def tilemap(name: str) -> bytes:
        with open(os.path.join(CRYSTAL, 'gfx/overworld', name), 'rb') as fh:
            return fh.read()

    # the scenery, 32 pixels that repeat: 3 cells of trees, fence, track, fence, 2 cells of trees
    dirs = tileset_dirs()
    trees = Renderer(Tileset(dirs['gTileset_General']), Tileset(dirs['gTileset_PalletTown']))
    tree_px = {}
    for cy, pair in ((0, (0x014, 0x015)), (1, (0x01C, 0x01D)), (2, (0x024, 0x025)), (8, (0x00E, 0x00F)), (9, (0x014, 0x015))):
        for cx in (0, 1):
            cell = trees.metatile(pair[cx])
            tree_px.update({(cx * 16 + i, cy * 16 + j): cell.getpixel((i, j)) for j in range(16) for i in range(16)})
    tree_cols = sorted(set(tree_px.values()))
    assert len(tree_cols) <= 15, tree_cols
    strip = tilemap('magnet_train_bg.tilemap')
    rows = {y: [crystal_tile(strip[y * 2 + x]) for x in (0, 1)] for y in range(4, 14)}
    track = [rows[6 + j // 8][0][j % 8][0] for j in range(32)]        # every track row is one shade

    tiles: list[tuple] = [((0,) * 8,) * 8]

    def entry(g: tuple, pal: int) -> int:
        if g not in tiles:
            tiles.append(g)
        return tiles.index(g) | pal << 12

    steel, body, cabin = 1, 1 + 4, 1 + 12
    scenery = [[0] * 32 for _ in range(32)]
    for ty in range(20):
        for tx in range(32):
            if 6 <= ty < 16:
                g = tuple(tuple(steel + v for v in row) for row in rows[ty - 2][tx % 2])
                scenery[ty][tx] = entry(g, 1)
            else:
                g = tuple(tuple(1 + tree_cols.index(tree_px[tx % 4 * 8 + i, ty * 8 + j]) for i in range(8)) for j in range(8))
                scenery[ty][tx] = entry(g, 0)

    # the train, clear in the window and outside its outline: from each side, the run of the track's shade
    fg = tilemap('magnet_train_fg.tilemap')
    px = [[0] * 160 for _ in range(32)]
    for k, n in enumerate(fg):
        for j, row in enumerate(crystal_tile(n)):
            px[k // 20 * 8 + j][k % 20 * 8:k % 20 * 8 + 8] = row
    clear = outside_train(px, track)
    art = [[0 if (x, y) in clear else body + px[y][x] for x in range(160)] for y in range(32)]
    behind = [[0] * 160 for _ in range(32)]
    for y in range(32):
        for x in range(160):
            pane = in_window(x, y)
            if pane:
                art[y][x] = body if pane[0] else 0
                behind[y][x] = cabin + pane[1]

    def layer(pic: list[list[int]]) -> list[list[int]]:
        out = [[0] * 64 for _ in range(32)]
        for ty in range(4):
            for tx in range(20):
                g = tuple(tuple(pic[ty * 8 + j][tx * 8:tx * 8 + 8]) for j in range(8))
                out[TRAIN_Y // 8 + ty][tx] = entry(g, 1) if any(map(any, g)) else 0
        return out

    maps = {'scenery': scenery, 'train': layer(art), 'cabin': layer(behind)}
    out = os.path.join(GAME, RIDE)
    os.makedirs(out, exist_ok=True)
    for name, m in maps.items():
        with open(os.path.join(out, name + '.bin'), 'wb') as fh:
            for block in range(0, len(m[0]), 32):           # a 64-wide map is two 32x32 blocks
                fh.write(struct.pack('<1024H', *[v for row in m for v in row[block:block + 32]]))
    ride_cols = [(255, 0, 255)] + RAMPS['steel'] + RAMPS['train'] + [(0, 0, 0)] * 4 + CABIN
    pals = {'trees': [(255, 0, 255)] + tree_cols, 'train': ride_cols}
    for name, cols in pals.items():
        with open(os.path.join(out, name + '.pal'), 'w', newline='') as fh:
            fh.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in (cols + [(0, 0, 0)] * 16)[:16]))
    png = Image.new('P', (128, (len(tiles) + 15) // 16 * 8))
    png.putpalette([v for c in ride_cols for v in c])
    for k, g in enumerate(tiles):
        for j in range(8):
            for i in range(8):
                png.putpixel((k % 16 * 8 + i, k // 16 * 8 + j), g[j][i])
    png.save(os.path.join(out, 'tiles.png'), bits=4)
    print('magnet train ride: %d tiles' % len(tiles))

    # a preview: the train in the middle of the GBA's screen
    from reclamation import render_path
    shown = Image.new('RGB', (240, 160))
    look = [(cols + [(0, 0, 0)] * 16)[:16] for cols in pals.values()]
    for name, dx in (('scenery', 0), ('cabin', 40), ('train', 40)):
        for ty in range(20):
            for tx in range(30):
                e = maps[name][ty][tx]
                for j in range(8):
                    for i in range(8):
                        v, x = tiles[e & 0x3FF][j][i], tx * 8 + i + dx
                        if v and x < 240:
                            shown.putpixel((x, ty * 8 + j), look[e >> 12][v])
    shown.resize((960, 640), 0).save(render_path('magnet_train_ride.png'))
