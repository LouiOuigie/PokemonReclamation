"""Routes 27 and 26 and Tohjo Falls generator: Crystal's road from New Bark Town to the Pokemon
League's gate, cell for cell."""
import json, os, struct
from collections.abc import Sequence
from gen.cianwood import sea_plan, surf_reach
from gen.common import SOLID, TREE_BORDER, WALK, WATER, layout_entry, layouts_json_upsert, no_cut_trees, reach, shore_lips, write_layout_bins
from gen.mahogany import ICE_PATH_MOUND, gate_ns, no_single_ledges
from gen.olivine import SeaMap, house4, house4_shut
from gen.route45 import item, obj, sign, write_map
from gen.unioncave import ROCK_TOP, cave_floor
from tbd import GAME

# ---------------------------------------------------------------------------------------------
# gen_route27, gen_route26, gen_tohjo_falls

# Route 27 (80x18) runs east from New Bark Town's pond (surfed: New Bark's y 8 is Route 27's y 6)
# to Route 26 (20x108; Route 27's y 0 is Route 26's y 90), which climbs north to the Pokemon
# League's gate. Crystal's terrain, drawn as the other Johto routes are (trees for its mountains:
# the rock walls are Routes 45 and 46's only, the project owner's choice of 2026-12-07). Tohjo
# Falls' two mouths are rock mounds with a door, as the Ice Path's; the cliff top Crystal leaves
# walkable behind them is trees. Crystal's houses are Viridian's green house cut to 4 wide, four
# rows tall where Crystal's are two: each stands on Crystal's door, covering the two rows above.
# The Day-of-the-Week Siblings' house would shut the grass path beside it, so the path runs round
# through two tree blocks (R26_OPENED). Crystal's fruit tree on Route 26 is under the heal house.
# The League's reception gate is FireRed's north-south gate building (`mahogany.gate_ns`, 6x8)
# against the top edge: its door (7,6) (8,6) is a row below Crystal's (7,5), and Crystal's sign
# (8,6), which would be under it, stands at (10,8). Inside is VictoryRoadGate (gen/victoryroad.py).
# Beyond the maps' edges are trees (the border), but Crystal's sea runs off Route 27's bottom edge
# and Route 26's bottom and east edges. Each map is therefore bigger than Crystal's by SEA_PAD cells
# of that sea (rows below both, columns east of Route 26; trees where the edge has trees), further
# than the screen shows, so the border's trees are never seen standing in the water.
SEA_PAD = 8
R27_SIGNS = [(25, 7)]
R27_CAVES = [(26, 5), (36, 5)]                # Tohjo Falls' west and east mouths
R27_HOUSE = (31, 4)                           # door (32,7): a cell west of Crystal's, clear of the east mound
R27_AT_NEW_BARK = 2                           # New Bark's y of Route 27's y 0
R26_AT_R27 = 90                               # Crystal's connection: 45 blocks down Route 26
R26_SIGNS = [(10, 8)]
R26_GATE = (5, 0)                             # gate_ns: door (7,6) (8,6), walkway row 7
R26_HEAL_HOUSE = (14, 54)                     # door (15,57)
R26_SIBLINGS_HOUSE = (4, 68)                  # door (5,71)
R26_OPENED = [(x, y) for x in range(6, 10) for y in (66, 67)]
GROUP = 'gMapGroup_JohtoRoutes'
HOUSE_DOOR = (1, 3)                           # house4's door, from its top left cell


def boxes27() -> list[tuple[int, int, int, int]]:
    return [(x - 1, y - 2, 3, 3) for x, y in R27_CAVES] + [(*R27_HOUSE, 4, 4)]


def boxes26() -> list[tuple[int, int, int, int]]:
    return [(*R26_GATE, 6, 8)] + [(*p, 4, 4) for p in (R26_HEAL_HOUSE, R26_SIBLINGS_HOUSE)]


def new_bark_plan() -> list[str]:
    """New Bark Town's east edge as a plan (the town is hand-drawn data): trees, and the pond's
    channel out to Route 27 with its lip row."""
    rows = [['T'] * 26 for _ in range(20)]
    for y in (8, 9, 10):
        rows[y][20:26] = '~' * 6
    rows[11][20:26] = '~~~~..'
    return [''.join(r) for r in rows]


def route27_plan() -> list[str]:
    behind = [(x, y - 1) for x, y in R27_CAVES]          # the cliff top behind each mouth
    rows = [''.join(r) for r in sea_plan('Route27', [(0, 8), (36, 6), (79, 4)], R27_SIGNS, behind + R27_CAVES)]
    rows += [rows[-1].replace('R', '~')] * SEA_PAD
    b = boxes27()
    return shore_lips(no_single_ledges(no_cut_trees(rows, b), b), b)


def route26_plan() -> list[str]:
    rows = [''.join(r) for r in sea_plan('Route26', [(7, 6)], R26_SIGNS, [], R26_OPENED)]
    rows = [r + ('T' if r[-1] == 'T' else '~') * SEA_PAD for r in rows]
    rows += [rows[-1]] * SEA_PAD
    b = boxes26()
    return shore_lips(no_single_ledges(no_cut_trees(rows, b), b), b)


def write(mp: SeaMap, name: str, lid: str) -> None:
    mp.check()
    write_layout_bins(name, mp.m, TREE_BORDER)
    print('wrote', name, mp.W, 'x', mp.H)
    layouts_json_upsert([layout_entry(name, lid, mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


def warp(x: int, y: int, dest: str, n: int) -> dict:
    return {"x": x, "y": y, "elevation": 0, "dest_map": dest, "dest_warp_id": str(n)}


def trigger(x: int, y: int, var: str, value: int, script: str) -> dict:
    return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": str(value), "script": script}


# Crystal's people and items at Crystal's cells. Route 27's whirlpool guards TM22 (Crystal's
# TM22 is SOLARBEAM too).
R27_OBJECTS = [
    obj('COOLTRAINER_M', 48, 7, 'Route27_EventScript_Blake', 'FACE_UP', 3),
    obj('COOLTRAINER_M', 58, 6, 'Route27_EventScript_Brian', 'FACE_RIGHT', 4),
    obj('COOLTRAINER_F', 72, 10, 'Route27_EventScript_Reena', 'FACE_UP', 4),
    obj('COOLTRAINER_F', 37, 6, 'Route27_EventScript_Megan', 'ROTATE_CLOCKWISE', 1),   # sight 1: a step to (36,6) would shut the way to the falls (lint)
    obj('YOUNGSTER', 65, 7, 'Route27_EventScript_Gilbert', 'FACE_LEFT', 3),
    obj('YOUNGSTER', 58, 13, 'Route27_EventScript_Jose', 'FACE_RIGHT', 3),
    item('Route27', 60, 12, 'TM22'),
    item('Route27', 53, 12, 'RARE_CANDY'),
    obj('FISHER', 21, 10, 'Route27_EventScript_Fisher', 'LOOK_AROUND') | {"local_id": "LOCALID_ROUTE27_FISHER"},
]
R26_OBJECTS = [
    obj('COOLTRAINER_M', 14, 24, 'Route26_EventScript_Jake', 'FACE_LEFT', 2),
    obj('COOLTRAINER_M', 9, 38, 'Route26_EventScript_Gaven', 'FACE_LEFT', 3),
    obj('COOLTRAINER_F', 10, 56, 'Route26_EventScript_Joyce', 'LOOK_AROUND', 3),
    obj('COOLTRAINER_F', 5, 8, 'Route26_EventScript_Beth', 'FACE_RIGHT', 4),
    obj('YOUNGSTER', 13, 79, 'Route26_EventScript_Richard', 'FACE_RIGHT', 2),
    obj('FISHER', 10, 92, 'Route26_EventScript_Scott', 'FACE_DOWN', 3),
    item('Route26', 9, 15, 'MAX_ELIXIR'),
]


def stamp_house(mp: SeaMap, at: tuple[int, int], shut: bool = False) -> None:
    mp.stamp(house4_shut() if shut else house4(), 0, 0, 4, 4, *at)


def door(at: tuple[int, int]) -> tuple[int, int]:
    return at[0] + HOUSE_DOOR[0], at[1] + HOUSE_DOOR[1]


def gen_route27(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route27 (General + ViridianCity tilesets), its map.json, the
    Sandstorm house's map.json, and New Bark Town's east edge opened onto it."""
    mp = SeaMap(route27_plan(), left=(new_bark_plan(), -R27_AT_NEW_BARK), right=(route26_plan(), -R26_AT_R27))
    mp.build()
    for x, y in R27_CAVES:
        mp.stamp([[t | (WALK if t == 0x0A9 else SOLID) for t in row] for row in ICE_PATH_MOUND], 0, 0, 3, 3, x - 1, y - 2)
    stamp_house(mp, R27_HOUSE)
    for row in mp.plan:
        print(row)
    west, east = surf_reach(mp.m, (0, 6)), surf_reach(mp.m, (79, 10))
    hx, hy = door(R27_HOUSE)
    for spot in [(26, 6), (21, 10), (53, 12)]:           # the RARE CANDY: surfed to from the west shore
        assert spot in west, ('cut off from New Bark', spot)
    for spot in [(36, 6), (hx, hy + 1), (48, 7), (58, 6), (72, 10), (37, 6), (65, 7)]:
        assert spot in east, ('cut off from Route 26', spot)
    assert (36, 6) not in west, 'Tohjo Falls can be walked round'
    assert (72, 6) in reach(mp.m, (79, 4))[0], "Route 26's west path does not come down onto the road"
    south = surf_reach(mp.m, (58, 13))        # the sea behind the whirlpool (66,14): JOSE and TM22
    assert (60, 12) in south and not south & (east | west), 'the whirlpool can be surfed round'
    write(mp, 'Route27', 'LAYOUT_ROUTE27')
    warps = [warp(hx, hy, 'MAP_ROUTE27_SANDSTORM_HOUSE', 1),
             warp(*R27_CAVES[0], 'MAP_TOHJO_FALLS', 0), warp(*R27_CAVES[1], 'MAP_TOHJO_FALLS', 1)]
    # Crystal's two shore cells, and the cells first stepped onto from them (see the map's scripts)
    coords = [trigger(x, y, 'VAR_MAP_SCENE_ROUTE27', 0, f'Route27_EventScript_FirstStep{side}')
              for x, y, side in ((18, 10, 'Shore18'), (19, 10, 'Shore19'), (20, 10, 'East'), (18, 11, 'South18'), (19, 11, 'South19'))]
    write_map('Route27', 'MAPSEC_ROUTE_27',
              [{"map": "MAP_NEW_BARK_TOWN", "offset": -R27_AT_NEW_BARK, "direction": "left"},
               {"map": "MAP_ROUTE26", "offset": -R26_AT_R27, "direction": "right"}],
              R27_OBJECTS, warps, [sign(25, 7, 'Route27_EventScript_TohjoFallsSign')], west | east | south | reach(mp.m, (79, 4))[0])
    set_map('Route27', coord_events=coords, music='MUS_ROUTE26')
    write_house('Route27_SandstormHouse', 'MAPSEC_ROUTE_27', 'MAP_ROUTE27', 0,
                [obj('OLD_WOMAN', 2, 4, 'Route27_SandstormHouse_EventScript_Woman')])
    open_new_bark()


def gen_route26(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route26 (General + ViridianCity tilesets), its map.json and
    its two houses' map.json."""
    mp = SeaMap(route26_plan(), left=(route27_plan(), R26_AT_R27))
    mp.build()
    gate_ns(mp, *R26_GATE)
    stamp_house(mp, R26_HEAL_HOUSE)
    stamp_house(mp, R26_SIBLINGS_HOUSE)
    for row in mp.plan:
        print(row)
    gx, gy = R26_GATE[0] + 2, R26_GATE[1] + 6       # the gate's door; the walkway is the row below
    seen = surf_reach(mp.m, (0, 100)) | reach(mp.m, (gx, gy + 1))[0]      # up the east side; down the west side's ledges
    heal, sib = door(R26_HEAL_HOUSE), door(R26_SIBLINGS_HOUSE)
    for spot in [(gx, gy + 1), (heal[0], heal[1] + 1), (sib[0], sib[1] + 1), (0, 94), (14, 24), (9, 38), (10, 56), (5, 8),
                 (13, 79), (10, 92), (9, 15)]:
        assert spot in seen, ('cut off', spot)
    assert (gx, gy + 1) in reach(mp.m, (0, 100), jumps=False)[0], 'the gate cannot be reached on foot from Route 27'
    write(mp, 'Route26', 'LAYOUT_ROUTE26')
    warps = [warp(*heal, 'MAP_ROUTE26_HEAL_HOUSE', 1), warp(*sib, 'MAP_ROUTE26_DAY_OF_WEEK_SIBLINGS_HOUSE', 1),
             warp(gx, gy, 'MAP_VICTORY_ROAD_GATE', 1), warp(gx + 1, gy, 'MAP_VICTORY_ROAD_GATE', 1)]
    write_map('Route26', 'MAPSEC_ROUTE_26', [{"map": "MAP_ROUTE27", "offset": R26_AT_R27, "direction": "left"}],
              R26_OBJECTS, warps,
              [sign(*R26_SIGNS[0], 'Route26_EventScript_Sign')], seen)
    set_map('Route26', music='MUS_ROUTE26')
    write_house('Route26_HealHouse', 'MAPSEC_ROUTE_26', 'MAP_ROUTE26', 0,
                [obj('WOMAN_2', 2, 3, 'Route26_HealHouse_EventScript_Teacher')])
    write_house('Route26_DayOfWeekSiblingsHouse', 'MAPSEC_ROUTE_26', 'MAP_ROUTE26', 1, [],
                [sign(x, y, 'Route26_DayOfWeekSiblingsHouse_EventScript_Note') for x in (5, 6) for y in (4, 5)])   # the table


def set_map(name: str, **fields) -> None:
    p = os.path.join(GAME, 'data/maps', name, 'map.json')
    m = json.load(open(p)) | fields
    with open(p, 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')


def map_const(name: str) -> str:
    import re
    return 'MAP_' + re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', name).upper()


def add_to_group(name: str) -> None:
    p = os.path.join(GAME, 'data/maps/map_groups.json')
    mg = json.load(open(p))
    if name not in mg[GROUP]:
        mg[GROUP].append(name)
        with open(p, 'w') as fh:
            json.dump(mg, fh, indent=2)
            fh.write('\n')


def write_house(name: str, mapsec: str, outside: str, outside_warp: int, objects: list[dict], bgs: Sequence[dict] = ()) -> None:
    """A house's map.json on Viridian's house layout (its doormat (3,7) (4,7) (5,7)), as the towns' houses."""
    m = {"id": map_const(name), "name": name, "layout": "LAYOUT_VIRIDIAN_CITY_HOUSE", "music": "MUS_CHERRYGROVE_CITY",
         "region_map_section": mapsec, "requires_flash": False, "weather": "WEATHER_NONE", "map_type": "MAP_TYPE_INDOOR",
         "allow_cycling": False, "allow_escaping": False, "allow_running": False, "show_map_name": False,
         "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
         "object_events": objects, "warp_events": [warp(x, 7, outside, outside_warp) for x in (3, 4, 5)],
         "coord_events": [], "bg_events": list(bgs)}
    d = os.path.join(GAME, 'data/maps', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group(name)


def open_new_bark() -> None:
    """New Bark Town's pond runs out through the trees to the east edge (rows 8-10, with the lip
    row 11 below it), and the town connects to Route 27 there. Run again, it changes nothing."""
    p = os.path.join(GAME, 'data/layouts/NewBarkTown/map.bin')
    W = 26
    m = list(struct.unpack(f'<{W * 20}H', open(p, 'rb').read()))
    def put(x: int, y: int, v: int) -> None:
        m[y * W + x] = v
    for x in (23, 24, 25):
        put(x, 8, 0x123 | WATER)
        for y in (9, 10):
            put(x, y, 0x12B | WATER)
    for x in (24, 25):
        put(x, 11, 0x133 | WALK)                       # the lip under the channel
    put(24, 7, 0x024 | SOLID); put(25, 7, 0x025 | SOLID)       # the trees above end there
    put(24, 12, 0x00E | SOLID); put(25, 12, 0x00F | SOLID)     # and the trees below begin
    open(p, 'wb').write(struct.pack(f'<{W * 20}H', *m))
    p = os.path.join(GAME, 'data/maps/NewBarkTown/map.json')
    d = json.load(open(p))
    if not any(c['map'] == 'MAP_ROUTE27' for c in d['connections']):
        d['connections'].append({"map": "MAP_ROUTE27", "offset": R27_AT_NEW_BARK, "direction": "right"})
        with open(p, 'w') as fh:
            json.dump(d, fh, indent=2)
            fh.write('\n')


# Tohjo Falls (30x20): Crystal's cave cell for cell, drawn as the Union Cave is. Surf across the
# pool, climb the waterfall, come down the other, and out of the east mouth into Kanto.
def gen_tohjo_falls(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/TohjoFalls (General + Cave tilesets) and its map.json."""
    from gen.whirlislands import LETTERS
    rows, ground = cave_floor('TohjoFalls', 'TohjoFalls', [], [], climb=True)
    for row in rows:
        print(''.join(LETTERS.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
    assert (2, 6) in ground and (8, 4) in ground, 'the falls are not climbed'
    write_layout_bins('TohjoFalls', rows, [SOLID | ROCK_TOP] * 4)
    layouts_json_upsert([layout_entry('TohjoFalls', 'LAYOUT_TOHJO_FALLS', rows, 'gTileset_General', 'gTileset_Cave')])
    m = {"id": "MAP_TOHJO_FALLS", "name": "TohjoFalls", "layout": "LAYOUT_TOHJO_FALLS", "music": "MUS_UNION_CAVE",
         "region_map_section": "MAPSEC_TOHJO_FALLS", "requires_flash": False, "weather": "WEATHER_NONE",
         "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": True, "allow_escaping": True, "allow_running": True,
         "show_map_name": True, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
         "object_events": [item('TohjoFalls', 2, 6, 'MOON_STONE')],
         "warp_events": [warp(13, 15, 'MAP_ROUTE27', 1) | {"elevation": 3}, warp(25, 15, 'MAP_ROUTE27', 2) | {"elevation": 3}],
         "coord_events": [], "bg_events": []}
    d = os.path.join(GAME, 'data/maps/TohjoFalls')
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group('TohjoFalls')
