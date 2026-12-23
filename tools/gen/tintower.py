"""The Tin Tower above its ground floor: 2F to 9F and the roof, and the RAINBOW WING's icon."""
import json, os, re, struct
from collections.abc import Sequence
from gen.common import (SOLID, WALK, layout_entry, layouts_json_upsert, write_layout_bins,
                        tower_tiles_METATILE as T)
from gen.route27 import add_to_group, warp
from gen.route45 import item, obj
from reclamation import CRYSTAL, GAME, crystal_collision, game, read

# ---------------------------------------------------------------------------------------------
# gen_tin_tower_tiles

# Our metatiles after Clair's Gym's in the Pewter Gym tileset. Crystal's floor has gaps the player
# hops one way: there the cell you stand on is the ledge; FireRed flags the cell you hop over. So a
# gap is a cell of darkness with the jump behaviour, the board you spring from showing at its near edge.
ORIG_TILES, ORIG_METATILES = 320, 127
NAMES = ('GAP_EAST', 'GAP_WEST', 'GAP_SOUTH', 'PANEL', 'ROOF_WEST', 'ROOF_EAST', 'RIDGE')
M = {name: 0x280 + ORIG_METATILES + i for i, name in enumerate(NAMES)}
PAL_TOWER, PAL_ROOF = 10, 11        # the tower's browns; Whitney's Gym's, with its greys and blues
LAYER_COVERED = 0x20000000
MB = {'GAP_EAST': 0x38, 'GAP_WEST': 0x39, 'GAP_SOUTH': 0x3B, 'PANEL': LAYER_COVERED | 0x67}   # MB_JUMP_*, MB_REGULAR_WARP


def tile_pixels() -> dict[str, list[list[int]]]:
    """16x16 colour indices per metatile."""
    def brick(x: int, y: int) -> int:                       # TOWER_VOID's dark bricks
        return 10 if y % 4 == 3 or (x + (y // 4 % 2) * 4) % 8 == 7 else 11
    board = [9, 14, 14, 8, 7, 1, 10, 10]                    # the springboard, from the near edge out
    east = [[board[x] if x < 8 else brick(x, y) for x in range(16)] for y in range(16)]
    roof = []                                               # rows of tin tiles
    for y in range(16):
        r = y // 8
        roof.append([15 if y % 8 == 7 or (x + 4 * r) % 8 == 0 else 14 if y % 8 < 2 else 13 for x in range(16)])
    shade = {13: 15, 14: 13, 15: 7}
    panel = [[0] * 16 for _ in range(16)]
    for y in range(2, 14):
        for x in range(2, 14):
            d = min(x - 2, y - 2, 13 - x, 13 - y)
            panel[y][x] = (7, 4, 6, 5, 2, 3)[d]
    ridge = [1, 12, 10, 9, 9, 8, 12, 7]
    return {
        'GAP_EAST': east,
        'GAP_WEST': [row[::-1] for row in east],
        'GAP_SOUTH': [[board[y] if y < 8 else brick(x, y) for x in range(16)] for y in range(16)],
        'PANEL': panel,
        'ROOF_WEST': roof,
        'ROOF_EAST': [[shade[p] for p in row[::-1]] for row in roof],
        'RIDGE': [[7 if y == 15 and 0 < x % 8 < 7 else ridge[x % 8] for x in range(16)] for y in range(16)],
    }


def gen_tin_tower_tiles(argv: Sequence[str] = ()) -> None:
    """Append the Tin Tower's gaps, warp panel, roof and ridge to the Pewter Gym tileset."""
    from gen.common import append_tileset
    ts = game('data/tilesets/secondary/pewter_gym')
    floor = T['TOWER_FLOOR'] - 0x280
    metas_bin, attrs_bin = (open(os.path.join(ts, f), 'rb').read() for f in ('metatiles.bin', 'metatile_attributes.bin'))
    floor_tiles = list(struct.unpack_from('<4H', metas_bin, floor * 16))
    tiles, metas, attrs = [], [], []
    for name, g in tile_pixels().items():
        pal = PAL_TOWER if name.startswith('GAP') else PAL_ROOF
        entries = []
        for qx, qy in ((0, 0), (8, 0), (0, 8), (8, 8)):
            entries.append((640 + ORIG_TILES + len(tiles)) | (pal << 12))
            tiles.append([row[qx:qx + 8] for row in g[qy:qy + 8]])
        metas += floor_tiles + entries if name == 'PANEL' else entries + [0] * 4
        attrs.append(MB.get(name, 0))
    append_tileset(ts, ORIG_TILES, ORIG_METATILES, tiles, metas, attrs)
    print('appended metatiles', {k: hex(v) for k, v in M.items()})


# ---------------------------------------------------------------------------------------------
# gen_tin_tower

# Crystal's maps cell for cell, drawn like 1F. On 5F and 7F Crystal's floor touches the top edge:
# those have one more row of wall above, so every y there is Crystal's plus one (TOP).
FLOORS = ['2F', '3F', '4F', '5F', '6F', '7F', '8F', '9F']
TOP = {'5F': 1, '7F': 1}
ITEMS = {       # Crystal's
    '3F': [(3, 14, 'FULL_HEAL')],
    '4F': [(14, 10, 'ULTRA_BALL'), (17, 14, 'PP_UP'), (2, 12, 'ESCAPE_ROPE')],
    '5F': [(9, 9, 'RARE_CANDY')],
    '6F': [(8, 8, 'MAX_POTION')],
    '7F': [(16, 1, 'MAX_REVIVE')],
    '8F': [(7, 13, 'NUGGET'), (11, 6, 'MAX_ELIXIR'), (3, 1, 'FULL_RESTORE')],
    '9F': [(9, 1, 'HP_UP')],
}
HIDDEN = {'4F': [(11, 6, 'MAX_POTION')], '5F': [(16, 14, 'FULL_RESTORE'), (3, 15, 'CARBOS')]}
HOPS = {'RIGHT': (1, 0, 'GAP_EAST'), 'LEFT': (-1, 0, 'GAP_WEST'), 'DOWN': (0, 1, 'GAP_SOUTH')}
RIDGE_X = (8, 9)
TRIGGER_Y = 9           # HO-OH comes down when the player has walked this far along the ridge


def crystal_warps(floor: str) -> list[tuple[int, int, str, int]]:
    """A floor's warps from Crystal: x, y, our map id, our (0-based) warp number."""
    text = read(os.path.join(CRYSTAL, f'maps/TinTower{floor}.asm'))
    return [(int(x), int(y), 'MAP_' + dest, int(n) - 1)
            for x, y, dest, n in re.findall(r'warp_event\s+(\d+),\s+(\d+), (\w+), (\d+)', text)]


def floor_rows(floor: str) -> tuple[list[list[int]], set[tuple[int, int]]]:
    """The floor's blocks, and the cells a player can stand on (both with TOP applied)."""
    coll, _ = crystal_collision('TinTower' + floor)
    walk = {p for p, c in coll.items() if c != 'WALL'}
    gaps: dict[tuple[int, int], str] = {}
    for (x, y), c in coll.items():
        if not c.startswith('HOP_'):
            continue
        for way in c.split('_')[1:]:
            dx, dy, gap = HOPS[way]
            over, land = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
            if land not in walk:            # Crystal's corner ledges facing nothing
                print(f'  {floor}: {c} at {(x, y)} has no landing to the {way.lower()}')
                continue
            assert over not in walk, ('a hop over floor', floor, (x, y), c)
            assert gaps.setdefault(over, gap) == gap, ('a gap hopped two ways', floor, over)
    top = TOP.get(floor, 0)
    rows = [[T['TOWER_VOID'] | SOLID] * 20 for _ in range(18 + top)]
    for y in range(-top, 18):
        for x in range(20):
            p = (x, y)
            if p in gaps:
                v = M[gaps[p]] | SOLID
            elif p in walk:
                v = {'LADDER': T['TOWER_LADDER'], 'WARP_PANEL': M['PANEL']}.get(coll[p], T['TOWER_FLOOR']) | WALK
            elif any((x + dx, y + dy) in walk for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                v = T['TOWER_POSTS'] | SOLID
            else:
                continue
            rows[y + top][x] = v
    return rows, {(x, y + top) for x, y in walk}


def roof_rows() -> list[list[int]]:
    """The roof: tin slopes either side of the ridge; the walkway along it is Crystal's. Four more rows
    below Crystal's 18, so the ridge runs on past the screen's bottom edge, where the border would show."""
    coll, _ = crystal_collision('TinTowerRoof')
    ladder = next(p for p, c in coll.items() if c == 'LADDER')
    return [[(T['TOWER_LADDER'] if (x, y) == ladder else T['TOWER_FLOOR']) | WALK if coll.get((x, y), 'WALL') != 'WALL' else
             M['RIDGE' if x in RIDGE_X else 'ROOF_WEST' if x < RIDGE_X[0] else 'ROOF_EAST'] | SOLID
             for x in range(20)] for y in range(22)]


def write_map(floor: str, rows: list[list[int]], border: int, objects: list[dict], warps: list[dict],
              coords: list[dict], bgs: list[dict]) -> None:
    name = f'TinTower_{floor}'
    lid = 'LAYOUT_TIN_TOWER_' + floor.upper()
    write_layout_bins(name, rows, [border | SOLID] * 4)
    layouts_json_upsert([layout_entry(name, lid, rows, 'gTileset_Building', 'gTileset_PewterGym')])
    m = {"id": 'MAP_TIN_TOWER_' + floor.upper(), "name": name, "layout": lid, "music": "MUS_BURNED_TOWER",
         "region_map_section": "MAPSEC_TIN_TOWER", "requires_flash": False, "weather": "WEATHER_NONE",
         "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": False, "allow_escaping": True, "allow_running": True,
         "show_map_name": True, "floor_number": 127 if floor == 'Roof' else int(floor[0]), "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
         "connections": None, "object_events": objects, "warp_events": warps, "coord_events": coords, "bg_events": bgs}
    d = os.path.join(GAME, 'data/maps', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group(name)


def our_warps(floor: str) -> list[dict]:
    return [warp(x, y + TOP.get(floor, 0), dest, n) | {"elevation": 3} for x, y, dest, n in crystal_warps(floor)]


def gen_tin_tower(argv: Sequence[str] = ()) -> None:
    """Generate the Tin Tower's 2F to 9F and roof (Building + PewterGym tilesets) and their map.json."""
    for floor in FLOORS:
        top = TOP.get(floor, 0)
        rows, walk = floor_rows(floor)
        objects = [item('TinTower', x, y + top, name) for x, y, name in ITEMS.get(floor, [])]
        for o in objects:
            assert (o['x'], o['y']) in walk, ('item in the wall', floor, o)
        hidden = [{"type": "hidden_item", "x": x, "y": y + top, "elevation": 3, "item": 'ITEM_' + name,
                   "flag": f'FLAG_HIDDEN_ITEM_TIN_TOWER_{name}', "quantity": 1, "underfoot": False}
                  for x, y, name in HIDDEN.get(floor, [])]
        assert all((h['x'], h['y']) in walk for h in hidden), ('hidden item in the wall', floor)
        write_map(floor, rows, T['TOWER_VOID'], objects, our_warps(floor), [], hidden)
    ho_oh = {"local_id": "LOCALID_TIN_TOWER_HO_OH"} | obj('HO_OH', 9, 2, '0x0', flag='FLAG_HIDE_HO_OH') | {"elevation": 0}
    triggers = [{"type": "trigger", "x": x, "y": TRIGGER_Y, "elevation": 3, "var": "VAR_TEMP_1", "var_value": "0",
                 "script": f"TinTower_Roof_EventScript_HoOh{side}"} for x, side in zip(RIDGE_X, ('West', 'East'))]
    write_map('Roof', roof_rows(), M['ROOF_WEST'], [ho_oh], our_warps('Roof'), triggers, [])


# ---------------------------------------------------------------------------------------------
# gen_rainbow_wing_icon, gen_silver_wing_icon

WING_COLOURS = [(180, 180, 180), (56, 40, 48), (224, 56, 48), (248, 144, 40), (248, 224, 80), (88, 192, 88),
                (64, 144, 232), (136, 88, 208), (255, 248, 224)] + [(0, 0, 0)] * 7
# LUGIA's feather: silver, lightest at the tip, blue-grey towards the quill
SILVER_COLOURS = [(180, 180, 180), (48, 56, 80), (248, 250, 255), (226, 232, 246), (204, 212, 234), (180, 190, 220),
                  (154, 166, 204), (126, 140, 186), (255, 255, 255)] + [(0, 0, 0)] * 7


def wing_icon(name: str, colours: list) -> None:
    """Draw a wing's bag icon: one feather, its colours in bands from the tip to the quill."""
    from PIL import Image
    # along the shaft (t: 0 at the tip, top right; 1 at the quill, bottom left) and across it (s)
    def shape(x: float, y: float) -> tuple[float, float]:
        return ((20 - x) + (y - 3)) / 33, ((x - 20) + (y - 3)) / 2 ** .5
    def inside(x: int, y: int) -> bool:
        t, s = shape(x, y)
        if not 0 <= t <= 0.80:
            return False
        half = 4.6 * min(1, (t / 0.22) ** .5) * min(1, ((0.84 - t) / 0.30) ** .6)
        return abs(s) <= half and not (s > 1 and t % 0.27 < 0.04)        # nicks in the lower vane
    px = [[0] * 24 for _ in range(24)]
    for y in range(24):
        for x in range(24):
            t, s = shape(x, y)
            if inside(x, y):
                px[y][x] = 8 if abs(s) < 0.5 else 2 + min(5, int(t / 0.80 * 6))
            elif 0.80 < t <= 1 and abs(s) < 0.8:
                px[y][x] = 8
    out = [row[:] for row in px]
    for y in range(24):
        for x in range(24):
            if not px[y][x] and any(0 <= x + dx < 24 and 0 <= y + dy < 24 and px[y + dy][x + dx]
                                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = 1
    im = Image.new('P', (24, 24), 0)
    im.putpalette([v for c in colours for v in c])
    im.putdata([p for row in out for p in row])
    im.save(game(f'graphics/items/icons/{name}.png'), bits=4)
    with open(game(f'graphics/items/icon_palettes/{name}.pal'), 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in colours))
    print('wrote', f'graphics/items/icons/{name}.png')


def gen_rainbow_wing_icon(argv: Sequence[str] = ()) -> None:
    """The RAINBOW WING's bag icon."""
    wing_icon('rainbow_wing', WING_COLOURS)


def gen_silver_wing_icon(argv: Sequence[str] = ()) -> None:
    """The SILVER WING's bag icon: the same feather in silver."""
    wing_icon('silver_wing', SILVER_COLOURS)
