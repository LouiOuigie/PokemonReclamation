"""Dark Cave generator: Crystal's two maps, the Violet entrance and the Blackthorn entrance."""
import json, os
from collections.abc import Sequence
from gen.common import layout_entry, layouts_json_upsert, write_layout_bins
from gen.route27 import add_to_group, warp
from gen.route45 import item, obj
from gen.unioncave import ROCK_TOP, SOLID, cave_floor
from gen.whirlislands import LETTERS
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_dark_cave

# Crystal's maps cell for cell (Crystal (x, y) is our (x, y)), drawn as the Union Cave is. Lit, as
# every Johto cave here is (Johto has no FLASH to give). The Violet entrance's mouths: Route 31
# (a small pocket on foot, the rest by SURF), Route 46's upper half, and the Blackthorn entrance by
# a cave door across the lake; the Blackthorn entrance's: Route 45's top and, down one-way ledges,
# the Violet entrance. Crystal fills the Violet entrance's empty south-west with floor-coloured
# blocks: VOID makes them rock.
VIOLET, BLACKTHORN = 'DarkCave_VioletEntrance', 'DarkCave_BlackthornEntrance'
MAP_ID = {VIOLET: 'MAP_DARK_CAVE_VIOLET_ENTRANCE', BLACKTHORN: 'MAP_DARK_CAVE_BLACKTHORN_ENTRANCE'}
CRYSTAL_MAP = {VIOLET: 'DarkCaveVioletEntrance', BLACKTHORN: 'DarkCaveBlackthornEntrance'}
VOID = {VIOLET: [(x, y) for x in range(40) for y in range(36) if x in (0, 39) or y in (0, 34, 35) or (y >= 16 and x <= 28)],
        BLACKTHORN: []}
WARPS = {
    VIOLET: [(3, 15, 'MAP_ROUTE31', 1), (17, 1, MAP_ID[BLACKTHORN], 1), (35, 33, 'MAP_ROUTE46', 2)],
    BLACKTHORN: [(23, 3, 'MAP_ROUTE45', 0), (3, 25, MAP_ID[VIOLET], 1)],
}
ITEMS = {       # Crystal's; its TM13 SNORE is no TM in FireRed (TM13 is ICE BEAM, Pryce's): TM42 FACADE
    VIOLET: [(6, 8, 'POTION'), (36, 22, 'FULL_HEAL'), (35, 9, 'HYPER_POTION'), (30, 28, 'DIRE_HIT')],
    BLACKTHORN: [(21, 24, 'REVIVE'), (7, 22, 'TM42')],
}
ROCKS = {VIOLET: [(16, 14), (27, 6), (7, 14), (36, 31)], BLACKTHORN: []}     # ROCK SMASH
PEOPLE = {VIOLET: [], BLACKTHORN: [('ROCKER', 7, 3, 'Pharmacist', 'LOOK_AROUND')]}   # Crystal's BLACKGLASSES man
LEAF = (10, 2)              # a quiet corner by the pool, off every path through the cave
HIDDEN = {VIOLET: [(26, 3, 'ELIXIR', 'FLAG_HIDDEN_ITEM_DARK_CAVE_ELIXIR')], BLACKTHORN: []}


def gen_dark_cave(argv: Sequence[str] = ()) -> None:
    """Generate game/data/layouts/DarkCave_* (General + Cave tilesets) and their map.json."""
    for layout, cmap in CRYSTAL_MAP.items():
        rows, ground = cave_floor(layout, cmap, [], [], walls=VOID[layout])
        print(layout, '\n   ' + ''.join(str(x % 10) for x in range(len(rows[0]))))
        for y, row in enumerate(rows):
            print(f'{y:2} ' + ''.join(LETTERS.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
        lid = 'LAYOUT_' + MAP_ID[layout][4:]
        write_layout_bins(layout, rows, [SOLID | ROCK_TOP] * 4)
        layouts_json_upsert([layout_entry(layout, lid, rows, 'gTileset_General', 'gTileset_Cave')])
        objects = [item('DarkCave', x, y, name) for x, y, name in ITEMS[layout]]
        # A smashed rock is hidden by its flag; with none it comes back as soon as it scrolls off screen.
        # Temporary flags are cleared on entering the map, so the rocks return then, as FireRed's do.
        objects += [obj('ROCK_SMASH_ROCK', x, y, 'EventScript_RockSmash', flag=f'FLAG_TEMP_{0x11 + i:X}')
                    for i, (x, y) in enumerate(ROCKS[layout])]
        objects += [obj(gfx, x, y, f'{layout}_EventScript_{name}', move) for gfx, x, y, name, move in PEOPLE[layout]]
        if layout == VIOLET:              # LEAF's second battle (scripts.inc); hidden by the map's script until it is due
            objects.append(obj('GREEN_NORMAL', *LEAF, f'{layout}_EventScript_Leaf', 'LOOK_AROUND', flag='FLAG_TEMP_5')
                           | {"local_id": "LOCALID_DARK_CAVE_LEAF"})
        else:                             # the Masters League: SIDNEY, from HOENN
            objects.append({"local_id": "LOCALID_HOENN_SIDNEY"}
                           | obj('SIDNEY', 20, 5, f'{layout}_EventScript_Sidney', flag='FLAG_TEMP_5'))
        for o in objects:
            assert (o['x'], o['y']) in ground, ('object in rock', o['x'], o['y'], o['script'])
        hidden = [{"type": "hidden_item", "x": x, "y": y, "elevation": 3, "item": 'ITEM_' + name, "flag": flag,
                   "quantity": 1, "underfoot": False} for x, y, name, flag in HIDDEN[layout]]
        m = {"id": MAP_ID[layout], "name": layout, "layout": lid, "music": "MUS_DARK_CAVE",
             "region_map_section": "MAPSEC_DARK_CAVE", "requires_flash": False, "weather": "WEATHER_NONE",
             "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": True, "allow_escaping": True, "allow_running": True,
             "show_map_name": True, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
             "connections": None, "object_events": objects,
             "warp_events": [warp(*w) | {"elevation": 3} for w in WARPS[layout]], "coord_events": [], "bg_events": hidden}
        d = os.path.join(GAME, 'data/maps', layout)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'map.json'), 'w') as fh:
            json.dump(m, fh, indent=2)
            fh.write('\n')
        add_to_group(layout)
