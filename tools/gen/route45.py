"""Routes 45 and 46 generator: Crystal's maps cell for cell."""
import json, os
from collections.abc import Sequence
from gen.cianwood import sea_plan, surf_reach
from gen.common import SOLID, WALK, layout_entry, layouts_json_upsert, no_cut_trees, reach, shore_lips, write_layout_bins
from gen.mahogany import gate_ns, mound, no_single_ledges
from gen.olivine import SeaMap
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_route45, gen_route46

# Route 45 (20x90) runs south from Blackthorn down a mountainside: Crystal's terrain, its ledges as
# ledges, its mountain as General's rock plateau (Route 10's; the project owner chose it over trees
# from a side-by-side picture, 2026-12-07): see `rock_walls`. It is one-way, as in Crystal: the ledges
# lead down to the pond, round its foot and west onto Route 46's upper half (Route 46's y 0 is
# Route 45's y 72), which drops by more ledges to the Route 29 gate. Nobody walks back up.
# The Dark Cave's two mouths (Route 45 (2,5), Route 46 (14,5)) are rock mounds with a cave door
# (tools/gen/darkcave.py); the ground Crystal leaves walkable behind them is trees. Crystal's fruit trees are bushes
# (Route 46's two say so when read, as before). Route 46 has six more rows than Crystal's map:
# FireRed's north-south gate building (the Route 29 gate) stands whole on it, entry at Crystal's
# warps (7,33) (8,33).
R45_SIGNS = [(10, 4)]
R45_CAVE = (2, 5)
R45_FRUIT = [(16, 82)]
R46_SIGNS = [(9, 27)]
R46_CAVE = (14, 5)
R46_FRUIT = [(7, 5), (8, 6)]
R46_GATE = (5, 33)                    # gate_ns: entry (7,33) (8,33)
R46_ROWS = 42
R46_AT_R45 = 72                       # Crystal's connection: 36 blocks down Route 45
GROUP = 'gMapGroup_JohtoRoutes'
# General's rock plateau, one cell of rim: its top, the four sides (the south one is the cliff
# face), the four outer corners, and the inner corners by which diagonal is open ground.
ROCK_TOP, ROCK_N, ROCK_S, ROCK_W, ROCK_E = 0x071, 0x069, 0x079, 0x070, 0x072
ROCK_OUTER = {('n', 'w'): 0x068, ('n', 'e'): 0x06A, ('s', 'w'): 0x078, ('s', 'e'): 0x07A}
ROCK_INNER = {'ne': 0x0BA, 'nw': 0x0BB, 'se': 0x0B2, 'sw': 0x0B3}


def cave_door(mp: SeaMap, x: int, y: int) -> None:
    """The mound's middle bottom cell becomes its cave door (MB_CAVE_DOOR), as Route 42's."""
    mp.m[y][x] = WALK | 0x0A9


def rock_walls(mp: SeaMap, cave: tuple[int, int], trees_above: bool = False) -> None:
    """Turn the plan's trees ('T') into rock plateau, rimmed where they meet anything else. The cave
    mound counts as rock, so the plateau runs up to it; so does everything past the map's edges
    (the border is rock top) except, with TREES_ABOVE, the map above (Blackthorn's trees). A strip
    of trees one cell thick has no rim tiles and stays trees."""
    def rock(x: int, y: int) -> bool:
        if y < 0 and trees_above:
            return False
        return mp.at(x, y) == 'T' or (abs(x - cave[0]) <= 1 and -2 <= y - cave[1] <= 0)
    for y in range(mp.H):
        for x in range(mp.W):
            if mp.at(x, y) != 'T' or (x, y) in mp.stamped:
                continue
            is_open = {k: not rock(x + dx, y + dy) for k, (dx, dy) in (('n', (0, -1)), ('s', (0, 1)), ('w', (-1, 0)), ('e', (1, 0)))}
            ns, we = [k for k in 'ns' if is_open[k]], [k for k in 'we' if is_open[k]]
            if len(ns) == 2 or len(we) == 2:
                continue
            if ns and we:
                t = ROCK_OUTER[ns[0], we[0]]
            elif ns:
                t = ROCK_N if ns[0] == 'n' else ROCK_S
            elif we:
                t = ROCK_W if we[0] == 'w' else ROCK_E
            else:
                diag = [k for k, (dx, dy) in (('ne', (1, -1)), ('nw', (-1, -1)), ('se', (1, 1)), ('sw', (-1, 1))) if not rock(x + dx, y + dy)]
                t = ROCK_INNER[diag[0]] if len(diag) == 1 else ROCK_TOP
            mp.m[y][x] = t | SOLID


def write(mp: SeaMap, name: str, lid: str) -> None:
    mp.check()
    write_layout_bins(name, mp.m, [ROCK_TOP | SOLID] * 4)
    print('wrote', name, mp.W, 'x', mp.H)
    layouts_json_upsert([layout_entry(name, lid, mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


def route45_plan() -> list[str]:
    rows = sea_plan('Route45', [(10, 0)], R45_SIGNS, [R45_CAVE] + R45_FRUIT)
    x, y = R45_CAVE
    return shore_lips(no_single_ledges(no_cut_trees([''.join(r) for r in rows], [(x - 1, y - 2, 3, 3)])))


def route46_plan() -> list[str]:
    rows = [''.join(r) for r in sea_plan('Route46', [(18, 6), (8, 32)], R46_SIGNS, [R46_CAVE] + R46_FRUIT)]
    rows += ['T' * 20] * (R46_ROWS - len(rows))
    x, y = R46_CAVE
    return no_single_ledges(no_cut_trees(rows, [(x - 1, y - 2, 3, 3), (*R46_GATE, 6, 8)]))


def obj(gfx: str, x: int, y: int, script: str, move: str = 'FACE_DOWN', sight: int | None = None, flag: str = '0') -> dict:
    return {"type": "object", "graphics_id": 'OBJ_EVENT_GFX_' + gfx, "x": x, "y": y, "elevation": 3,
            "movement_type": 'MOVEMENT_TYPE_' + move, "movement_range_x": 0, "movement_range_y": 0,
            "trainer_type": 'TRAINER_TYPE_NONE' if sight is None else 'TRAINER_TYPE_NORMAL',
            "trainer_sight_or_berry_tree_id": str(sight or 0), "script": script, "flag": flag}


def item(route: str, x: int, y: int, name: str) -> dict:
    camel = ''.join(w.title() for w in name.split('_'))
    return obj('ITEM_BALL', x, y, f'{route}{camel}_EventScript_Item', flag=f'FLAG_ITEM_{route.upper()}_{name}')


def sign(x: int, y: int, script: str) -> dict:
    return {"type": "sign", "x": x, "y": y, "elevation": 0, "player_facing_dir": "BG_EVENT_PLAYER_FACING_ANY", "script": script}


# Crystal's people and items at Crystal's cells. QUENTIN is talked to (Crystal makes him an
# ordinary person with a trainer's script), so he has no line of sight.
R45_OBJECTS = [
    obj('HIKER', 10, 16, 'Route45_EventScript_Erik', 'FACE_RIGHT', 1),
    obj('HIKER', 15, 65, 'Route45_EventScript_Michael', 'FACE_RIGHT', 2),
    obj('HIKER', 5, 28, 'Route45_EventScript_Parry', 'FACE_UP', 2),
    obj('HIKER', 9, 65, 'Route45_EventScript_Timothy', 'FACE_LEFT', 1),
    obj('BLACK_BELT', 11, 50, 'Route45_EventScript_Kenji', 'LOOK_AROUND', 2),
    obj('COOLTRAINER_M', 17, 18, 'Route45_EventScript_Ryan', 'FACE_LEFT', 1),
    obj('COOLTRAINER_F', 5, 36, 'Route45_EventScript_Kelly', 'LOOK_AROUND', 3),
    obj('CAMPER', 4, 70, 'Route45_EventScript_Quentin', 'LOOK_AROUND', 0),
    item('Route45', 6, 51, 'NUGGET'),
    item('Route45', 5, 66, 'REVIVE'),
    item('Route45', 6, 20, 'ELIXIR'),
    item('Route45', 7, 33, 'MAX_POTION'),
]
R45_BG = [sign(10, 4, 'Route45_EventScript_Sign'),
          {"type": "hidden_item", "x": 13, "y": 80, "elevation": 0, "item": "ITEM_PP_UP",
           "flag": "FLAG_HIDDEN_ITEM_ROUTE45_PP_UP", "quantity": 1, "underfoot": False}]
R46_OBJECTS = [
    obj('HIKER', 12, 19, 'Route46_EventScript_Bailey', 'FACE_LEFT', 2),
    obj('CAMPER', 4, 14, 'Route46_EventScript_Ted', 'FACE_UP', 2),
    obj('PICNICKER', 2, 13, 'Route46_EventScript_Erin', 'FACE_DOWN', 2),
    item('Route46', 1, 15, 'X_SPEED'),
]
R46_BG = [sign(9, 27, 'Route46_EventScript_RouteSign')] + [sign(x, y, 'Route46_EventScript_FruitTree') for x, y in R46_FRUIT]


def write_map(name: str, mapsec: str, connections: list[dict], objects: list[dict], warps: list[dict], bgs: list[dict],
              ground: set[tuple[int, int]]) -> None:
    for o in objects:
        assert (o['x'], o['y']) in ground, ('object off the path', name, o['x'], o['y'], o['script'])
    const = 'ROUTE' + name[5:]
    m = {"id": 'MAP_' + const, "name": name, "layout": 'LAYOUT_' + const, "music": "MUS_ROUTE36",
         "region_map_section": mapsec, "requires_flash": False, "weather": "WEATHER_SUNNY", "map_type": "MAP_TYPE_ROUTE",
         "allow_cycling": True, "allow_escaping": False, "allow_running": True, "show_map_name": True,
         "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": connections,
         "object_events": objects, "warp_events": warps, "coord_events": [], "bg_events": bgs}
    d = os.path.join(GAME, 'data/maps', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    p = os.path.join(GAME, 'data/maps/map_groups.json')
    mg = json.load(open(p))
    if name not in mg[GROUP]:
        mg[GROUP].append(name)
        with open(p, 'w') as fh:
            json.dump(mg, fh, indent=2)
            fh.write('\n')


def gen_route45(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/Route45 (General + ViridianCity tilesets) and its map.json."""
    from gen.blackthorn import blackthorn_plan
    mp = SeaMap(route45_plan(), up=(blackthorn_plan(), 0), left=(route46_plan(), R46_AT_R45))
    mp.build()
    mound(mp, *R45_CAVE)
    rock_walls(mp, R45_CAVE, trees_above=True)
    cave_door(mp, *R45_CAVE)
    for row in mp.plan:
        print(row)
    down, _ = reach(mp.m, (10, 0))            # on foot, hopping down the ledges
    for spot in [(0, 78), (0, 81), (17, 18), (5, 28), (4, 70), (5, 66), (6, 51), (11, 86)]:
        assert spot in down, ('cut off', spot)
    assert (10, 0) not in reach(mp.m, (0, 78))[0], 'the ledges can be climbed'
    write(mp, 'Route45', 'LAYOUT_ROUTE45')
    write_map('Route45', 'MAPSEC_ROUTE_45',
              [{"map": "MAP_BLACKTHORN_CITY", "offset": 0, "direction": "up"},
               {"map": "MAP_ROUTE46", "offset": R46_AT_R45, "direction": "left"}],
              R45_OBJECTS, [{"x": R45_CAVE[0], "y": R45_CAVE[1], "elevation": 3,
                             "dest_map": "MAP_DARK_CAVE_BLACKTHORN_ENTRANCE", "dest_warp_id": "0"}],
              R45_BG, surf_reach(mp.m, (10, 0)) | down)


def gen_route46(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/Route46 (General + ViridianCity tilesets) and its map.json."""
    mp = SeaMap(route46_plan(), right=(route45_plan(), -R46_AT_R45))
    mp.build()
    mound(mp, *R46_CAVE)
    gate_ns(mp, *R46_GATE)
    rock_walls(mp, R46_CAVE)
    cave_door(mp, *R46_CAVE)
    for row in mp.plan:
        print(row)
    gx, gy = R46_GATE
    down, _ = reach(mp.m, (19, 6))
    for spot in [(gx + 2, gy - 1), (12, 19), (4, 14), (2, 13), (1, 15), (7, 6)]:
        assert spot in down, ('cut off', spot)
    up, _ = reach(mp.m, (gx + 2, gy - 1))     # from the Route 29 gate: the grass, no further
    assert (9, 28) in up and (12, 19) not in up and (19, 6) not in up, 'the ledges can be climbed'
    write(mp, 'Route46', 'LAYOUT_ROUTE46')
    warps = [{"x": gx + 2 + i, "y": gy, "elevation": 3, "dest_map": "MAP_ROUTE29_ROUTE46_GATE", "dest_warp_id": str(i)}
             for i in (0, 1)]
    warps.append({"x": R46_CAVE[0], "y": R46_CAVE[1], "elevation": 3, "dest_map": "MAP_DARK_CAVE_VIOLET_ENTRANCE", "dest_warp_id": "2"})
    write_map('Route46', 'MAPSEC_ROUTE_46', [{"map": "MAP_ROUTE45", "offset": -R46_AT_R45, "direction": "right"}],
              R46_OBJECTS, warps, R46_BG, down)
