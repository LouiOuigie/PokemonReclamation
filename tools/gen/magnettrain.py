"""The Magnet Train: its tileset, the station (one layout, a map in Goldenrod and one in Saffron), and
the station's door in Saffron City."""
import json, os, shutil, struct
from collections.abc import Sequence
from gen.common import SOLID, WALK, layout_entry, layouts_json_upsert, load, write_layout_bins
from gen.hideout import hideout_floor
from gen.radiotower import MAT, MAT_BELOW, OFFICE
from gen.route27 import add_to_group, warp
from gen.route45 import obj
from tbd import GAME, Tileset, crystal_collision, render, tileset_dirs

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
GATE = (9, 9)                                           # the officer's cell, the only way through the fence
TRAIN_DOORS = [(6, 5), (11, 5)]


def ramp(x: int, y: int) -> str:
    return 'train' if y in (4, 5) and 4 <= x <= 13 else 'seat' if (x, y) in SEATS else 'steel'


def build() -> list[list[int]]:
    """Write gTileset_MagnetTrain's files and return the station's block rows."""
    src, dst = os.path.join(GAME, SRC), os.path.join(GAME, DST)
    os.makedirs(os.path.join(dst, 'palettes'), exist_ok=True)
    for n in range(16):
        shutil.copyfile(os.path.join(src, 'palettes/%02d.pal' % n), os.path.join(dst, 'palettes/%02d.pal' % n))
    cols = [(255, 0, 255)] + [c for r in RAMPS.values() for c in r] + [(0, 0, 0)] * 3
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

    for y in range(H):
        for x in range(W):
            if y > 9 and (x, y) not in SEATS:
                continue
            base = 1 + 4 * list(RAMPS).index(ramp(x, y))
            g = tuple(tuple(base + shades.index(shot.getpixel((x * 16 + i, y * 16 + j))) for i in range(16)) for j in range(16))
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
