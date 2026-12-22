"""Johto Town Map generator."""
import json
import os
import re
import struct
from collections import deque
from collections.abc import Sequence
from reclamation import CRYSTAL, GAME

# ---------------------------------------------------------------------------------------------
# gen_townmap
#
# Crystal's Pokegear map of Johto (gfx/pokegear/johto.bin, 20x18 cells of 8x8 pixels) drawn
# cell for cell in FireRed's Town Map tiles. Crystal cell (cx, cy) is FireRed's Town Map grid
# cell (cx + 1, cy - 1), whose tile on screen is (grid x + 4, grid y + 4). Places come from
# Crystal's landmarks (data/maps/landmarks.asm, sprite pixel positions: cell = x // 8, y // 8).
# A Johto place gets drawn and selectable as soon as its MAPSEC_ exists: rerun this after
# adding one (Johto MAPSECs go before MAPSEC_ONE_ISLAND, see region_map_sections.json).

RM = os.path.join(GAME, 'graphics/region_map')
SECTIONS_JSON = os.path.join(GAME, 'src/data/region_map/region_map_sections.json')
LAYOUT_H = os.path.join(GAME, 'src/data/region_map/region_map_layout_johto.h')
GRID_W, GRID_H = 22, 15                 # FireRed's MAP_WIDTH, MAP_HEIGHT
DX, DY = 1, -1                          # Crystal cell -> FireRed grid cell
ART_X, ART_Y = range(3, 27), range(2, 20)   # the Town Map's picture inside its white frame

# Crystal tile -> what it shows (gfx/pokegear/town_map.png; edge pieces count as their inside)
EARTH = {0x00, 0x01, 0x02, 0x10, 0x11, 0x12, 0x20, 0x21, 0x22, 0x0B}
MOUNTAIN = {0x03, 0x04, 0x05, 0x13, 0x14, 0x15, 0x23, 0x24, 0x25}
SEA = {0x08, 0x09, 0x18, 0x19, 0x1B, 0x28, 0x29, 0x2A, 0x2B}   # 1B and 28-2B: the JOHTO label
ROAD = {0x1A, 0x1C}
CITY = {0x0A}
POI_EARTH, POI_MOUNTAIN = {0x0C, 0x0E}, {0x0D, 0x0F}
# FireRed Town Map tilemap entries (tile | palette << 12), as kanto.bin uses them
FR = {'sea': 0x003, 'earth': 0x006, 'mountain': 0x005, 'road': 0x008, 'city': 0x1001}


def crystal_cells() -> list[list[str]]:
    b = open(os.path.join(CRYSTAL, 'gfx/pokegear/johto.bin'), 'rb').read()
    rows = []
    for cy in range(18):
        row = []
        for cx in range(20):
            t = b[cy * 20 + cx]
            row.append('earth' if t in EARTH | POI_EARTH else 'mountain' if t in MOUNTAIN | POI_MOUNTAIN else
                       'sea' if t in SEA else 'road' if t in ROAD else 'city' if t in CITY else 'border')
        rows.append(row)
    return rows


# Ecruteak's two towers share one Town Map cell, which the Burned Tower keeps; the Tin Tower only
# names itself on entering (its x, y in region_map_sections.json are the Burned Tower's). The
# Dragon's Den shares the Ice Path's cell the same way.
SHARES_A_CELL = {'MAPSEC_TIN_TOWER', 'MAPSEC_DRAGONS_DEN', 'MAPSEC_VICTORY_ROAD_JOHTO'}
# Crystal counts the road east of New Bark Town as Kanto, so its Johto landmarks leave it out. Its
# one cell on Johto's map (the road running off the east edge) is Route 27; Tohjo Falls and
# Route 26, further along it, only name themselves on entering (their x, y are Route 27's).
EAST_ROAD = ('MAPSEC_ROUTE_27', 18, 12)
# The Indigo Plateau, reached from Johto during the Lockout, is a FLY point just past the road's end
# (ADR 0011): a town cell beyond Crystal's border.
PLATEAU = ('MAPSEC_INDIGO_PLATEAU_JOHTO', 19, 12)
# Route 28, which Crystal counts as Kanto, runs east from Mt. Silver past Crystal's border. The mountain's
# foot is a FLY point, as in Crystal, so it is a town cell here.
ROUTE_28 = ('MAPSEC_ROUTE_28', 19, 8)
SILVER = 'MAPSEC_SILVER_CAVE'
# The Dark Cave is drawn at the end of Route 31's road, where its Violet mouth is (Crystal's point is off the road).
DARK_CAVE = ('MAPSEC_DARK_CAVE', 13, 7)

def landmarks() -> list[tuple[str, int, int]]:
    """(MAPSEC_ name, Crystal cell x, y) for every Johto landmark."""
    out = []
    for x, y, name in re.findall(r'^\tlandmark +(-?\d+), +(-?\d+), (\w+)Name',
                                 open(os.path.join(CRYSTAL, 'data/maps/landmarks.asm')).read(), re.M):
        if name in ('Special', 'FastShip') or int(y) < 0:
            continue
        if name == 'PalletTown':             # Kanto's landmarks follow; Johto's end here
            out += [EAST_ROAD, PLATEAU, ROUTE_28]
            break
        if name == 'DarkCave':
            out.append(DARK_CAVE)
            continue
        out.append(('MAPSEC_' + re.sub(r'(?<!^)(?=[A-Z])|(?<=[a-z])(?=\d)', '_', name).upper(), int(x) // 8, int(y) // 8))
    return out


def kind(mapsec: str) -> str:
    return 'route' if mapsec.startswith('MAPSEC_ROUTE_') else 'town' if re.search('_(TOWN|CITY)$', mapsec) or mapsec in (PLATEAU[0], SILVER, DARK_CAVE[0]) else 'dungeon'


def build() -> tuple[list[int], list[list[str]], list[list[str]], dict[str, list[tuple[int, int]]]]:
    cells = crystal_cells()
    marks = landmarks()
    # Each road cell belongs to the route that reaches it first along the roads (Crystal gives
    # one point per route); towns are their own cell; places off the roads keep their one cell.
    owner: dict[tuple[int, int], str] = {}
    q = deque()
    for ms, cx, cy in marks:
        if kind(ms) == 'route':
            owner[cx, cy] = ms
            q.append((cx, cy))
    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if (nx, ny) not in owner and 0 <= ny < 18 and 0 <= nx < 20 and cells[ny][nx] == 'road':
                owner[nx, ny] = owner[cx, cy]
                q.append((nx, ny))
    for ms, cx, cy in marks:
        if kind(ms) == 'town':
            owner[cx, cy] = ms
    have = {s['id'] for s in json.load(open(SECTIONS_JSON))['map_sections']}
    grid = [['MAPSEC_NONE'] * GRID_W for _ in range(GRID_H)]
    dungeon = [['MAPSEC_NONE'] * GRID_W for _ in range(GRID_H)]
    where: dict[str, list[tuple[int, int]]] = {}
    for (cx, cy), ms in owner.items():
        gx, gy = cx + DX, cy + DY
        if ms in have and 0 <= gx < GRID_W and 0 <= gy < GRID_H:
            grid[gy][gx] = ms
            where.setdefault(ms, []).append((gx, gy))
    for ms, cx, cy in marks:
        gx, gy = cx + DX, cy + DY
        if kind(ms) == 'dungeon' and ms in have and ms not in SHARES_A_CELL:
            assert dungeon[gy][gx] == 'MAPSEC_NONE', ('two places on one cell', ms, dungeon[gy][gx])
            dungeon[gy][gx] = ms
            where[ms] = [(gx, gy)]
    # The picture: Kanto's frame and top rows, Johto inside the frame. Crystal's cells beyond its
    # own border are its nearest edge cell repeated, so land and sea run out to the frame.
    tilemap = list(struct.unpack('<600H', open(os.path.join(RM, 'kanto.bin'), 'rb').read()))
    for ty in ART_Y:
        for tx in ART_X:
            cx, cy = tx - 4 - DX, ty - 4 - DY
            c = cells[min(max(cy, 1), 16)][min(max(cx, 1), 18)]
            if not (1 <= cx <= 18 and 1 <= cy <= 16) and c in ('road', 'city'):
                c = 'earth'                  # roads stop at Crystal's edge
            tilemap[ty * 30 + tx] = FR[c]
    for (ms, cx, cy), tile in [(PLATEAU, 'city'), (ROUTE_28, 'road')] + [(m, 'city') for m in marks if m[0] == SILVER]:
        tilemap[(cy + DY + 4) * 30 + cx + DX + 4] = FR[tile]
    return tilemap, grid, dungeon, where


def write_layout_h(grid: list[list[str]], dungeon: list[list[str]]) -> None:
    def layer(rows: list[list[str]]) -> str:
        return ''.join('        {' + ', '.join(r) + '},\n' for r in rows)
    open(LAYOUT_H, 'w').write(
        '// Generated by tools/reclamation.py gen townmap (tools/gen/townmap.py) from Crystal\'s Johto map.\n'
        'static const u8 sRegionMapSections_Johto[LAYER_COUNT][MAP_HEIGHT][MAP_WIDTH] = {\n'
        '    [LAYER_MAP] =\n    {\n' + layer(grid) + '    },\n'
        '    [LAYER_DUNGEON] =\n    {\n' + layer(dungeon) + '    },\n};\n')


def write_sections(where: dict[str, list[tuple[int, int]]]) -> None:
    """Each placed Johto MAPSEC's box on the grid (where the player's icon goes)."""
    text = open(SECTIONS_JSON).read()
    d = json.loads(text)
    for s in d['map_sections']:
        if s['id'] in where:
            xs, ys = [p[0] for p in where[s['id']]], [p[1] for p in where[s['id']]]
            s.update(x=min(xs), y=min(ys), width=max(xs) - min(xs) + 1, height=max(ys) - min(ys) + 1)
    out = json.dumps(d, indent=2, ensure_ascii=False) + '\n'
    if out != text:
        open(SECTIONS_JSON, 'w').write(out)


def gen_townmap(argv: Sequence[str] = ()) -> None:
    """Generate the Johto Town Map: game/graphics/region_map/johto.bin (the picture),
    src/data/region_map/region_map_layout_johto.h (which place each grid cell is) and the Johto
    places' boxes in region_map_sections.json. From Crystal's Pokegear map and landmarks."""
    tilemap, grid, dungeon, where = build()
    open(os.path.join(RM, 'johto.bin'), 'wb').write(struct.pack('<600H', *tilemap))
    write_layout_h(grid, dungeon)
    write_sections(where)
    for ms in sorted(where):
        print(f'  {ms:28} {sorted(where[ms])}')
