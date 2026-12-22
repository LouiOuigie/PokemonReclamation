"""Mt. Mortar generator: the four maps behind Route 42's three mouths."""
import json, os
from collections.abc import Sequence
from gen.common import layout_entry, layouts_json_upsert, write_layout_bins
from gen.route27 import add_to_group, warp
from gen.route45 import item, obj
from gen.unioncave import ROCK_TOP, SOLID, cave_floor
from gen.whirlislands import LETTERS
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_mt_mortar

# Crystal's four maps, cell for cell (Crystal (x, y) is our (x, y)), drawn as the Union Cave is.
# Part 1 (docs/mt-mortar-plan.md) opened what the left and right mouths reach; part 2 (2026-12-22)
# the middle mouth, the lake and its waterfall, 2F and B1F, so the later warps come after part 1's
# in each list. Two pairs of ladders join rooms on one level; the outside end is drawn as the way down.
OUT, IN, UP, DOWN = 'MtMortar_1F_Outside', 'MtMortar_1F_Inside', 'MtMortar_2F', 'MtMortar_B1F'
FLOORS = {  # our layout: (Crystal map, down-ladder warps, up-ladder warps)
    OUT: ('MountMortar1FOutside', [(17, 29), (7, 13), (33, 13)], []),
    IN: ('MountMortar1FInside', [(3, 19)], [(9, 9), (5, 39), (33, 41)]),
    UP: ('MountMortar2FInside', [(3, 5)], []),
    DOWN: ('MountMortarB1F', [], [(3, 3), (19, 29)]),
}
MAP_ID = {OUT: 'MAP_MT_MORTAR_1F_OUTSIDE', IN: 'MAP_MT_MORTAR_1F_INSIDE', UP: 'MAP_MT_MORTAR_2F', DOWN: 'MAP_MT_MORTAR_B1F'}
WARPS = {
    OUT: [(3, 33, 'MAP_ROUTE42', 2), (37, 33, 'MAP_ROUTE42', 3), (11, 21, MAP_ID[IN], 0), (29, 21, MAP_ID[IN], 1),
          (7, 13, MAP_ID[IN], 2), (33, 13, MAP_ID[IN], 3),
          (17, 33, 'MAP_ROUTE42', 4), (17, 5, MAP_ID[UP], 0), (17, 29, MAP_ID[DOWN], 1)],
    IN: [(11, 47, MAP_ID[OUT], 2), (29, 47, MAP_ID[OUT], 3), (5, 39, MAP_ID[OUT], 4), (33, 41, MAP_ID[OUT], 5),
         (3, 19, MAP_ID[DOWN], 0), (9, 9, MAP_ID[UP], 1)],
    UP: [(17, 33, MAP_ID[OUT], 7), (3, 5, MAP_ID[IN], 5)],
    DOWN: [(3, 3, MAP_ID[IN], 4), (19, 29, MAP_ID[OUT], 8)],
}
# Crystal's item balls (ELIXER is Gen 3's ELIXIR). 2F's TM40 DEFENSE CURL is not a TM in Gen 3: TM19
# GIGA DRAIN, found nowhere else in JOHTO, lies there instead (the agent's choice).
ITEMS = {
    OUT: [(13, 15, 'ETHER'), (31, 18, 'REVIVE')],
    IN: [(35, 38, 'ESCAPE_ROPE'), (10, 27, 'HYPER_POTION'), (35, 19, 'NUGGET'), (17, 17, 'ULTRA_BALL'),
         (16, 10, 'MAX_REVIVE'), (22, 20, 'MAX_POTION'), (8, 16, 'IRON')],
    UP: [(28, 22, 'MAX_POTION'), (2, 33, 'RARE_CANDY'), (19, 17, 'TM19'), (16, 5, 'DRAGON_SCALE'), (9, 11, 'ELIXIR'),
         (28, 5, 'ESCAPE_ROPE')],
    DOWN: [(29, 12, 'HYPER_POTION'), (4, 16, 'CARBOS'), (34, 24, 'FULL_RESTORE'), (32, 3, 'MAX_ETHER'), (21, 26, 'PP_UP')],
}
ITEM_PREFIX = {OUT: 'MtMortar', IN: 'MtMortar', UP: 'MtMortar2F', DOWN: 'MtMortarB1F'}      # flags and scripts are named by it
# Sprite, x, y, name, facing, sight. MILLER and MARKUS are Crystal's, at Crystal's cells; the rest are
# KIYO's followers (the project owner's side story, 2026-12-14). HANK and KIYO are only talked to.
PEOPLE = {
    OUT: [('BLACK_BELT', 8, 26, 'Goro', 'FACE_LEFT', 3), ('BLACK_BELT', 10, 14, 'Daiki', 'FACE_DOWN', 2),
          ('CRUSH_GIRL', 29, 13, 'Mika', 'FACE_RIGHT', 3)],
    IN: [('POKE_MANIAC', 33, 43, 'Miller', 'FACE_LEFT', 3), ('BLACK_BELT', 20, 43, 'Hank', 'FACE_DOWN', None),
         ('CRUSH_GIRL', 25, 37, 'Rena', 'FACE_LEFT', 4), ('HIKER', 11, 26, 'Denzo', 'FACE_DOWN', 2),
         ('BLACK_BELT', 16, 33, 'Takeo', 'FACE_UP', 1), ('COOLTRAINER_M', 14, 19, 'Shin', 'FACE_RIGHT', 2),
         ('COOLTRAINER_F', 25, 21, 'Aya', 'FACE_DOWN', 2), ('CRUSH_GIRL', 34, 18, 'Tomoe', 'FACE_LEFT', 2),
         ('BLACK_BELT', 23, 30, 'Benkei', 'FACE_RIGHT', 4), ('SCIENTIST', 24, 28, 'Markus', 'LOOK_AROUND', 3),
         ('BLACK_BELT', 25, 25, 'Kiyo', 'FACE_DOWN', None)],
    UP: [('SCIENTIST', 13, 26, 'Hugh', 'LOOK_AROUND', 2)],             # Crystal's, MARKUS's lost partner (drawn as he is)
    DOWN: [],                           # Crystal's KIYO (16,4) trains in the hall on 1F here
}
BOULDER = (21, 43)                      # Crystal's STRENGTH boulder: HANK pushes it two cells east
B1F_BOULDER = (9, 10)                   # Crystal's other one: pushed with STRENGTH, as FireRed's are


def gen_mt_mortar(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/MtMortar_* (General + Cave tilesets) and their map.json."""
    for layout, (cmap, downs, ups) in FLOORS.items():
        rows, ground = cave_floor(layout, cmap, downs, ups)
        print(layout, '\n   ' + ''.join(str(x % 10) for x in range(len(rows[0]))))
        for y, row in enumerate(rows):
            print(f'{y:2} ' + ''.join(LETTERS.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
        write_layout_bins(layout, rows, [SOLID | ROCK_TOP] * 4)
        layouts_json_upsert([layout_entry(layout, 'LAYOUT_' + MAP_ID[layout][4:], rows, 'gTileset_General', 'gTileset_Cave')])
        objects = [item(ITEM_PREFIX[layout], x, y, name) for x, y, name in ITEMS[layout]]
        objects += [obj(gfx, x, y, f'{layout}_EventScript_{name}', move, sight) for gfx, x, y, name, move, sight in PEOPLE[layout]]
        if layout == IN:
            objects.append(obj('PUSHABLE_BOULDER', *BOULDER, f'{IN}_EventScript_Boulder') | {"local_id": "LOCALID_MT_MORTAR_BOULDER"})
            for o in objects:
                if o['script'].endswith('_Hank'):
                    o['local_id'] = 'LOCALID_MT_MORTAR_HANK'
        if layout == DOWN:
            objects.append(obj('PUSHABLE_BOULDER', *B1F_BOULDER, 'EventScript_StrengthBoulder'))
        for o in objects:
            assert (o['x'], o['y']) in ground, ('object in rock', o['x'], o['y'], o['script'])
        hidden = [{"type": "hidden_item", "x": 25, "y": 22, "elevation": 3, "item": "ITEM_HYPER_POTION",
                   "flag": "FLAG_HIDDEN_ITEM_MT_MORTAR_HYPER_POTION", "quantity": 1, "underfoot": False}] if layout == OUT else []
        m = {"id": MAP_ID[layout], "name": layout, "layout": 'LAYOUT_' + MAP_ID[layout][4:], "music": "MUS_UNION_CAVE",
             "region_map_section": "MAPSEC_MT_MORTAR", "requires_flash": False, "weather": "WEATHER_NONE",
             "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": True, "allow_escaping": True, "allow_running": True,
             "show_map_name": layout == OUT, "floor_number": {UP: 2, DOWN: -1}.get(layout, 0), "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
             "connections": None, "object_events": objects,
             "warp_events": [warp(*w) | {"elevation": 3} for w in WARPS[layout]], "coord_events": [], "bg_events": hidden}
        d = os.path.join(GAME, 'data/maps', layout)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'map.json'), 'w') as fh:
            json.dump(m, fh, indent=2)
            fh.write('\n')
        add_to_group(layout)
