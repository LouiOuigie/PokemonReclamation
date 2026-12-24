"""The Dragon's Den and the Dragon Shrine generator: Crystal's three maps cell for cell."""
import json, os
from collections.abc import Sequence
from gen.common import layout_entry, layouts_json_upsert, write_layout_bins
from gen.unioncave import RIM, ROCK_TOP, SOLID, cave_floor
from gen.whirlislands import LETTERS, crystal_warp_list, item_flag, item_script, map_const
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_dragons_den

# The Den is drawn like the Whirl Islands (`unioncave.cave_floor`, General + Cave tilesets). 1F is
# Crystal's two small rooms joined by a ladder. Crystal draws B1F with its outdoor tileset (a lake
# in the dark, the shrine a house on an island); here it is a cave lake: its buoys are open water, its trees
# rock, its whirlpool water, and the shrine's door is an opening in a block of rock. The shrine
# itself is a wooden room like Sprout Tower's (`ecruteak.tower_room`, Building + Pewter Gym).
FLOORS = {  # our layout: (Crystal map, down-ladder warps, up-ladder warps)
    'DragonsDen_1F': ('DragonsDen1F', [(3, 3)], [(5, 13)]),
    'DragonsDen_B1F': ('DragonsDenB1F', [], []),
}
B1F_REMAP = {'BUOY': 'WATER', 'HEADBUTT_TREE': 'WALL', 'WHIRLPOOL': 'WATER', 'DOOR': 'CAVE'}
SHRINE = 'DragonShrine'
GROUP = 'gMapGroup_JohtoRoutes'
ITEMS = {'DragonsDen_B1F': [(35, 16, 'DRAGON_FANG'), (30, 4, 'CALCIUM'), (5, 20, 'MAX_ELIXIR')]}
HIDDEN = {'DragonsDen_B1F': [(33, 29, 'REVIVE'), (21, 17, 'MAX_POTION'), (31, 15, 'MAX_ELIXIR')]}
SIGN = (18, 24)                             # "DRAGON SHRINE", before the shrine's island
DEST = {'BLACKTHORN_CITY': 'BlackthornCity', 'DRAGONS_DEN_1F': 'DragonsDen_1F',
        'DRAGONS_DEN_B1F': 'DragonsDen_B1F', 'DRAGON_SHRINE': SHRINE}
CITY_DEN_WARP = 7                           # BlackthornCity's 8th warp (Crystal's), at the mound


def obj(gfx: str, x: int, y: int, script: str, flag: str = '0', move: str = 'MOVEMENT_TYPE_FACE_DOWN',
        trainer: bool = False, sight: int = 0, local: str | None = None, wander: int = 0) -> dict:
    o = {"type": "object", "graphics_id": gfx, "x": x, "y": y, "elevation": 3, "movement_type": move,
         "movement_range_x": wander, "movement_range_y": wander,
         "trainer_type": 'TRAINER_TYPE_NORMAL' if trainer else 'TRAINER_TYPE_NONE',
         "trainer_sight_or_berry_tree_id": str(sight), "script": script, "flag": flag}
    return ({"local_id": local} | o) if local else o


def objects(layout: str) -> list[dict]:
    out = [obj('OBJ_EVENT_GFX_ITEM_BALL', x, y, item_script(layout, item), item_flag(layout, item))
           for x, y, item in ITEMS.get(layout, [])]
    if layout == 'DragonsDen_B1F':          # Crystal's trainers, and Silver training once the badge is won
        out.append(obj('OBJ_EVENT_GFX_SILVER', 20, 23, 'DragonsDen_B1F_EventScript_Silver', 'FLAG_TEMP_1',
                       'MOVEMENT_TYPE_WANDER_AROUND', wander=2))
        out += [obj('OBJ_EVENT_GFX_COOLTRAINER_M', 20, 8, 'DragonsDen_B1F_EventScript_Darin', move='MOVEMENT_TYPE_FACE_UP', trainer=True, sight=4),
                obj('OBJ_EVENT_GFX_COOLTRAINER_F', 8, 8, 'DragonsDen_B1F_EventScript_Cara', trainer=True, sight=3),
                obj('OBJ_EVENT_GFX_LITTLE_GIRL', 4, 17, 'DragonsDen_B1F_EventScript_Lea', move='MOVEMENT_TYPE_FACE_RIGHT', trainer=True, sight=1),
                obj('OBJ_EVENT_GFX_LITTLE_GIRL', 4, 18, 'DragonsDen_B1F_EventScript_Pia', move='MOVEMENT_TYPE_FACE_RIGHT', trainer=True, sight=1)]
        # the Masters League: LANCE trains here once he is no longer Champion (the map's script shows him)
        out.append(obj('OBJ_EVENT_GFX_LANCE', 21, 30, 'DragonsDen_B1F_EventScript_Lance', 'FLAG_TEMP_3',
                       local='LOCALID_DRAGONS_DEN_LANCE', wander=1))
        out.append(obj('OBJ_EVENT_GFX_DRAKE', 26, 4, 'DragonsDen_B1F_EventScript_Drake', 'FLAG_TEMP_4', local='LOCALID_HOENN_DRAKE'))
    if layout == SHRINE:                    # the elders; Clair comes in during the test
        out += [obj('OBJ_EVENT_GFX_OLD_MAN_1', 5, 1, 'DragonShrine_EventScript_Elder1', local='LOCALID_DRAGON_SHRINE_ELDER'),
                obj('OBJ_EVENT_GFX_OLD_MAN_1', 2, 4, 'DragonShrine_EventScript_Elder2', move='MOVEMENT_TYPE_FACE_RIGHT'),
                obj('OBJ_EVENT_GFX_OLD_MAN_1', 7, 4, 'DragonShrine_EventScript_Elder3', move='MOVEMENT_TYPE_FACE_LEFT'),
                obj('OBJ_EVENT_GFX_CLAIR', 4, 8, '0x0', 'FLAG_HIDE_DRAGON_SHRINE_CLAIR', 'MOVEMENT_TYPE_FACE_UP',
                    local='LOCALID_DRAGON_SHRINE_CLAIR')]
    return out


def write_map(layout: str, cmap: str, layout_id: str, ground: set[tuple[int, int]] | None) -> None:
    objs = objects(layout)
    for o in objs:
        assert ground is None or (o['x'], o['y']) in ground, ('object in rock', layout, o['x'], o['y'])
    warps = [{"x": x, "y": y, "elevation": 3, "dest_map": map_const(DEST[dest]),
              "dest_warp_id": str(CITY_DEN_WARP if dest == 'BLACKTHORN_CITY' else n - 1)}
             for x, y, dest, n in crystal_warp_list(cmap)]
    bgs = [{"type": "hidden_item", "x": x, "y": y, "elevation": 3, "item": 'ITEM_' + item,
            "flag": f'FLAG_HIDDEN_ITEM_{map_const(layout)[4:]}_{item}', "quantity": 1, "underfoot": False}
           for x, y, item in HIDDEN.get(layout, [])]
    if layout == 'DragonsDen_B1F':
        bgs.append({"type": "sign", "x": SIGN[0], "y": SIGN[1], "elevation": 0,
                    "player_facing_dir": "BG_EVENT_PLAYER_FACING_ANY", "script": "DragonsDen_B1F_EventScript_ShrineSign"})
    m = {"id": map_const(layout), "name": layout, "layout": layout_id, "music": "MUS_DARK_CAVE",
         "region_map_section": "MAPSEC_DRAGONS_DEN", "requires_flash": False, "weather": "WEATHER_NONE",
         "map_type": "MAP_TYPE_INDOOR" if layout == SHRINE else "MAP_TYPE_UNDERGROUND",
         "allow_cycling": False, "allow_escaping": layout != SHRINE, "allow_running": True,
         "show_map_name": layout == 'DragonsDen_1F', "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
         "connections": None, "object_events": objs, "warp_events": warps, "coord_events": [], "bg_events": bgs}
    d = os.path.join(GAME, 'data/maps', layout)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')


def gen_dragons_den(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/DragonsDen_1F, _B1F (General + Cave) and DragonShrine
    (Building + Pewter Gym), their map.json (warps, items, trainers, the elders) and their place in
    map_groups.json. The scripts are written by hand."""
    from gen.common import tower_tiles_METATILE as T
    from gen.ecruteak import INTERIORS, tower_room
    for layout, (cmap, downs, ups) in FLOORS.items():
        rows, ground = cave_floor(layout, cmap, downs, ups, B1F_REMAP if layout.endswith('B1F') else None)
        # Crystal's B1F floor runs off the bottom edge (a dead end): past the edge the screen shows the
        # border's light rock top, which reads as more floor. The last row is the wall's foot instead.
        for x, b in enumerate(rows[-1]):
            if not b & SOLID and b >> 12 == 3:
                rows[-1][x] = SOLID | RIM['n']
                ground.discard((x, len(rows) - 1))
        print(layout)
        for row in rows:
            print(''.join(LETTERS.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
        write_layout_bins(layout, rows, [SOLID | ROCK_TOP] * 4)
        lid = 'LAYOUT_' + map_const(layout)[4:]
        layouts_json_upsert([layout_entry(layout, lid, rows, 'gTileset_General', 'gTileset_Cave')])
        write_map(layout, cmap, lid, ground)
    INTERIORS[SHRINE] = SHRINE                  # tower_room reads Crystal's map name from here
    rows = tower_room(SHRINE)
    write_layout_bins(SHRINE, rows, [T['TOWER_VOID'] | SOLID] * 4)
    layouts_json_upsert([layout_entry(SHRINE, 'LAYOUT_DRAGON_SHRINE', rows, 'gTileset_Building', 'gTileset_PewterGym')])
    write_map(SHRINE, SHRINE, 'LAYOUT_DRAGON_SHRINE', None)
    p = os.path.join(GAME, 'data/maps/map_groups.json')
    mg = json.load(open(p))
    for layout in [*FLOORS, SHRINE]:
        if layout not in mg[GROUP]:
            mg[GROUP].append(layout)
    with open(p, 'w') as fh:
        json.dump(mg, fh, indent=2)
        fh.write('\n')
