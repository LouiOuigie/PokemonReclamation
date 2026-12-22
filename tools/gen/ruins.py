"""Ruins of Alph generators: the tiles added to Tanoby's tileset, the maps and their events,
and the Unown puzzle art and screen. Delete when the Ruins are finished (ADR 0005)."""
import json, math, os, random, struct
from collections.abc import Callable, Iterable, Sequence
from typing import Any, TYPE_CHECKING
from reclamation import GAME, Json, game, render_path
from gen.common import G, Map, P, R, SOLID, T, TREE_BORDER, WALK, append_tileset, gate_ew, layout_entry, layouts_json_upsert, load, plain_metatiles, seg, write_layout_bins
if TYPE_CHECKING:
    from PIL import Image


# ---------------------------------------------------------------------------------------------
# gen_ruins_tiles

ruins_tiles_TS = os.path.join(GAME, 'data/tilesets/secondary/tanoby_ruins')
ruins_tiles_ORIG_TILES, ruins_tiles_ORIG_METATILES = 80, 94
ruins_tiles_FIRST_METATILE = 640 + ruins_tiles_ORIG_METATILES          # 0x2DE
PAL_STONE, PAL_SAND, PAL_DOOR = 7, 8, 11


def _orig() -> tuple[Any, tuple[int, ...]]:  # Any: Pillow's PixelAccess type exists only in its stubs, not at runtime
    from PIL import Image
    png = Image.open(os.path.join(ruins_tiles_TS, 'tiles.png'))
    px = png.load()
    m = open(os.path.join(ruins_tiles_TS, 'metatiles.bin'), 'rb').read()[:ruins_tiles_ORIG_METATILES * 16]
    return px, struct.unpack('<%dH' % (len(m) // 2), m)


def grid_of(mid: int) -> list[list[int]]:
    """16x16 colour-index grid of an original metatile's bottom layer (secondary tiles only)."""
    px, v = _orig()
    e = v[(mid - 0x280) * 8:(mid - 0x280) * 8 + 4]
    g = [[0] * 16 for _ in range(16)]
    for q, ent in enumerate(e):
        t, hf, vf = (ent & 0x3FF) - 640, (ent >> 10) & 1, (ent >> 11) & 1
        for y in range(8):
            for x in range(8):
                sx, sy = (7 - x if hf else x), (7 - y if vf else y)
                g[(q // 2) * 8 + y][(q % 2) * 8 + x] = px[(t % 16) * 8 + sx, (t // 16) * 8 + sy]
    return g


def floor() -> list[list[int]]:
    return grid_of(0x288)          # palette 7 sandy floor


def ruins_tiles_statue() -> list[list[int]]:
    """Small stone idol (an Unown-like eye) on a pedestal, on floor."""
    g = floor()
    for y in range(11, 16):
        for x in range(3, 13):
            g[y][x] = 1 if y in (11, 15) or x in (3, 12) else (4 if y == 12 else 2)
    for y in range(9, 11):
        for x in range(6, 10):
            g[y][x] = 1 if x in (6, 9) else 11
    for y in range(1, 10):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 5) ** 2
            if d <= 16:
                g[y][x] = 1 if d > 11 else (5 if (x < 7 and y < 4) else 4)
    for y in range(4, 7):
        for x in range(6, 10):
            g[y][x] = 1 if (y in (4, 6) or x in (6, 9)) else 8
    for x, y in ((5, 9), (10, 9), (5, 1), (10, 1)):
        g[y][x] = 1
    return g


def panel() -> list[list[int]]:
    """The sliding-tile puzzle: a raised slab with a 4x4 grid of small tiles."""
    g = floor()
    for y in range(1, 15):
        for x in range(1, 15):
            g[y][x] = 1 if y in (1, 14) or x in (1, 14) else 3
    for i in range(4):
        for j in range(4):
            for y in range(3 + j * 3, 5 + j * 3):
                for x in range(3 + i * 3, 5 + i * 3):
                    g[y][x] = 5 if (i + j) % 2 else 8
    for x in range(2, 15):
        g[15][x] = 7
    return g


def tablet() -> list[list[int]]:
    """The description sign: a stone tablet with lines of writing."""
    g = floor()
    for y in range(1, 15):
        for x in range(2, 14):
            g[y][x] = 1 if y in (1, 14) or x in (2, 13) else 4
    for y in (4, 7, 10):
        for x in range(4, 12):
            if (x * 3 + y) % 4:
                g[y][x] = 6
    for x in range(3, 14):
        g[15][x] = 7
    return g


def hole() -> list[list[int]]:
    """Collapsed floor: a dark pit (MB_FALL_WARP)."""
    g = floor()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 7.0) ** 2 + ((y - 8) / 6.5) ** 2
            if d <= 1.0:
                g[y][x] = 11 if d > 0.8 else (7 if d > 0.6 else 1)
    return g


def door_open() -> list[list[int]]:
    """The sealed gem door of Tanoby's wall with its panel gone: a dark doorway."""
    g = grid_of(0x28C)
    for y in range(2, 16):
        for x in range(4, 12):
            g[y][x] = 1
    for x in range(4, 12):
        g[2][x] = 13
    return g


def stairs() -> list[list[int]]:
    """Stone steps going up into the dark (MB_CAVE_DOOR), sandstone palette."""
    g = [[8] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if x in (0, 15):
                g[y][x] = 1
            elif x in (1, 14):
                g[y][x] = 3
            elif y < 4:
                g[y][x] = 1
            else:
                band = (y - 4) % 3
                g[y][x] = (13 if y < 7 else 3) if band == 0 else (6 if y < 10 else 2 if band == 1 else 9)
    return g


GLYPHS = (
    ('.##.', '#..#', '#.##', '#..#', '.##.'),
    ('#..#', '.##.', '..#.', '.#..', '#...'),
    ('###.', '..#.', '.##.', '..#.', '###.'),
    ('#.#.', '#.#.', '.#..', '.#..', '###.'),
)


def glyph_wall(n: int) -> list[list[int]]:
    """Tanoby's sandstone wall face with Unown-like writing carved into it."""
    g = grid_of(0x287)
    for row in (0, 1):
        gl = GLYPHS[(n + row) % len(GLYPHS)]
        for i, line in enumerate(gl):
            for j, c in enumerate(line):
                if c == '#':
                    for ox in (0, 1):
                        x, y = (2 + row * 7) + j + ox, 3 + i * 2
                        if y < 13:
                            g[y][x] = 13
    return g


# name, palette, pixel drawing (called by write), attributes (behaviour | encounter<<24 | layer<<29)
ruins_tiles_SPECS = [
    ('RUINS_STATUE', PAL_STONE, lambda: ruins_tiles_statue(), 0),
    ('RUINS_PANEL', PAL_STONE, lambda: panel(), 0),
    ('RUINS_TABLET', PAL_STONE, lambda: tablet(), 0),
    ('RUINS_HOLE', PAL_STONE, lambda: hole(), 0x66),            # MB_FALL_WARP
    ('RUINS_DOOR_OPEN', PAL_DOOR, lambda: door_open(), 0x60),   # MB_CAVE_DOOR
    ('RUINS_STAIRS', PAL_SAND, lambda: stairs(), 0x60),         # MB_CAVE_DOOR
] + [('RUINS_GLYPH_WALL_%d' % n, PAL_SAND, (lambda n=n: glyph_wall(n)), 0) for n in range(4)]
ruins_tiles_METATILE = {name: ruins_tiles_FIRST_METATILE + i for i, (name, *_rest) in enumerate(ruins_tiles_SPECS)}


def ruins_tiles_write() -> None:
    specs = [(name, pal, draw(), attr) for name, pal, draw, attr in ruins_tiles_SPECS]   # draw the art first
    ntiles = len(ruins_tiles_SPECS) * 4
    append_tileset(ruins_tiles_TS, ruins_tiles_ORIG_TILES, ruins_tiles_ORIG_METATILES,
                   *plain_metatiles(specs, ruins_tiles_ORIG_TILES))
    print('tanoby_ruins tileset: %d tiles, %d metatiles (%s..%s new)' % (
        ruins_tiles_ORIG_TILES + ntiles, ruins_tiles_ORIG_METATILES + len(ruins_tiles_SPECS), hex(ruins_tiles_FIRST_METATILE), hex(ruins_tiles_FIRST_METATILE + len(ruins_tiles_SPECS) - 1)))


def gen_ruins_tiles(argv: Sequence[str] = ()) -> None:
    """Adds our own FireRed-style tiles for the Ruins of Alph interiors to the Tanoby Ruins
    tileset (data/tilesets/secondary/tanoby_ruins, used by the seven Tanoby chambers).

    Nothing existing is changed: the original 80 tiles and 94 metatiles stay as they are; new
    tiles and metatiles are appended and drawn only with the tileset's own palettes (7 stone,
    8 sandstone, 11 grey-gem door). Re-running regenerates everything after the original data.
    Pixels are drawn here or recoloured from Tanoby's own tiles (no Crystal graphics).

    Import METATILE (name -> metatile id) from here in the layout generators.
    """
    ruins_tiles_write()




# ---------------------------------------------------------------------------------------------
# gen_ruins_of_alph

# --- the outside ------------------------------------------------------------------------
OPLAN = (
    [T * 24] * 2 +                                              # 0-1   Route 36 gate x6-11 y0-6 (NORTH_GATE)
    [seg('TT', (G, 10), (P, 8), 'TTTT')] * 2 +                  # 2-3   Kabuto mound x14-18 y3-7
    [seg('TT', (G, 2), 'TT', (G, 4), 'TT', (P, 8), 'TTTT')] * 2 +   # 4-5
    [seg('TT', (G, 2), 'TT', (G, 2), (P, 12), 'TTTT')] * 2 +    # 6-7
    [seg('TT', (G, 6), (P, 14), 'TT')] * 6 +                    # 8-13  Inner mound x10-14 y9-13, lab x17-21 y8-11
    [seg('TT', (P, 20), 'TT')] * 6 +                            # 14-19 Ho-Oh mound x2-6 y13-17, cave (8,19)
    [seg('TT', (R, 2), (P, 18), 'TT')] * 6 +                    # 20-25 tall grass x2-3, gate x14-21 y17-22
    [seg('TT', (P, 20), 'TT')] * 4 +                            # 26-29 Omanyte mound x2-6 y25-29, cave (8,27)
    [seg('TT', (P, 12), (G, 2), (P, 6), 'TT')] * 2 +            # 30-31
    [seg('TT', (P, 10), 'TT', (G, 2), (P, 6), 'TT')] * 2 +      # 32-33 Aerodactyl mound x16-20 y28-32
    [T * 24] * 2                                                # 34-35
)
MOUNDS = {                       # Tanoby ruin mound 5x5, door at (x+2, y+4)
    'HoOh': (2, 13), 'Kabuto': (14, 3), 'Omanyte': (2, 25), 'Aerodactyl': (16, 28), 'Inner': (10, 9)}
CAVES = [(8, 19), (8, 27)]       # Union Cave B1F mouths
LAB = (17, 8)                    # Seven Island's building 5x4, door (18,11)
ruins_of_alph_GATE = (14, 17)                  # Route 8 gate, west entrance (14,20)
NORTH_GATE = (6, 0)              # Route 5's gate, its lower 7 rows: door (8,5) (9,5) to Route 36's gate
OSIGNS = [(14, 8), (14, 16), (20, 12)]   # mystery chamber, ruins, research center


def outside() -> list[list[int]]:
    rows = [list(r) for r in OPLAN]
    mp = Map([''.join(r) for r in rows], ground='sand')
    mp.build()
    tan = load('SevenIsland_TanobyRuins', 144)
    for x, y in MOUNDS.values():
        mp.stamp(tan, 42, 7, 5, 4, x, y)
        mp.stamp(tan, 43, 11, 3, 1, x + 1, y + 4)
    for x, y in CAVES:
        for i, t in enumerate((0x098, 0x099, 0x09A)):
            mp.m[y - 1][x - 1 + i] = t | SOLID
        for i, t in enumerate((0x0A8, 0x0A9, 0x0AA)):
            mp.m[y][x - 1 + i] = t | SOLID
        mp.m[y][x] = 0x0A9 | WALK
    mp.stamp(load('SevenIsland', 24), 10, 6, 5, 4, *LAB)
    gate_ew(mp, *ruins_of_alph_GATE)
    mp.stamp(load('Route5', 48), 22, 33, 6, 7, *NORTH_GATE)
    for x, y in OSIGNS:
        mp.m[y][x] = 0x002 | SOLID
    mp.check()
    return mp.m


# --- interiors --------------------------------------------------------------------------
COLOUR = {'Kabuto': 1, 'HoOh': 2, 'Aerodactyl': 3, 'Inner': 4, 'Omanyte': 5}   # Tanoby gem colours
FLOOR = 0x288 | WALK
MAT = 0x2C1 | WALK


def room(W: int, H: int, c: int, doors: Sequence[int] = (), mats: Sequence[int] = (),
         glyphs: bool = False) -> list[list[int]]:
    """Tanoby-style room. doors: x of gem door slots in the wall; mats: x of exit mats."""
    m = [[FLOOR] * W for _ in range(H)]
    for y in range(H):
        m[y][0], m[y][W - 1] = 0x2AC | SOLID, 0x2AF | SOLID
        m[y][1] = 0x290 | WALK
    m[0][0], m[0][W - 1] = 0x2C0 | SOLID, 0x28F | SOLID
    m[0][1], m[0][W - 2] = (0x290 + c) | SOLID, (0x298 + c) | SOLID
    m[1][1], m[1][W - 2] = 0x296 | SOLID, 0x297 | SOLID
    m[2][1], m[2][W - 2] = 0x29E | WALK, 0x29F | WALK
    for x in range(2, W - 2):
        m[0][x] = (0x280 + c) | SOLID
        m[1][x] = (ruins_tiles_METATILE['RUINS_GLYPH_WALL_%d' % ((x * 7 + c) % 4)] if glyphs else 0x287) | SOLID
        m[2][x] = 0x2DC | WALK
    for x in doors:
        m[0][x], m[1][x], m[2][x] = 0x286 | SOLID, (0x288 + c) | SOLID, 0x28E | WALK
        if x + 1 < W - 2:
            m[2][x + 1] = 0x2DD | WALK
    m[H - 1] = [0x2B5 | SOLID] * W
    m[H - 1][0], m[H - 1][1], m[H - 1][W - 1] = 0x2B4 | SOLID, 0x298 | SOLID, 0x2B7 | SOLID
    for x in mats:
        m[H - 2][x] = MAT
        m[H - 1][x] = 0x2B6 | SOLID
    return m


def chamber(name: str) -> list[list[int]]:
    m = room(12, 12, COLOUR[name], doors=(3, 6, 8), mats=(5, 6))
    m[3][5], m[3][6] = ruins_tiles_METATILE['RUINS_PANEL'] | SOLID, ruins_tiles_METATILE['RUINS_TABLET'] | SOLID
    m[3][3] = m[3][8] = ruins_tiles_METATILE['RUINS_STATUE'] | SOLID
    return m


def item_room(name: str) -> list[list[int]]:
    m = room(12, 12, COLOUR[name], doors=(5, 6), mats=(5, 6))
    m[1][5] = m[1][6] = ruins_tiles_METATILE['RUINS_DOOR_OPEN'] | WALK
    m[3][3] = m[3][8] = ruins_tiles_METATILE['RUINS_STATUE'] | SOLID
    return m


def word_room(name: str) -> list[list[int]]:
    m = room(22, 12, COLOUR[name], doors=(17,), mats=(9, 10), glyphs=True)
    m[1][17] = ruins_tiles_METATILE['RUINS_DOOR_OPEN'] | WALK
    for x in (4, 14):                                  # carved stone blocks along the hall
        for y in (5, 6):
            m[y][x] = m[y][x + 1] = ruins_tiles_METATILE['RUINS_GLYPH_WALL_%d' % ((x + y) % 4)] | SOLID
    return m


INNER_STAIRS = {'Kabuto': [(16, 4), (17, 4)], 'HoOh': [(4, 16), (5, 16)],
                'Omanyte': [(4, 22), (5, 22)], 'Aerodactyl': [(16, 25), (17, 25)]}
INNER_STATUES = ([(x, 4) for x in (3, 6, 9, 12)] + [(x, 9) for x in (3, 6, 9, 12, 15, 18)] +
                 [(3, 14), (18, 14)] + [(x, 19) for x in (3, 6, 9, 12, 15, 18)] +
                 [(x, 25) for x in (3, 6, 9, 12)])


def inner() -> list[list[int]]:
    m = room(22, 30, COLOUR['Inner'], doors=(4, 10, 11, 17), mats=(10, 11))
    for x, y in INNER_STATUES:
        m[y][x] = ruins_tiles_METATILE['RUINS_STATUE'] | SOLID
    for st in INNER_STAIRS.values():
        for x, y in st:
            m[y][x] = ruins_tiles_METATILE['RUINS_STAIRS'] | WALK
    return m


CHAMBERS = ('HoOh', 'Kabuto', 'Omanyte', 'Aerodactyl')


def ruins_layouts() -> dict[str, tuple[Callable[[], list[list[int]]], str, str]]:
    """layout name -> (builder, primary tileset, secondary tileset)"""
    layouts = {'RuinsOfAlph_Outside': (outside, 'gTileset_General', 'gTileset_SeviiIslands67')}
    for n in CHAMBERS:
        layouts['RuinsOfAlph_%sChamber' % n] = ((lambda n=n: chamber(n)), 'gTileset_Building', 'gTileset_TanobyRuins')
        layouts['RuinsOfAlph_%sItemRoom' % n] = ((lambda n=n: item_room(n)), 'gTileset_Building', 'gTileset_TanobyRuins')
        layouts['RuinsOfAlph_%sWordRoom' % n] = ((lambda n=n: word_room(n)), 'gTileset_Building', 'gTileset_TanobyRuins')
    layouts['RuinsOfAlph_InnerChamber'] = (inner, 'gTileset_Building', 'gTileset_TanobyRuins')
    return layouts


LAYOUTS = ruins_layouts()


def snake(name: str) -> str:
    import re
    return re.sub(r'(?<=[a-z])([A-Z])', r'_\1', name).upper()


def layout_id(name: str) -> str:
    return 'LAYOUT_' + snake(name)


def write_layouts() -> None:
    entries = []
    for name, (fn, pri, sec) in LAYOUTS.items():
        m = fn()
        # outside: the tree border; the chambers: Tanoby's dark rock
        out = write_layout_bins(name, m, TREE_BORDER if name == 'RuinsOfAlph_Outside'
                                else 'SevenIsland_TanobyRuins_MoneanChamber')
        entries.append(layout_entry(name, layout_id(name), m, pri, sec))
        print('wrote', out, len(m[0]), 'x', len(m))
    layouts_json_upsert(entries)


def gen_ruins_of_alph(argv: Sequence[str] = ()) -> None:
    """Generate the Ruins of Alph: the outside (General + SeviiIslands67 tilesets, Tanoby's
    ruin mounds on sand), and every interior on Building + TanobyRuins with our own tiles from
    tools/reclamation.py gen ruins_tiles (run that first). Crystal's plan and order of rooms, FireRed tiles.

    tools/reclamation.py gen ruins_of_alph            layouts (map.bin/border.bin) + layouts.json
    tools/reclamation.py gen ruins_of_alph --events   also (re)writes every Ruins map.json and map_groups.json

    Interiors (x0 / x(W-1) side walls, rows 0-1 wall, row 2 wall foot, last row the exit lip):
    chamber 12x12   wall door (6,1)  panel (5,3)  sign (6,3)  statues (3,3) (8,3)
                  collapsing floor (5,4) (6,4)  exit mats (5,10) (6,10)
    item room 12x12 doorways (5,1) (6,1) to the word room, exit mats (5,10) (6,10)
    word room 22x12 exit doorway (17,1) to the Inner Chamber, entry mats (9,10) (10,10)
    inner chamber 22x30  stairs up: Kabuto (16,4)(17,4) Ho-Oh (4,16)(5,16)
                       Omanyte (4,22)(5,22) Aerodactyl (16,25)(17,25), exit mats (10,28) (11,28)
    """
    write_layouts()
    if '--events' in argv:
        ruins_events_write()


# ---------------------------------------------------------------------------------------------
# ruins_of_alph_events

GROUP = 'gMapGroup_JohtoRoutes'
MAPSEC = 'MAPSEC_RUINS_OF_ALPH'
OUT_WARP = {'HoOh': 0, 'Kabuto': 1, 'Omanyte': 2, 'Aerodactyl': 3}     # outside warp id of each chamber door
INNER_WARP = {'HoOh': 2, 'Kabuto': 4, 'Omanyte': 6, 'Aerodactyl': 8}  # first inner-chamber stair warp
ITEMS = {
    'Kabuto': ('OranBerry', 'PechaBerry', 'HealPowder', 'EnergyPowder'),
    'Omanyte': ('LeppaBerry', 'MysticWater', 'Stardust', 'StarPiece'),
    'Aerodactyl': ('SitrusBerry', 'MoonStone', 'HealPowder', 'EnergyRoot'),
    'HoOh': ('SitrusBerry', 'LeppaBerry', 'RevivalHerb', 'Charcoal'),
}
ITEM_SPOTS = [(3, 6), (8, 6), (3, 8), (8, 8)]


def mid(name: str) -> str:
    return 'MAP_' + snake(name)


def warp(x: int, y: int, dest: str, wid: int, elev: int = 3) -> dict[str, int | str]:
    return {"x": x, "y": y, "elevation": elev, "dest_map": mid(dest), "dest_warp_id": str(wid)}


def obj(gfx: str, x: int, y: int, script: str, move: str = 'MOVEMENT_TYPE_FACE_DOWN', rx: int = 0, ry: int = 0,
        flag: str = '0', local: str | None = None,
        trainer: int | None = None) -> dict[str, int | str]:
    o = {}
    if local:
        o["local_id"] = local
    o.update({"type": "object", "graphics_id": gfx, "x": x, "y": y, "elevation": 3, "movement_type": move,
              "movement_range_x": rx, "movement_range_y": ry,
              "trainer_type": "TRAINER_TYPE_NORMAL" if trainer else "TRAINER_TYPE_NONE",
              "trainer_sight_or_berry_tree_id": str(trainer or 0), "script": script, "flag": flag})
    return o


def sign(x: int, y: int, script: str, facing: str = 'BG_EVENT_PLAYER_FACING_ANY') -> dict[str, int | str]:
    return {"type": "sign", "x": x, "y": y, "elevation": 0, "player_facing_dir": facing, "script": script}


def header(name: str, layout: str, music: str, mtype: str, **kw: object) -> dict[str, Json]:
    h = {"id": mid(name), "name": name, "layout": layout, "music": music, "region_map_section": MAPSEC,
         "requires_flash": False, "weather": "WEATHER_NONE", "map_type": mtype,
         "allow_cycling": False, "allow_escaping": mtype == 'MAP_TYPE_UNDERGROUND', "allow_running": True,
         "show_map_name": False, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
         "connections": None, "object_events": [], "warp_events": [], "coord_events": [], "bg_events": []}
    h.update(kw)
    return h


def maps() -> dict[str, dict[str, Json]]:
    M = {}
    # ---- outside -------------------------------------------------------------------------
    o = header('RuinsOfAlph_Outside', layout_id('RuinsOfAlph_Outside'), 'MUS_UNION_CAVE', 'MAP_TYPE_ROUTE',
               weather='WEATHER_SUNNY', allow_cycling=True, show_map_name=True)
    for n in ('HoOh', 'Kabuto', 'Omanyte', 'Aerodactyl', 'Inner'):
        x, y = MOUNDS[n]
        dest = 'RuinsOfAlph_InnerChamber' if n == 'Inner' else 'RuinsOfAlph_%sChamber' % n
        o['warp_events'].append(warp(x + 2, y + 4, dest, 0))
    o['warp_events'].append(warp(LAB[0] + 1, LAB[1] + 3, 'RuinsOfAlph_ResearchCenter', 0))
    o['warp_events'].append(warp(*CAVES[0], 'UnionCave_B1F', 2))
    o['warp_events'].append(warp(*CAVES[1], 'UnionCave_B1F', 3))
    o['warp_events'].append(warp(ruins_of_alph_GATE[0], ruins_of_alph_GATE[1] + 3, 'Route32_RuinsOfAlphGate', 1))
    for i in (2, 3):                                     # warps 9, 10; both arrive on the gate's one mat (its warp 2)
        o['warp_events'].append(warp(NORTH_GATE[0] + i, NORTH_GATE[1] + 5, 'Route36_RuinsOfAlphGate', 2))
    o['object_events'] = [
        obj('OBJ_EVENT_GFX_YOUNGSTER', 6, 20, 'RuinsOfAlph_Outside_EventScript_Nathan', trainer=3),
        obj('OBJ_EVENT_GFX_FISHER', 13, 17, 'RuinsOfAlph_Outside_EventScript_Fisher', 'MOVEMENT_TYPE_LOOK_AROUND'),
        obj('OBJ_EVENT_GFX_YOUNGSTER', 16, 11, 'RuinsOfAlph_Outside_EventScript_Youngster1',
            'MOVEMENT_TYPE_WANDER_AROUND', 1, 1),
        obj('OBJ_EVENT_GFX_YOUNGSTER', 15, 8, 'RuinsOfAlph_Outside_EventScript_Youngster2',
            'MOVEMENT_TYPE_FACE_UP', local='LOCALID_RUINS_OUTSIDE_YOUNGSTER2'),
    ]
    o['bg_events'] = [sign(*OSIGNS[0], 'RuinsOfAlph_Outside_EventScript_MysteryChamberSign'),
                      sign(*OSIGNS[1], 'RuinsOfAlph_Outside_EventScript_RuinsSign'),
                      sign(*OSIGNS[2], 'RuinsOfAlph_Outside_EventScript_ResearchCenterSign')]
    M['RuinsOfAlph_Outside'] = o
    # ---- gate ----------------------------------------------------------------------------
    g = header('Route32_RuinsOfAlphGate', 'LAYOUT_SAFFRON_CITY_EAST_WEST_ENTRANCE', 'MUS_ROUTE30',  # as Crystal
               'MAP_TYPE_INDOOR', region_map_section='MAPSEC_ROUTE_32')
    g['warp_events'] = ([warp(1, y, 'RuinsOfAlph_Outside', 8) for y in (4, 5, 6)] +
                        [warp(11, y, 'Route32', 2) for y in (4, 5, 6)])
    g['object_events'] = [
        obj('OBJ_EVENT_GFX_POLICEMAN', 6, 2, 'Route32_RuinsOfAlphGate_EventScript_Officer'),
        obj('OBJ_EVENT_GFX_FAT_MAN', 8, 5, 'Route32_RuinsOfAlphGate_EventScript_PokefanM',
            'MOVEMENT_TYPE_WALK_UP_AND_DOWN', 0, 1),
        obj('OBJ_EVENT_GFX_YOUNGSTER', 3, 6, 'Route32_RuinsOfAlphGate_EventScript_Youngster', 'MOVEMENT_TYPE_FACE_UP'),
    ]
    M['Route32_RuinsOfAlphGate'] = g
    # ---- research center -----------------------------------------------------------------
    r = header('RuinsOfAlph_ResearchCenter', 'LAYOUT_CINNABAR_ISLAND_POKEMON_LAB_RESEARCH_ROOM', 'MUS_UNION_CAVE',  # as Crystal
               'MAP_TYPE_INDOOR')
    r['warp_events'] = [warp(7, 9, 'RuinsOfAlph_Outside', 5)]
    r['object_events'] = [
        obj('OBJ_EVENT_GFX_SCIENTIST', 3, 2, 'RuinsOfAlph_ResearchCenter_EventScript_Scientist1',
            'MOVEMENT_TYPE_FACE_UP', local='LOCALID_RESEARCH_CENTER_SCIENTIST1'),
        obj('OBJ_EVENT_GFX_SCIENTIST', 6, 3, 'RuinsOfAlph_ResearchCenter_EventScript_Scientist2',
            'MOVEMENT_TYPE_WANDER_AROUND', 2, 1, local='LOCALID_RESEARCH_CENTER_SCIENTIST2'),
        obj('OBJ_EVENT_GFX_SCIENTIST', 12, 8, 'RuinsOfAlph_ResearchCenter_EventScript_Scientist3',
            'MOVEMENT_TYPE_FACE_UP', local='LOCALID_RESEARCH_CENTER_SCIENTIST3'),
    ]
    r['bg_events'] = [sign(3, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Computer', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(1, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Printer', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(9, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(10, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(12, 7, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(13, 7, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH')]
    M['RuinsOfAlph_ResearchCenter'] = r
    # ---- chambers, item rooms, word rooms --------------------------------------------------
    for n in CHAMBERS:
        ch, it, wr = ('RuinsOfAlph_%s%s' % (n, s) for s in ('Chamber', 'ItemRoom', 'WordRoom'))
        c = header(ch, layout_id(ch), 'MUS_UNION_CAVE', 'MAP_TYPE_UNDERGROUND')
        c['warp_events'] = [warp(5, 10, 'RuinsOfAlph_Outside', OUT_WARP[n]), warp(6, 10, 'RuinsOfAlph_Outside', OUT_WARP[n]),
                            warp(5, 4, 'RuinsOfAlph_InnerChamber', INNER_WARP[n]),
                            warp(6, 4, 'RuinsOfAlph_InnerChamber', INNER_WARP[n] + 1),
                            warp(6, 1, it, 0)]
        c['bg_events'] = [sign(3, 3, '%s_EventScript_AncientReplica' % ch), sign(8, 3, '%s_EventScript_AncientReplica' % ch),
                          sign(5, 3, '%s_EventScript_Puzzle' % ch, 'BG_EVENT_PLAYER_FACING_NORTH'),
                          sign(6, 3, '%s_EventScript_Description' % ch, 'BG_EVENT_PLAYER_FACING_NORTH'),
                          sign(6, 1, '%s_EventScript_Wall' % ch, 'BG_EVENT_PLAYER_FACING_NORTH')]
        if n == 'Kabuto':
            c['object_events'] = [
                obj('OBJ_EVENT_GFX_WOMAN_1', 8, 6, '%s_EventScript_Receptionist' % ch),
                obj('OBJ_EVENT_GFX_SCIENTIST', 5, 2, '%s_EventScript_Scientist' % ch, 'MOVEMENT_TYPE_FACE_UP',
                    local='LOCALID_KABUTO_CHAMBER_SCIENTIST')]
        M[ch] = c
        i = header(it, layout_id(it), 'MUS_UNION_CAVE', 'MAP_TYPE_UNDERGROUND')
        i['warp_events'] = [warp(5, 10, ch, 4), warp(6, 10, ch, 4), warp(5, 1, wr, 0), warp(6, 1, wr, 1)]
        i['bg_events'] = [sign(3, 3, '%s_EventScript_AncientReplica' % it), sign(8, 3, '%s_EventScript_AncientReplica' % it)]
        for (x, y), item in zip(ITEM_SPOTS, ITEMS[n]):
            flag = 'FLAG_ITEM_' + snake('RuinsOfAlph_%sItemRoom_%s' % (n, item)).replace('__', '_')
            i['object_events'].append(obj('OBJ_EVENT_GFX_ITEM_BALL', x, y,
                                          'RuinsOfAlph%sItemRoom%s_EventScript_Item' % (n, item), flag=flag))
        M[it] = i
        w = header(wr, layout_id(wr), 'MUS_UNION_CAVE', 'MAP_TYPE_UNDERGROUND')
        w['warp_events'] = [warp(9, 10, it, 2), warp(10, 10, it, 3), warp(17, 1, 'RuinsOfAlph_InnerChamber', INNER_WARP[n])]
        M[wr] = w
    # ---- inner chamber -------------------------------------------------------------------
    ic = header('RuinsOfAlph_InnerChamber', layout_id('RuinsOfAlph_InnerChamber'), 'MUS_UNION_CAVE',
                'MAP_TYPE_UNDERGROUND')
    ic['warp_events'] = [warp(10, 28, 'RuinsOfAlph_Outside', 4), warp(11, 28, 'RuinsOfAlph_Outside', 4)]
    for n in ('HoOh', 'Kabuto', 'Omanyte', 'Aerodactyl'):
        for k, (x, y) in enumerate(INNER_STAIRS[n]):
            ic['warp_events'].append(warp(x, y, 'RuinsOfAlph_%sChamber' % n, 2 + k))
    ic['bg_events'] = [sign(x, y, 'RuinsOfAlph_InnerChamber_EventScript_Statue') for x, y in INNER_STATUES]
    ic['object_events'] = [
        obj('OBJ_EVENT_GFX_FISHER', 4, 8, 'RuinsOfAlph_InnerChamber_EventScript_Fisher', 'MOVEMENT_TYPE_LOOK_AROUND'),
        obj('OBJ_EVENT_GFX_WOMAN_1', 15, 14, 'RuinsOfAlph_InnerChamber_EventScript_Teacher', 'MOVEMENT_TYPE_WANDER_AROUND', 1, 1),
        obj('OBJ_EVENT_GFX_OLD_MAN_1', 12, 20, 'RuinsOfAlph_InnerChamber_EventScript_Gramps', 'MOVEMENT_TYPE_FACE_UP'),
    ]
    M['RuinsOfAlph_InnerChamber'] = ic
    return M


ORDER = (['Route32_RuinsOfAlphGate', 'RuinsOfAlph_Outside', 'RuinsOfAlph_ResearchCenter', 'RuinsOfAlph_InnerChamber'] +
         ['RuinsOfAlph_%s%s' % (n, s) for s in ('Chamber', 'ItemRoom', 'WordRoom') for n in CHAMBERS])


def ruins_events_write() -> None:
    M = maps()
    for name in ORDER:
        d = os.path.join(GAME, 'data/maps', name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'map.json'), 'w') as fh:
            json.dump(M[name], fh, indent=2)
            fh.write('\n')
    p = os.path.join(GAME, 'data/maps/map_groups.json')
    mg = json.load(open(p))
    for name in ORDER:
        if name not in mg[GROUP]:
            mg[GROUP].append(name)
    with open(p, 'w') as fh:
        json.dump(mg, fh, indent=2)
        fh.write('\n')
    print('wrote %d map.json files' % len(ORDER))


# ---------------------------------------------------------------------------------------------
# gen_unown_puzzle_art

UNOWN_PUZZLE_GFX = game('graphics', 'unown_puzzle')
N, SS = 96, 4

PALETTE = [
    (255, 0, 255),    # 0 backdrop / transparent (unused by the art)
    (48, 34, 28),     # 1 deepest shadow
    (82, 60, 46),     # 2 recess dark
    (108, 82, 60),    # 3 recess
    (132, 102, 74),   # 4 recess light
    (160, 128, 92),   # 5 stone shade
    (190, 158, 114),  # 6 stone
    (214, 186, 140),  # 7 stone light
    (238, 218, 176),  # 8 highlight
] + [(0, 0, 0)] * 7


class Canvas:
    def __init__(self) -> None:
        from PIL import Image, ImageDraw
        self.im = Image.new('L', (N * SS, N * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts: Iterable[tuple[float, float]], v: int = 255) -> None:
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=v)

    def ell(self, cx: float, cy: float, rx: float, ry: float, rot: float = 0, v: int = 255) -> None:
        a = math.radians(rot)
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            x, y = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        self.poly(pts, v)

    def line(self, pts: Iterable[tuple[float, float]], w: float = 1.0, v: int = 255) -> None:
        """Polyline with round joints; w in output pixels."""
        r = w * SS / 2
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=v, width=max(1, int(round(w * SS))))
        for x, y in p:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=v)

    def petal(self, x: float, y: float, ang: float, length: float, width: float, v: int = 255) -> None:
        """Feather shape from (x, y) pointing along ang (degrees, 0 = right)."""
        a = math.radians(ang)
        cx, cy = x + math.cos(a) * length / 2, y + math.sin(a) * length / 2
        self.ell(cx, cy, length / 2, width / 2, ang, v)

    def arc(self, cx: float, cy: float, r: float, a0: float, a1: float, w: float = 1.0, v: int = 255,
            ry: float | None = None) -> None:
        ry = r if ry is None else ry
        n = max(8, int(abs(a1 - a0) / 6))
        self.line([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                    cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w, v)

    def frame(self) -> None:
        # thin raised border all round with a carved groove inside it
        d, s = self.d, SS
        e = N * s
        d.rectangle((0, 0, e, 4 * s - 1), fill=255); d.rectangle((0, e - 4 * s, e, e), fill=255)
        d.rectangle((0, 0, 4 * s - 1, e), fill=255); d.rectangle((e - 4 * s, 0, e, e), fill=255)
        g0, g1 = int(1.5 * s), int(2.5 * s)
        for k in range(g0, g1):
            d.rectangle((k, k, e - 1 - k, e - 1 - k), outline=0)

    def mask(self) -> list[list[bool]]:
        from PIL import Image
        small = self.im.resize((N, N), Image.BOX)
        return [[small.getpixel((x, y)) >= 128 for x in range(N)] for y in range(N)]


def shade(m: list[list[bool]], seed: str) -> list[list[int]]:
    rnd = random.Random(seed)
    g = lambda x, y: m[min(max(y, 0), N - 1)][min(max(x, 0), N - 1)]
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            up, left, down, right = g(x, y - 1), g(x - 1, y), g(x, y + 1), g(x + 1, y)
            n = rnd.random()
            if m[y][x]:
                lit = (not up) + (not left)
                dark = (not down) + (not right)
                if lit and not dark:
                    c = 8
                elif dark and not lit:
                    c = 5
                elif lit and dark:
                    c = 7
                else:
                    c = 7 if n < 0.10 else 5 if n > 0.93 else 6
            else:
                shadow = up + left + g(x - 1, y - 1)
                far = down + right
                if shadow >= 2:
                    c = 1
                elif shadow == 1:
                    c = 2
                elif far:
                    c = 4
                else:
                    c = 2 if n < 0.12 else 4 if n > 0.92 else 3
            out[y][x] = c
    return out


# ------------------------------------------------------------------ pictures
def kabuto() -> list[list[bool]]:
    c = Canvas()
    # shell seen from above: a thick rim around a hollow
    c.ell(48, 49, 42, 41)
    c.ell(48, 51, 33, 31, v=0)
    # notch and mouth parts at the bottom of the shell
    c.poly([(40, 96), (44, 80), (52, 80), (56, 96)], v=0)
    c.ell(48, 83, 5, 3)
    # ridges carved across the rim
    for a in range(200, 345, 24):
        r = math.radians(a)
        c.line([(48 + 34 * math.cos(r), 51 + 32 * math.sin(r)), (48 + 41 * math.cos(r), 49 + 40 * math.sin(r))], 1.2, 0)
    for a in (20, 50, 130, 160):
        r = math.radians(a)
        c.line([(48 + 34 * math.cos(r), 51 + 32 * math.sin(r)), (48 + 41 * math.cos(r), 49 + 40 * math.sin(r))], 1.2, 0)
    # eyes
    for x in (33, 63):
        c.ell(x, 35, 7, 7)
        c.ell(x, 35, 2.4, 2.4, v=0)
    # legs: two pairs of curved claws
    for sx in (-1, 1):
        c.ell(48 + sx * 17, 54, 11, 5.5, sx * 20)
        c.ell(48 + sx * 15, 70, 11, 5.5, -sx * 25)
        c.line([(48 + sx * 9, 52), (48 + sx * 24, 57)], 1.0, 0)
        c.line([(48 + sx * 8, 72), (48 + sx * 22, 67)], 1.0, 0)
    # spine between the legs
    c.line([(48, 44), (48, 76)], 2.2)
    for y in (50, 58, 66):
        c.line([(46, y), (50, y)], 1.0, 0)
    # corner studs so the corner pieces differ
    for x, y, r in ((10, 10, 3), (86, 10, 3), (9, 87, 2.5), (87, 87, 2.5)):
        c.ell(x, y, r, r)
    c.line([(14, 6), (6, 14)], 1.0); c.line([(82, 6), (90, 14)], 1.0)
    c.frame()
    return c.mask()


def omanyte() -> list[list[bool]]:
    c = Canvas()
    # water: wavy bands behind everything
    for i, y0 in enumerate((9, 21, 33, 60, 74, 87)):
        pts = [(x, y0 + 2.2 * math.sin((x + i * 7) / 5.0)) for x in range(0, 97, 2)]
        c.line(pts, 3.0)
    # tentacles reaching down and to the left
    for pts in ([(30, 62), (20, 70), (12, 68), (7, 74)],
                [(32, 66), (24, 78), (14, 80), (9, 88)],
                [(36, 68), (32, 80), (36, 88), (30, 92)],
                [(42, 70), (44, 80), (52, 84), (50, 91)],
                [(48, 68), (56, 76), (66, 78), (70, 86)]):
        c.line(pts, 6.5, 0)
        c.line(pts, 4.0)
    # shell
    c.ell(56, 42, 35, 33, v=0)
    c.ell(56, 42, 33, 31)
    # spiral groove
    pts = []
    for i in range(0, 200):
        t = i / 199 * 4.6 * math.pi
        r = 2 + 27 * (t / (4.6 * math.pi)) ** 0.85
        pts.append((60 + r * math.cos(t + 2.2), 46 + r * 0.94 * math.sin(t + 2.2)))
    c.line(pts, 1.4, 0)
    # chamber lines from the spiral out to the rim
    for a in range(-150, 75, 28):
        r = math.radians(a)
        c.line([(60 + 16 * math.cos(r), 46 + 15 * math.sin(r)), (56 + 33 * math.cos(r), 42 + 31 * math.sin(r))], 1.2, 0)
    # head and eye poking out at the lower left
    c.ell(26, 58, 13, 12, v=0)
    c.ell(26, 58, 11, 10)
    c.ell(23, 57, 5, 5, v=0)
    c.ell(23, 57, 2.6, 2.6)
    c.frame()
    return c.mask()


def aerodactyl() -> list[list[bool]]:
    c = Canvas()
    # wing: membrane fanning up and to the right from the shoulder
    wing = [(50, 42), (58, 22), (66, 8), (90, 7), (89, 26), (84, 34), (86, 46), (78, 44), (74, 54), (66, 50), (60, 58)]
    c.poly(wing)
    for tip in ((90, 8), (86, 44), (74, 52)):
        c.line([(60, 24), tip], 1.3, 0)
    c.line([(52, 40), (60, 22), (67, 9)], 1.3, 0)
    # tail: sweeps right, under the body and back up on the left to a barb
    tail = [(56, 66), (70, 64), (81, 67), (85, 75), (79, 83), (58, 85), (36, 85), (19, 80), (11, 70)]
    c.line(tail, 6.5)
    c.poly([(11, 56), (3, 70), (20, 71)])
    # body and neck
    c.ell(51, 57, 11, 15, 12)
    c.line([(46, 46), (40, 34), (36, 26)], 9)
    # legs
    c.line([(46, 68), (38, 74), (34, 80)], 4.5)
    c.line([(34, 80), (28, 80)], 2.5); c.line([(34, 80), (33, 85)], 2.5)
    c.line([(57, 70), (60, 78), (66, 80)], 4.5)
    # small far wing / arm with claws on the left
    c.line([(44, 44), (30, 46), (22, 42)], 4)
    c.line([(22, 42), (16, 40)], 2); c.line([(22, 42), (18, 47)], 2)
    # head: long skull, open jaws pointing left
    c.poly([(42, 30), (44, 16), (36, 8), (24, 7), (8, 14), (7, 19), (24, 21), (30, 24)])
    c.poly([(40, 30), (30, 27), (12, 30), (10, 35), (28, 37), (38, 36)])
    c.poly([(36, 8), (46, 5), (44, 14)])                      # crest
    for x in range(10, 26, 5):                                 # teeth
        c.poly([(x, 18.5), (x + 2, 25), (x + 4, 19.5)])
        c.poly([(x + 2, 31), (x + 4, 26), (x + 6, 31)])
    c.ell(30, 13.5, 3.2, 2.6, v=0)
    c.ell(30, 13.5, 1.2, 1.2)
    # body detail
    c.arc(50, 56, 7, 20, 150, 1.0, 0, ry=9)
    c.arc(50, 60, 7, 20, 150, 1.0, 0, ry=9)
    # wind streaks to fill the empty stone
    c.line([(8, 46), (14, 50)], 1.6); c.line([(8, 54), (5, 60)], 1.6)
    c.line([(66, 62), (72, 58)], 1.6); c.line([(88, 56), (91, 62)], 1.6)
    c.line([(44, 76), (52, 76)], 1.6); c.line([(68, 73), (74, 75)], 1.6)
    c.frame()
    return c.mask()


def ho_oh() -> list[list[bool]]:
    c = Canvas()
    # sun disc rays behind the head
    for a in range(-150, -20, 20):
        r = math.radians(a)
        c.line([(48 + 15 * math.cos(r), 30 + 15 * math.sin(r)), (48 + 24 * math.cos(r), 30 + 24 * math.sin(r))], 1.6)
    # wings: fans of feathers either side
    for sx in (-1, 1):
        for i, (ang, ln, w) in enumerate(((-78, 34, 9), (-55, 38, 9.5), (-32, 37, 10), (-9, 33, 10), (14, 33, 9.5), (37, 31, 9))):
            a = ang if sx == 1 else 180 - ang
            x, y = 48 + sx * 9, 50
            c.petal(x, y, a, ln + 2, w + 2.4, v=0)
            c.petal(x, y, a, ln, w)
            r = math.radians(a)
            c.line([(x + 10 * math.cos(r), y + 10 * math.sin(r)), (x + (ln - 5) * math.cos(r), y + (ln - 5) * math.sin(r))], 1.0, 0)
    # tail feathers
    for ang, ln in ((60, 30), (75, 34), (90, 36), (105, 34), (120, 30)):
        c.petal(48, 62, ang, ln + 2, 9.4, v=0)
        c.petal(48, 62, ang, ln, 7)
        r = math.radians(ang)
        c.ell(48 + (ln - 5) * math.cos(r), 62 + (ln - 5) * math.sin(r), 1.6, 1.6, v=0)
    # body
    c.ell(48, 54, 12, 18, v=0)
    c.ell(48, 54, 10, 16)
    for y in (52, 58, 64):
        c.arc(48, y, 6, 20, 160, 1.0, 0, ry=4)
    # legs
    for sx in (-1, 1):
        c.line([(48 + sx * 5, 68), (48 + sx * 7, 76)], 2.4)
        c.line([(48 + sx * 4, 77), (48 + sx * 10, 77)], 1.6)
    # head with crest and beak
    for ang in (-115, -90, -65):
        c.petal(48, 30, ang, 15, 6.4, v=0)
        c.petal(48, 30, ang, 14, 4.4)
    c.ell(48, 33, 9.5, 9.5, v=0)
    c.ell(48, 33, 8, 8)
    c.poly([(40, 33), (31, 37), (41, 39)], v=0)
    c.poly([(41, 34), (33, 37), (42, 38)])
    c.ell(50, 31, 2.4, 2.0, v=0)
    c.line([(44, 40), (52, 40)], 1.0, 0)
    # corner studs
    for x, y in ((9, 9), (87, 9), (9, 87), (87, 87)):
        c.ell(x, y, 2.6, 2.6)
    c.frame()
    return c.mask()


unown_puzzle_art_PICTURES = (('kabuto', kabuto), ('omanyte', omanyte), ('aerodactyl', aerodactyl), ('ho_oh', ho_oh))


def to_image(px: list[list[int]]) -> Image.Image:
    from PIL import Image
    im = Image.new('P', (N, N), 0)
    flat = [v for c in PALETTE for v in c]
    im.putpalette(flat + [0] * (768 - len(flat)))
    im.putdata([p for row in px for p in row])
    return im


def piece_report(name: str, m: list[list[bool]], px: list[list[int]]) -> int:
    """Per 24x24 piece: count of raised/recessed boundaries; low = featureless."""
    worst = None
    for py in range(4):
        row = []
        for qx in range(4):
            e = 0
            for y in range(py * 24 + 1, py * 24 + 23):
                for x in range(qx * 24 + 1, qx * 24 + 23):
                    e += (m[y][x] != m[y][x + 1]) + (m[y][x] != m[y + 1][x])
            row.append(e)
            worst = e if worst is None else min(worst, e)
        print('  ', name, 'piece row', py, row)
    return worst


def gen_unown_puzzle_art(argv: Sequence[str] = ()) -> None:
    """Generate the Ruins of Alph sliding-puzzle tablets (Kabuto, Omanyte,
    Aerodactyl, Ho-Oh): 96x96, 4bpp indexed, one shared palette.

    Each picture is drawn from geometric shapes into a raised/recessed mask at 4x
    and then shaded as a stone relief (lit from the top left). Nothing is traced
    from another game's graphics.
    """
    from PIL import Image
    os.makedirs(UNOWN_PUZZLE_GFX, exist_ok=True)
    with open(os.path.join(UNOWN_PUZZLE_GFX, 'tablets.pal'), 'w', newline='') as f:
        f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in PALETTE))
    S = 5
    allim = Image.new('RGB', (4 * (N * S + 10) + 10, N * S + 20), (30, 30, 30))
    for i, (name, fn) in enumerate(unown_puzzle_art_PICTURES):
        m = fn()
        px = shade(m, name)
        im = to_image(px)
        im.save(os.path.join(UNOWN_PUZZLE_GFX, name + '.png'), bits=4)
        print(name, 'colours used', sorted({p for r in px for p in r}), 'min piece detail', piece_report(name, m, px))
        rgb = im.convert('RGB')
        allim.paste(rgb.resize((N * S, N * S), Image.NEAREST), (10 + i * (N * S + 10), 10))
        if name == 'kabuto':
            P = 6
            pieces = Image.new('RGB', (4 * 24 * P + 5 * 12, 4 * 24 * P + 5 * 12), (30, 30, 30))
            for py in range(4):
                for qx in range(4):
                    t = rgb.crop((qx * 24, py * 24, qx * 24 + 24, py * 24 + 24)).resize((24 * P, 24 * P), Image.NEAREST)
                    pieces.paste(t, (12 + qx * (24 * P + 12), 12 + py * (24 * P + 12)))
            pieces.save(render_path('UnownPuzzle_pieces_kabuto.png'))
    allim.save(render_path('UnownPuzzle_all.png'))


# ---------------------------------------------------------------------------------------------
# gen_unown_puzzle_ui

unown_puzzle_ui_PICTURES = ('kabuto', 'omanyte', 'aerodactyl', 'ho_oh')

unown_puzzle_ui_PAL = [
    (24, 24, 32),     # 0  backdrop (transparent on the cursor sprite)
    (248, 248, 248),  # 1  white: plate fill
    (88, 88, 96),     # 2  text
    (208, 208, 200),  # 3  text shadow
    (56, 64, 72),     # 4  wall mortar
    (80, 88, 96),     # 5  wall brick
    (104, 112, 120),  # 6  wall brick highlight
    (144, 152, 160),  # 7  frame light
    (32, 32, 40),     # 8  outline
    (120, 104, 80),   # 9  ring slot stone
    (160, 144, 112),  # 10 ring slot highlight
    (88, 72, 56),     # 11 ring slot shadow
    (24, 16, 16),     # 12 picture slot, deepest
    (56, 40, 32),     # 13 picture slot
    (248, 208, 80),   # 14 cursor gold
    (176, 112, 32),   # 15 cursor gold shadow
]

T_WALL = 1          # 4 tiles, 2x2 repeat: index = T_WALL + (y & 1) * 2 + (x & 1)
T_FRAME = 5         # 8 tiles: TL, T, TR, L, R, BL, B, BR
T_RING = 13         # 9 tiles, 3x3 square
T_VOID = 22         # 9 tiles, 3x3 square
T_PLATE = 31        # 9 tiles: TL, T, TR, L, M, R, BL, B, BR
NUM_TILES = 40


def unown_puzzle_ui_blank(w: int, h: int, c: int = 0) -> list[list[int]]:
    return [[c] * w for _ in range(h)]


def wall_block() -> list[list[int]]:
    """16x16 brick pattern."""
    g = unown_puzzle_ui_blank(16, 16, 5)
    for y in range(16):
        for x in range(16):
            row = y // 8
            off = 0 if row == 0 else 8
            if y % 8 == 7 or (x + off) % 16 == 15:
                g[y][x] = 4
            elif y % 8 == 0 or (x + off) % 16 == 0:
                g[y][x] = 6
    # a few speckles
    for (x, y) in ((4, 3), (11, 5), (3, 12), (13, 10), (7, 2), (9, 13)):
        g[y][x] = 4
    return g


def frame_block() -> list[list[int]]:
    """24x24 picture of a framed box; its corners/edges become frame tiles."""
    n = 24
    g = unown_puzzle_ui_blank(n, n, 0)
    bands = [8, 7, 7, 6, 5, 4, 8]  # outer->inner, 7 px; px 7 stays inside
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            if d < len(bands):
                c = bands[d]
                # light from the top-left: darken bottom/right bevel
                if c == 7 and (x > n - 8 or y > n - 8) and d == min(n - 1 - x, n - 1 - y):
                    c = 6
                g[y][x] = c
    return g


def ring_block() -> list[list[int]]:
    g = unown_puzzle_ui_blank(24, 24, 9)
    for y in range(24):
        for x in range(24):
            if x == 0 or y == 0 or x == 23 or y == 23:
                g[y][x] = 8
            elif x == 1 or y == 1:
                g[y][x] = 10
            elif x == 22 or y == 22:
                g[y][x] = 11
    for (x, y) in ((6, 5), (15, 8), (9, 16), (18, 18), (4, 13), (13, 3)):
        g[y][x] = 11
    for (x, y) in ((7, 5), (16, 8), (10, 16)):
        g[y][x] = 10
    return g


def void_block() -> list[list[int]]:
    g = unown_puzzle_ui_blank(24, 24, 13)
    for y in range(24):
        for x in range(24):
            if x <= 1 or y <= 1:
                g[y][x] = 12
            elif x == 23 or y == 23:
                g[y][x] = 11
    # faint engraved centre mark so the 4x4 target area reads as a grid
    for i in range(10, 14):
        g[11][i] = 12
        g[i][11] = 12
    return g


def plate_block() -> list[list[int]]:
    g = unown_puzzle_ui_blank(24, 24, 1)
    for y in range(24):
        for x in range(24):
            d = min(x, y, 23 - x, 23 - y)
            if d == 0:
                g[y][x] = 8
            elif d == 1:
                g[y][x] = 7
            elif d == 2:
                g[y][x] = 3
    return g


def tiles_from(block: list[list[int]], w_tiles: int, h_tiles: int) -> list[list[list[int]]]:
    out = []
    for ty in range(h_tiles):
        for tx in range(w_tiles):
            out.append([row[tx * 8:tx * 8 + 8] for row in block[ty * 8:ty * 8 + 8]])
    return out


def build_tiles() -> list[list[list[int]]]:
    tiles = [unown_puzzle_ui_blank(8, 8, 0)]
    tiles += tiles_from(wall_block(), 2, 2)
    f = tiles_from(frame_block(), 3, 3)
    tiles += [f[0], f[1], f[2], f[3], f[5], f[6], f[7], f[8]]
    tiles += tiles_from(ring_block(), 3, 3)
    tiles += tiles_from(void_block(), 3, 3)
    tiles += tiles_from(plate_block(), 3, 3)
    assert len(tiles) == NUM_TILES, len(tiles)
    return tiles


def cursor_sprite() -> list[list[int]]:
    g = unown_puzzle_ui_blank(32, 32, 0)
    arm = 9
    for y in range(32):
        for x in range(32):
            cx = min(x, 31 - x)
            cy = min(y, 31 - y)
            if cx < arm and cy < arm and (cx < 4 or cy < 4):
                # 4px-thick L: outline, gold, gold, shadow
                d = min(cx, cy)
                g[y][x] = 8 if (d == 0 or d == 3 or cx == arm - 1 or cy == arm - 1) else 14
    # shadow on the inner edge of the gold
    for y in range(32):
        for x in range(32):
            if g[y][x] == 14:
                cx = min(x, 31 - x)
                cy = min(y, 31 - y)
                if min(cx, cy) == 2:
                    g[y][x] = 15
    return g


def flat_pal(pal: list[tuple[int, int, int]]) -> list[int]:
    out = []
    for c in pal:
        out += list(c)
    return out + [0] * (768 - len(out))


def save_indexed(grid: list[list[int]], path: str, pal: list[tuple[int, int, int]]) -> Image.Image:
    from PIL import Image
    h, w = len(grid), len(grid[0])
    im = Image.new('P', (w, h), 0)
    im.putpalette(flat_pal(pal))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), grid[y][x])
    im.save(path, bits=4)
    return im


DIGITS = {
    '0': ["111", "101", "101", "101", "111"],
    '1': ["010", "110", "010", "010", "111"],
    '2': ["111", "001", "111", "100", "111"],
    '3': ["111", "001", "111", "001", "111"],
    '4': ["101", "101", "111", "001", "001"],
    '5': ["111", "100", "111", "001", "111"],
    '6': ["111", "100", "111", "101", "111"],
    '7': ["111", "001", "010", "010", "010"],
    '8': ["111", "101", "111", "101", "111"],
    '9': ["111", "101", "111", "001", "111"],
}


def placeholder(name: str) -> None:
    pal = [(255, 0, 255), (48, 34, 28), (132, 102, 74), (214, 186, 140)] + [(0, 0, 0)] * 12
    g = unown_puzzle_ui_blank(96, 96, 2)
    for p in range(16):
        ox, oy = (p % 4) * 24, (p // 4) * 24
        for y in range(24):
            for x in range(24):
                if x == 0 or y == 0 or x == 23 or y == 23:
                    g[oy + y][ox + x] = 1
        s = str(p + 1)
        tx = ox + 12 - (len(s) * 8 - 2) // 2
        for i, ch in enumerate(s):
            for yy, row in enumerate(DIGITS[ch]):
                for xx, bit in enumerate(row):
                    if bit == '1':
                        for dy in range(2):
                            for dx in range(2):
                                g[oy + 7 + yy * 2 + dy][tx + i * 8 + xx * 2 + dx] = 3
    save_indexed(g, os.path.join(UNOWN_PUZZLE_GFX, name + '.png'), pal)


def mockup(tiles: list[list[list[int]]], cursor: list[list[int]]) -> None:
    """Full 240x160 screen as the game lays it out (see UnownPuzzle_DrawBoard)."""
    from PIL import Image
    scr = Image.new('RGB', (240, 160), unown_puzzle_ui_PAL[0])
    pic_path = os.path.join(UNOWN_PUZZLE_GFX, 'kabuto.png')
    pic = Image.open(pic_path).convert('RGB')  # written by `gen unown_puzzle_art`, committed

    def put_tile(t: int, tx: int, ty: int) -> None:
        for y in range(8):
            for x in range(8):
                scr.putpixel((tx * 8 + x, ty * 8 + y), unown_puzzle_ui_PAL[tiles[t][y][x]])

    for ty in range(20):
        for tx in range(30):
            put_tile(T_WALL + (ty & 1) * 2 + (tx & 1), tx, ty)
    # frame
    for tx in range(6, 24):
        put_tile(T_FRAME + 1, tx, 0)
        put_tile(T_FRAME + 6, tx, 19)
    for ty in range(1, 19):
        put_tile(T_FRAME + 3, 5, ty)
        put_tile(T_FRAME + 4, 24, ty)
    put_tile(T_FRAME + 0, 5, 0)
    put_tile(T_FRAME + 2, 24, 0)
    put_tile(T_FRAME + 5, 5, 19)
    put_tile(T_FRAME + 7, 24, 19)
    start = [0, 1, 2, 3, 4, 5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35]
    for sq in range(36):
        r, c = divmod(sq, 6)
        bx, by = 6 + c * 3, 1 + r * 3
        if r == 5 and 1 <= c <= 4:
            continue
        base = T_VOID if (1 <= r <= 4 and 1 <= c <= 4) else T_RING
        for y in range(3):
            for x in range(3):
                put_tile(base + y * 3 + x, bx + x, by + y)
        if sq in start and sq != 0:
            p = (start.index(sq) * 7) % 16
            piece = pic.crop(((p % 4) * 24, (p // 4) * 24, (p % 4) * 24 + 24, (p // 4) * 24 + 24))
            scr.paste(piece, (bx * 8, by * 8))
    # plate across the bottom-middle squares
    for ty in range(3):
        for tx in range(12):
            col = 0 if tx == 0 else (2 if tx == 11 else 1)
            put_tile(T_PLATE + ty * 3 + col, 9 + tx, 16 + ty)
    # held piece + cursor on square 0 (top-left)
    scr.paste(pic.crop((0, 0, 24, 24)), (48 - 3, 8 - 3))
    for y in range(32):
        for x in range(32):
            if cursor[y][x]:
                scr.putpixel((48 - 4 + x, 8 - 4 + y), unown_puzzle_ui_PAL[cursor[y][x]])
    scr.resize((720, 480), Image.NEAREST).save(render_path('UnownPuzzle_mockup.png'))


def gen_unown_puzzle_ui(argv: Sequence[str] = ()) -> None:
    """Generate the Unown puzzle screen's frame, slots, hint plate and cursor.

    Writes, under game/graphics/unown_puzzle/:
    ui.png      BG tileset (8 tiles wide), 4bpp, its palette is the UI palette
    cursor.png  32x32 cursor sprite (corner brackets), same palette

    The tile order below must match the UI_TILE_* defines in src/unown_puzzle.c.

    With --placeholders it also writes numbered-grid placeholder pictures
    (kabuto/omanyte/aerodactyl/ho_oh.png, 96x96) but only where no picture exists
    yet, so it never overwrites the real art.

    A mock-up of the whole screen is written to renders/UnownPuzzle_mockup.png.
    """
    os.makedirs(UNOWN_PUZZLE_GFX, exist_ok=True)
    tiles = build_tiles()
    sheet = unown_puzzle_ui_blank(64, (NUM_TILES // 8) * 8, 0)
    for i, t in enumerate(tiles):
        ox, oy = (i % 8) * 8, (i // 8) * 8
        for y in range(8):
            for x in range(8):
                sheet[oy + y][ox + x] = t[y][x]
    save_indexed(sheet, os.path.join(UNOWN_PUZZLE_GFX, 'ui.png'), unown_puzzle_ui_PAL)
    cur = cursor_sprite()
    save_indexed(cur, os.path.join(UNOWN_PUZZLE_GFX, 'cursor.png'), unown_puzzle_ui_PAL)

    if '--placeholders' in argv:
        for n in unown_puzzle_ui_PICTURES:
            path = os.path.join(UNOWN_PUZZLE_GFX, n + '.png')
            if not os.path.exists(path):
                placeholder(n)
                print('placeholder written:', path)
    mockup(tiles, cur)
