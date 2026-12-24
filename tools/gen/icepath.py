"""Route 44's Ice Path generator: Crystal's five floors cell for cell."""
import json, os
from collections.abc import Sequence
from gen.common import layout_entry, layouts_json_upsert, write_layout_bins
from gen.unioncave import ICE, ROCK_TOP, SOLID, cave_floor
from gen.whirlislands import LETTERS, crystal_warp_list, item_flag, item_script, map_const
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_ice_path

# Crystal's Ice Path drawn like Union Cave (`unioncave.cave_floor`), with FireRed's Seafoam Islands
# tileset: its rock, rims, ladders, holes and exit mats sit at the same metatile numbers as the Cave
# tileset's, so the same drawing works, in ice colours. Crystal's ICE is Seafoam's sliding ice
# (MB_ICE), its PITs are holes (MB_FALL_WARP). On B1F four STRENGTH boulders fall through the holes
# to B2F (FireRed's own mechanism: the boulder's trainer_type holds the flag that, cleared, shows
# its twin below), where they stop the player's slides. B3F's rock is a ROCK SMASH rock. 1F's east
# mat leads out to Blackthorn City's Ice Path door.
FLOORS = {  # our layout: (Crystal map, down-ladder warps, up-ladder warps)
    'IcePath_1F': ('IcePath1F', [(37, 5), (37, 13)], []),
    'IcePath_B1F': ('IcePathB1F', [(17, 3), (11, 27)], [(3, 15), (5, 25)]),
    'IcePath_B2F_MahoganySide': ('IcePathB2FMahoganySide', [(9, 11)], [(17, 1)]),
    'IcePath_B2F_BlackthornSide': ('IcePathB2FBlackthornSide', [(3, 3)], [(3, 15)]),
    'IcePath_B3F': ('IcePathB3F', [], [(3, 5), (15, 5)]),
}
GROUP = 'gMapGroup_JohtoRoutes'
# Crystal's floor often runs to the map's edge, where FireRed would show the border: Seafoam's rock
# top, plain white like snow, so the cave looked open. Each floor has one more cell of rock all
# round, so the floor ends in a rim of blue rock with the snowy top beyond, as the Seafoam Islands
# do. Every coordinate below is Crystal's; `at` moves it onto the padded map.
PAD = 1


def at(x: int, y: int) -> tuple[int, int]:
    return x + PAD, y + PAD


ITEMS = {   # Crystal's item balls
    'IcePath_1F': [(31, 7, 'HM07'), (32, 23, 'PP_UP'), (35, 9, 'PROTEIN')],
    'IcePath_B1F': [(5, 35, 'IRON')],
    'IcePath_B2F_MahoganySide': [(8, 9, 'FULL_HEAL'), (0, 2, 'MAX_POTION')],
    'IcePath_B2F_BlackthornSide': [(8, 16, 'TM44')],
    'IcePath_B3F': [(5, 7, 'NEVER_MELT_ICE')],
}
HIDDEN = {  # Crystal's hidden items: (x, y, item, flag)
    'IcePath_B1F': [(17, 30, 'MAX_POTION', 'FLAG_HIDDEN_ITEM_ICE_PATH_B1F_MAX_POTION')],
    'IcePath_B2F_MahoganySide': [(0, 17, 'CARBOS', 'FLAG_HIDDEN_ITEM_ICE_PATH_B2F_MAHOGANY_SIDE_CARBOS')],
    'IcePath_B2F_BlackthornSide': [(2, 10, 'ICE_HEAL', 'FLAG_HIDDEN_ITEM_ICE_PATH_B2F_BLACKTHORN_SIDE_ICE_HEAL')],
}
# B1F's boulders (Crystal's) and the B2F boulder each one becomes after falling through its hole.
# A fallen B1F boulder's own flag (FLAG_HIDE_ICE_PATH_B1F_BOULDER_n) keeps it gone from B1F.
BOULDERS_B1F = [(11, 7), (7, 8), (8, 9), (17, 7)]
BOULDERS_B2F = [(11, 3), (4, 7), (3, 12), (12, 13)]
ROCK_B3F = (6, 6)


def layout_id(layout: str) -> str:
    return 'LAYOUT_' + map_const(layout)[4:]


def boulder_flag(i: int) -> str:
    return f'FLAG_HIDE_ICE_PATH_B2F_BOULDER_{i + 1}'


def objects(layout: str, ground: set[tuple[int, int]]) -> list[dict]:
    def obj(gfx, x, y, script, flag='0', trainer_type='TRAINER_TYPE_NONE', local=None):
        x, y = at(x, y)
        assert (x, y) in ground, ('object in rock', layout, x, y)
        o = {"type": "object", "graphics_id": gfx, "x": x, "y": y, "elevation": 3,
             "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0, "movement_range_y": 0,
             "trainer_type": trainer_type, "trainer_sight_or_berry_tree_id": "0", "script": script, "flag": flag}
        return ({"local_id": local} | o) if local else o
    out = [obj('OBJ_EVENT_GFX_ITEM_BALL', x, y, item_script(layout, item), item_flag(layout, item))
           for x, y, item in ITEMS.get(layout, [])]
    if layout == 'IcePath_1F':       # the Masters League: GLACIA, from HOENN
        out.append(obj('OBJ_EVENT_GFX_GLACIA', 26, 2, 'IcePath_1F_EventScript_Glacia', 'FLAG_TEMP_1', local='LOCALID_HOENN_GLACIA'))
    if layout == 'IcePath_B1F':      # trainer_type: the flag that, cleared, shows the twin on B2F
        out += [obj('OBJ_EVENT_GFX_PUSHABLE_BOULDER', x, y, 'EventScript_StrengthBoulder',
                    f'FLAG_HIDE_ICE_PATH_B1F_BOULDER_{i + 1}', boulder_flag(i),
                    f'LOCALID_ICE_PATH_B1F_BOULDER_{i + 1}') for i, (x, y) in enumerate(BOULDERS_B1F)]
    if layout == 'IcePath_B2F_MahoganySide':
        out += [obj('OBJ_EVENT_GFX_PUSHABLE_BOULDER', x, y, 'EventScript_StrengthBoulder', boulder_flag(i))
                for i, (x, y) in enumerate(BOULDERS_B2F)]
    if layout == 'IcePath_B3F':
        out.append(obj('OBJ_EVENT_GFX_ROCK_SMASH_ROCK', *ROCK_B3F, 'EventScript_RockSmash', 'FLAG_TEMP_11'))  # a flag, or it comes back
    return out


def dest_layout(crystal_const: str) -> str:
    part = crystal_const.removeprefix('ICE_PATH_')
    return {'ROUTE_44': 'Route44', 'BLACKTHORN_CITY': 'BlackthornCity', '1F': 'IcePath_1F', 'B1F': 'IcePath_B1F', 'B3F': 'IcePath_B3F',
            'B2F_MAHOGANY_SIDE': 'IcePath_B2F_MahoganySide',
            'B2F_BLACKTHORN_SIDE': 'IcePath_B2F_BlackthornSide'}[part]


def gen_ice_path(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/IcePath_* (General + Seafoam Islands tilesets) and their
    map.json (warps, items, boulders, the rock), from Crystal's collision; and map_groups.json."""
    for layout, (cmap, downs, ups) in FLOORS.items():
        rows, ground = cave_floor(layout, cmap, downs, ups, pad=PAD)
        print(layout)
        for row in rows:
            print(''.join('_' if b & 0x3FF == ICE else LETTERS.get(b & 0x3FF, '#') for b in row))
        write_layout_bins(layout, rows, [SOLID | ROCK_TOP] * 4)
        layouts_json_upsert([layout_entry(layout, layout_id(layout), rows, 'gTileset_General', 'gTileset_SeafoamIslands')])
        warps = crystal_warp_list(cmap)          # Crystal's warps in Crystal's order (warp ids)
        m = {"id": map_const(layout), "name": layout, "layout": layout_id(layout), "music": "MUS_DARK_CAVE",
             "region_map_section": "MAPSEC_ICE_PATH", "requires_flash": False, "weather": "WEATHER_NONE",
             "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": False, "allow_escaping": True, "allow_running": True,
             "show_map_name": layout == 'IcePath_1F', "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
             "connections": None, "object_events": objects(layout, ground),
             "warp_events": [{"x": at(x, y)[0], "y": at(x, y)[1], "elevation": 3, "dest_map": map_const(dest_layout(dest)),
                              "dest_warp_id": str(n - 1)} for x, y, dest, n in warps],
             "coord_events": [],
             "bg_events": [{"type": "hidden_item", "x": at(x, y)[0], "y": at(x, y)[1], "elevation": 3, "item": 'ITEM_' + item, "flag": flag,
                            "quantity": 1, "underfoot": False} for x, y, item, flag in HIDDEN.get(layout, [])]}
        d = os.path.join(GAME, 'data/maps', layout)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'map.json'), 'w') as fh:
            json.dump(m, fh, indent=2)
            fh.write('\n')
        if layout != 'IcePath_1F':          # 1F's scripts are written by hand (the boulders)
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
