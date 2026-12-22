"""Whirl Islands generators: the eight cave maps under Route 41's four islands."""
import json, os, re
from collections.abc import Sequence
from gen.common import layout_entry, layouts_json_upsert, write_layout_bins
from gen.unioncave import (BOULDER, BOULDERS, CAVE_DOOR, DOWN_LADDER, EXIT, EXIT_MAT, FALL, FALL_FOOT, FALL_TOP,
                           FLOOR, JUMP_EAST, JUMP_SOUTH, JUMP_WEST, LADDER_TOP, ROCK_TOP, SOLID, UP_LADDER,
                           cave_floor)
from reclamation import CRYSTAL, GAME, read

# ---------------------------------------------------------------------------------------------
# gen_whirl_islands

# Crystal's maps cell for cell (Crystal (x, y) is our (x, y)), drawn like Union Cave: the floor a
# player can reach, rock around it, General's pond water. New here: ledges that hop south and
# west, the opening in a wall's face (B1F to the inner cave, B2F to Lugia's chamber) and B2F's
# waterfall, which FireRed carries a surfer down by itself (MB_WATERFALL), as Crystal does.
#
# Crystal's ladders are one tile whichever way they lead; FireRed draws going down as a hole and
# going up as a ladder on the wall. So each ladder warp is listed as leading down or up. Two pairs
# stay on one level in Crystal (NW and SW; NW and the inner cave): the first is drawn as a way
# down in NW and a way up in SW.

FLOORS = {  # our layout: (Crystal map, down-ladder warps, up-ladder warps)
    'WhirlIslands_NW': ('WhirlIslandNW', [(5, 3), (3, 15), (7, 15)], []),
    'WhirlIslands_NE': ('WhirlIslandNE', [(17, 3), (13, 11)], []),
    'WhirlIslands_SW': ('WhirlIslandSW', [(17, 3), (3, 3), (17, 15)], [(3, 15)]),
    'WhirlIslands_SE': ('WhirlIslandSE', [(5, 3)], []),
    'WhirlIslands_Cave': ('WhirlIslandCave', [], [(3, 13)]),
    'WhirlIslands_B1F': ('WhirlIslandB1F', [(25, 21), (13, 27)],
                         [(5, 5), (35, 3), (29, 9), (9, 31), (23, 31), (31, 29)]),
    'WhirlIslands_B2F': ('WhirlIslandB2F', [], [(11, 5), (7, 11), (13, 31)]),
    'WhirlIslands_LugiaChamber': ('WhirlIslandLugiaChamber', [], []),
}

LETTERS = {FLOOR: '.', ROCK_TOP: ' ', BOULDER: 'o', BOULDERS: 'o', DOWN_LADDER: 'D', UP_LADDER: 'U', LADDER_TOP: '^',
           EXIT: 'X', EXIT_MAT: '_', JUMP_EAST: '>', JUMP_WEST: '<', CAVE_DOOR: 'C', FALL_TOP: 'W', FALL: 'W',
           FALL_FOOT: 'W', **{m: 'v' for m in JUMP_SOUTH.values()}}


def layout_id(layout: str) -> str:
    part = layout.split('_')[1]
    return 'LAYOUT_WHIRL_ISLANDS_' + {'LugiaChamber': 'LUGIA_CHAMBER', 'Cave': 'CAVE'}.get(part, part)


def gen_whirl_islands(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/WhirlIslands_* (General + Cave tilesets), eight maps from
    Crystal's collision, with their map.json and scripts.inc (Crystal's warps, item balls and
    boulder), their place in map_groups.json and Route 41's four cave doors."""
    open_cells = {}
    for layout, (cmap, downs, ups) in FLOORS.items():
        rows, open_cells[layout] = cave_floor(layout, cmap, downs, ups)
        print(layout)
        for row in rows:
            print(''.join(LETTERS.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
        write_layout_bins(layout, rows, [SOLID | ROCK_TOP] * 4)
        layouts_json_upsert([layout_entry(layout, layout_id(layout), rows, 'gTileset_General', 'gTileset_Cave')])
    whirl_islands_events(open_cells)


# ---------------------------------------------------------------------------------------------
# events: map.json, scripts.inc, map_groups.json, Route 41's four cave doors

GROUP = 'gMapGroup_JohtoRoutes'
# Crystal's item balls (Crystal's MAX_ELIXER is Gen 3's MAX ELIXIR). B1F's three hidden items are
# left out: FireRed's hidden-item flags are used up (docs/johto-status.md).
ITEMS = {
    'WhirlIslands_NE': [(11, 11, 'ULTRA_BALL')],
    'WhirlIslands_SW': [(15, 2, 'ULTRA_BALL')],
    'WhirlIslands_B1F': [(7, 13, 'FULL_RESTORE'), (2, 18, 'CARBOS'), (33, 23, 'CALCIUM'), (17, 8, 'NUGGET'),
                         (19, 26, 'ESCAPE_ROPE')],
    'WhirlIslands_B2F': [(10, 11, 'FULL_RESTORE'), (6, 4, 'MAX_REVIVE'), (5, 12, 'MAX_ELIXIR')],
}
BOULDERS_AT = {'WhirlIslands_B1F': [(23, 26)]}                 # Crystal's STRENGTH boulder
# Maps whose scripts.inc and text.inc are written by hand (the generator writes the others' stub):
# B2F, where Sabrina comes out of Lugia's chamber the first time the player reaches its landing,
# and the chamber, where Lugia waits (the project owner, 2026-12-06).
SCRIPTED = {'WhirlIslands_B2F', 'WhirlIslands_LugiaChamber'}
SABRINA_DOOR = (7, 25)                                          # the chamber's opening, Crystal's warp
LANDING = [(x, y) for y in (26, 27) for x in range(6, 10)]      # the floor in front of it
LUGIA_AT = (9, 5)                                               # Crystal's, in the pool


def scene_objects(layout: str, ground: set[tuple[int, int]]) -> tuple[list[dict], list[dict]]:
    """The scripted objects and triggers of SCRIPTED maps."""
    def person(local, gfx, x, y, elevation, script, flag):
        return {"local_id": local, "type": "object", "graphics_id": gfx, "x": x, "y": y, "elevation": elevation,
                "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0, "movement_range_y": 0,
                "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0", "script": script,
                "flag": flag}
    if layout == 'WhirlIslands_B2F':
        assert all(p in ground for p in LANDING), 'the landing moved'
        return ([person('LOCALID_WHIRL_ISLANDS_SABRINA', 'OBJ_EVENT_GFX_SABRINA', *SABRINA_DOOR, 3, '0x0', 'FLAG_TEMP_1')],
                [{"type": "trigger", "x": x, "y": y, "elevation": 3, "var": "VAR_MAP_SCENE_WHIRL_ISLANDS_B2F",
                  "var_value": "0", "script": "WhirlIslands_B2F_EventScript_Sabrina"} for x, y in LANDING])
    if layout == 'WhirlIslands_LugiaChamber':
        assert LUGIA_AT in ground, 'Lugia is not in the pool'
        return ([person('LOCALID_WHIRL_ISLANDS_LUGIA', 'OBJ_EVENT_GFX_LUGIA', *LUGIA_AT, 1,
                        'WhirlIslands_LugiaChamber_EventScript_Lugia', 'FLAG_TEMP_2')], [])   # shown by its OnTransition
    return [], []


def map_const(name: str) -> str:
    return 'MAP_' + re.sub(r'(?<=[a-z])(?=[A-Z])', '_', name).upper()


def camel(name: str) -> str:
    return ''.join(w.capitalize() for w in name.split('_'))


def item_script(layout: str, item: str) -> str:
    return f"{layout.replace('_', '')}{camel(item)}_EventScript_Item"


def item_flag(layout: str, item: str) -> str:
    return f"FLAG_ITEM_{map_const(layout)[4:]}_{item}"


def crystal_warp_list(cmap: str) -> list[tuple[int, int, str, int]]:
    return [(int(x), int(y), dest, int(n)) for x, y, dest, n in
            re.findall(r'warp_event\s+(\d+),\s+(\d+), (\w+), (\d+)', read(f'{CRYSTAL}/maps/{cmap}.asm'))]


def dest_layout(crystal_const: str) -> str:
    if crystal_const == 'ROUTE_41':
        return 'Route41'
    part = crystal_const.removeprefix('WHIRL_ISLAND_')
    return 'WhirlIslands_' + {'LUGIA_CHAMBER': 'LugiaChamber', 'CAVE': 'Cave'}.get(part, part)


def whirl_islands_events(open_cells: dict[str, set[tuple[int, int]]]) -> None:
    for layout, (cmap, _, _) in FLOORS.items():
        ground = open_cells[layout]
        objects = []
        for x, y, item in ITEMS.get(layout, []):
            assert (x, y) in ground, ('item in rock', layout, x, y)
            objects.append({"type": "object", "graphics_id": "OBJ_EVENT_GFX_ITEM_BALL", "x": x, "y": y, "elevation": 3,
                            "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0, "movement_range_y": 0,
                            "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0",
                            "script": item_script(layout, item), "flag": item_flag(layout, item)})
        for x, y in BOULDERS_AT.get(layout, []):
            assert (x, y) in ground, ('boulder in rock', layout, x, y)
            objects.append({"type": "object", "graphics_id": "OBJ_EVENT_GFX_PUSHABLE_BOULDER", "x": x, "y": y,
                            "elevation": 3, "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0,
                            "movement_range_y": 0, "trainer_type": "TRAINER_TYPE_NONE",
                            "trainer_sight_or_berry_tree_id": "0", "script": "EventScript_StrengthBoulder", "flag": "0"})
        extra, triggers = scene_objects(layout, ground)
        objects += extra
        m = {"id": map_const(layout), "name": layout, "layout": layout_id(layout), "music": "MUS_UNION_CAVE",
             "region_map_section": "MAPSEC_WHIRL_ISLANDS", "requires_flash": False, "weather": "WEATHER_NONE",
             "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": False, "allow_escaping": True,
             "allow_running": False, "show_map_name": layout.split('_')[1] in ('NW', 'NE', 'SW', 'SE'),
             "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
             "object_events": objects,
             "warp_events": [{"x": x, "y": y, "elevation": 3, "dest_map": map_const(dest_layout(dest)),
                              "dest_warp_id": str(n - 1)} for x, y, dest, n in crystal_warp_list(cmap)],
             "coord_events": triggers, "bg_events": []}
        d = os.path.join(GAME, 'data/maps', layout)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'map.json'), 'w') as fh:
            json.dump(m, fh, indent=2)
            fh.write('\n')
        if layout not in SCRIPTED:
            with open(os.path.join(d, 'scripts.inc'), 'w') as fh:
                fh.write(f'{layout}_MapScripts::\n\t.byte 0\n')
    p = os.path.join(GAME, 'data/maps/map_groups.json')
    mg = json.load(open(p))
    for layout in FLOORS:
        if layout not in mg[GROUP]:
            mg[GROUP].append(layout)
    with open(p, 'w') as fh:
        json.dump(mg, fh, indent=2)
        fh.write('\n')
    # Route 41: the four mounds' doors (gen route41 draws them), Crystal's warp order
    p = os.path.join(GAME, 'data/maps/Route41/map.json')
    r41 = json.load(open(p))
    r41['warp_events'] = [{"x": x, "y": y, "elevation": 3, "dest_map": map_const(dest_layout(dest)),
                           "dest_warp_id": str(n - 1)} for x, y, dest, n in crystal_warp_list('Route41')]
    with open(p, 'w') as fh:
        json.dump(r41, fh, indent=2)
        fh.write('\n')
    print('wrote', len(FLOORS), 'map.json files and Route41\'s warps')
