"""The League's reception gate and Crystal's Victory Road generator."""
import json, os
from collections.abc import Sequence
from gen.common import SOLID, WALK, layout_entry, layouts_json_upsert, load, write_layout_bins
from gen.route27 import add_to_group, obj, trigger, warp
from tbd import GAME

# ---------------------------------------------------------------------------------------------
# gen_victory_road_gate

# Crystal's reception gate is one room with four doors: south to Route 26, north to Victory Road,
# east to Route 22 and west to Mt. Silver. Ours is FireRed's own League gate room
# (Route22_NorthEntrance, 15x12: door north, mat south) a column wider on each side, with the east
# doorway of FireRed's east-west gates (Saffron's) set in its east wall. An officer stands before
# that doorway until Kanto opens (ADR 0011); it leads to Kanto's own League gate on Route 22
# (gen_kanto_league_gate). The west doorway, its mirror, leads to Route 28 and Mt. Silver: an officer
# stands there until the Masters League is won.
EAST_DOOR_ROWS = (5, 6, 7)
EAST_DOOR = ((0x2EE, 0x2D3), (0x2DA, 0x2DB), (0x2E2, 0x2E3))     # doorway cell, frame; Saffron's gate, rows 4-6
WEST_DOOR = ((0x2D1, 0x2D0), (0x2D9, 0x2D8), (0x2E1, 0x2E0))     # rows 4-6 again, the west side
FILL = 0x008                                                        # beside the room, as Saffron's gate


def gen_victory_road_gate(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/VictoryRoadGate (Building + GenericBuilding2) and its map.json."""
    src = load('Route22_NorthEntrance', 15)
    rows = [[FILL | SOLID] + r + [FILL | SOLID] for r in src]
    for y, (cell, frame) in zip(EAST_DOOR_ROWS, EAST_DOOR):
        rows[y][15] = cell | WALK
        rows[y][16] = frame | SOLID
    for y, (cell, frame) in zip(EAST_DOOR_ROWS, WEST_DOOR):
        rows[y][1] = cell | WALK
        rows[y][0] = frame | SOLID
    write_layout_bins('VictoryRoadGate', rows, [FILL | SOLID] * 4)
    layouts_json_upsert([layout_entry('VictoryRoadGate', 'LAYOUT_VICTORY_ROAD_GATE', rows, 'gTileset_Building', 'gTileset_GenericBuilding2')])
    officer = lambda x, y, script, move, local: obj('POLICEMAN', x, y, script, move) | {"local_id": local}
    m = {"id": "MAP_VICTORY_ROAD_GATE", "name": "VictoryRoadGate", "layout": "LAYOUT_VICTORY_ROAD_GATE",
         "music": "MUS_VICTORY_ROAD", "region_map_section": "MAPSEC_ROUTE_26", "requires_flash": False,
         "weather": "WEATHER_NONE", "map_type": "MAP_TYPE_INDOOR", "allow_cycling": False, "allow_escaping": False,
         "allow_running": True, "show_map_name": False, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
         "connections": None,
         "object_events": [
             officer(6, 8, 'VictoryRoadGate_EventScript_Officer', 'FACE_RIGHT', 'LOCALID_VICTORY_ROAD_GATE_OFFICER'),
             officer(14, 6, 'VictoryRoadGate_EventScript_EastOfficer', 'FACE_LEFT', 'LOCALID_VICTORY_ROAD_GATE_EAST_OFFICER')
             | {"flag": "FLAG_HIDE_KANTO_BLOCKERS"},
             officer(2, 6, 'VictoryRoadGate_EventScript_WestOfficer', 'FACE_RIGHT', 'LOCALID_VICTORY_ROAD_GATE_WEST_OFFICER')
             | {"flag": "FLAG_TEMP_2"}],
         # the south mat (to Route 26's gate door), then the north door (Victory Road's south mouth)
         "warp_events": [warp(x, 10, 'MAP_ROUTE26', 2) for x in (7, 8, 9)] + [warp(8, 1, 'MAP_VICTORY_ROAD_JOHTO', 0), warp(1, 6, 'MAP_ROUTE28', 0),
                                                                              warp(15, 6, 'MAP_ROUTE22_NORTH_ENTRANCE', 4)],
         # the cells either side of the east officer: nobody slips past him
         "coord_events": [trigger(14, y, 'VAR_KANTO_OPEN', 0, 'VictoryRoadGate_EventScript_EastOfficerStops') for y in (5, 7)]
         + [trigger(2, y, 'VAR_TEMP_2', 1, 'VictoryRoadGate_EventScript_WestOfficerStops') for y in (5, 7)],
         "bg_events": []}
    d = os.path.join(GAME, 'data/maps/VictoryRoadGate')
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group('VictoryRoadGate')


# ---------------------------------------------------------------------------------------------
# gen_kanto_league_gate

# Kanto's League gate (Route22_NorthEntrance, FireRed's) gets the same west doorway, a column wider on that
# side: through it lies Johto's gate (its east door), and beyond that Route 28 and Mt. Silver. So every
# cell of FireRed's room is one to the right. The map's script draws wall over the doorway until Kanto
# is open again (VAR_KANTO_OPEN), so the Kanto campaign sees FireRed's room.
def gen_kanto_league_gate(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/KantoLeagueGate and move Route22_NorthEntrance's events onto it."""
    rows = [[FILL | SOLID] + r for r in load('Route22_NorthEntrance', 15)]
    for y, (cell, frame) in zip(EAST_DOOR_ROWS, WEST_DOOR):
        rows[y][1] = cell | WALK
        rows[y][0] = frame | SOLID
    write_layout_bins('KantoLeagueGate', rows, [FILL | SOLID] * 4)
    layouts_json_upsert([layout_entry('KantoLeagueGate', 'LAYOUT_KANTO_LEAGUE_GATE', rows, 'gTileset_Building', 'gTileset_GenericBuilding2')])
    p = os.path.join(GAME, 'data/maps/Route22_NorthEntrance/map.json')
    d = json.load(open(p))
    if d['layout'] != 'LAYOUT_KANTO_LEAGUE_GATE':
        d['layout'] = 'LAYOUT_KANTO_LEAGUE_GATE'
        for e in d['object_events'] + d['warp_events'] + d['coord_events'] + d['bg_events']:
            e['x'] += 1
        d['warp_events'].append(warp(1, 6, 'MAP_VICTORY_ROAD_GATE', 5))
        with open(p, 'w') as fh:
            json.dump(d, fh, indent=2)
            fh.write('\n')


# ---------------------------------------------------------------------------------------------
# gen_victory_road_johto

# Crystal's Victory Road (20x72, one map: three levels joined by ladders, and a pit from the top
# level back down), drawn as the Union Cave is, with a cell of rock all round (PAD: Crystal's floor
# runs to its west edge), so every Crystal (x, y) is our (x + 1, y + 1). It is the cave between the
# League's gate and the Indigo Plateau; FireRed's own Victory Road is another map (VictoryRoad_1F..3F).
# Crystal draws open ground outside both mouths (rows 0-4 and 69-71): rock here. The south mouth is
# the gate's north door; the north mouth comes out on Route 23 below the Plateau, by a mouth of
# its own (gen_plateau_mouth).
# Crystal has no trainers; these seven are ours (ADR 0009's Victory Road step, 54-56). GOLD waits
# out of sight below the north mouth (FLAG_HIDE_VICTORY_ROAD_GOLD) for his battle there.
PAD = 1
VR = 'VictoryRoad_Johto'
VR_DOWNS = [(1, 35), (13, 17), (17, 19)]
VR_UPS = [(1, 49), (13, 31), (17, 33)]
VR_OUTSIDE = [(x, y) for x in range(20) for y in (0, 1, 2, 3, 4, 69, 70, 71)]
VR_ITEMS = [(3, 28, 'TM26'), (12, 48, 'MAX_REVIVE'), (18, 29, 'FULL_RESTORE'), (15, 48, 'FULL_HEAL'), (7, 38, 'HP_UP')]
VR_HIDDEN = [(3, 29, 'MAX_POTION'), (3, 65, 'FULL_HEAL')]
# our cells (already padded): sprite, x, y, script name, facing, sight
VR_TRAINERS = [
    ('COOLTRAINER_M', 6, 58, 'Vince', 'FACE_UP', 1),  # off the one-tile link to the League door (8,57): see 5a927b617
    ('COOLTRAINER_F', 12, 54, 'Tessa', 'FACE_LEFT', 4),
    ('BLACK_BELT', 12, 29, 'Rowan', 'FACE_DOWN', 2),
    ('YOUNGSTER', 15, 37, 'Oswin', 'FACE_UP', 3),
    ('COOLTRAINER_M', 12, 40, 'Marcus', 'FACE_LEFT', 3),
    ('COOLTRAINER_F', 14, 15, 'Nadia', 'FACE_DOWN', 3),
    ('HIKER', 4, 11, 'Oscar', 'FACE_RIGHT', 1),  # sight 1: a step to (5,11) would shut the one-tile way (lint)
]
VR_GOLD = (14, 12)
VR_GOLD_TRIGGERS = [(13, 9), (14, 9)]             # Crystal's (12,8) (13,8), where Silver stops the player
VR_DEST = {'VICTORY_ROAD_GATE': ('MAP_VICTORY_ROAD_GATE', 3), 'ROUTE_23': ('MAP_ROUTE23', 4)}     # Route 23's fifth warp: gen_plateau_mouth


def gen_victory_road_johto(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/VictoryRoad_Johto (General + Cave tilesets) and its map.json."""
    from gen.route45 import item
    from gen.unioncave import ROCK_TOP, cave_floor
    from gen.whirlislands import LETTERS, crystal_warp_list
    rows, ground = cave_floor(VR, 'VictoryRoad', VR_DOWNS, VR_UPS, pad=PAD, walls=VR_OUTSIDE)
    for row in rows:
        print(''.join(LETTERS.get(b & 0x3FF, '~' if b >> 12 == 1 else '#') for b in row))
    write_layout_bins(VR, rows, [SOLID | ROCK_TOP] * 4)
    layouts_json_upsert([layout_entry(VR, 'LAYOUT_VICTORY_ROAD_JOHTO', rows, 'gTileset_General', 'gTileset_Cave')])
    objects = [item('VictoryRoadJohto', x + PAD, y + PAD, name) for x, y, name in VR_ITEMS]
    objects += [obj(gfx, x, y, f'{VR}_EventScript_{name}', move, sight) for gfx, x, y, name, move, sight in VR_TRAINERS]
    objects.append(obj('GOLD', *VR_GOLD, '0x0', 'FACE_UP', flag='FLAG_HIDE_VICTORY_ROAD_GOLD') | {"local_id": "LOCALID_VICTORY_ROAD_GOLD"})
    for o in objects:
        assert (o['x'], o['y']) in ground, ('object in rock', o['x'], o['y'], o['script'])
    warps = []
    for x, y, dest, n in crystal_warp_list('VictoryRoad'):
        dest_map, dest_warp = VR_DEST.get(dest, ('MAP_VICTORY_ROAD_JOHTO', n - 1))
        warps.append(warp(x + PAD, y + PAD, dest_map, dest_warp) | {"elevation": 3})
    bgs = [{"type": "hidden_item", "x": x + PAD, "y": y + PAD, "elevation": 3, "item": 'ITEM_' + name,
            "flag": f'FLAG_HIDDEN_ITEM_VICTORY_ROAD_JOHTO_{name}', "quantity": 1, "underfoot": False} for x, y, name in VR_HIDDEN]
    m = {"id": "MAP_VICTORY_ROAD_JOHTO", "name": VR, "layout": "LAYOUT_VICTORY_ROAD_JOHTO", "music": "MUS_VICTORY_ROAD",
         "region_map_section": "MAPSEC_VICTORY_ROAD_JOHTO", "requires_flash": False, "weather": "WEATHER_NONE",
         "map_type": "MAP_TYPE_UNDERGROUND", "allow_cycling": True, "allow_escaping": True, "allow_running": True,
         "show_map_name": True, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
         "object_events": objects, "warp_events": warps,
         "coord_events": [trigger(x, y, 'VAR_MAP_SCENE_VICTORY_ROAD_JOHTO', 0, f'{VR}_EventScript_Gold{side}')
                          for (x, y), side in zip(VR_GOLD_TRIGGERS, ('Left', 'Right'))],
         "bg_events": bgs}
    d = os.path.join(GAME, 'data/maps', VR)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group(VR)


# ---------------------------------------------------------------------------------------------
# gen_plateau_mouth

# Johto's Victory Road comes out below the Indigo Plateau by a mouth of its own (the project
# owner's idea, 2026-12-08), not by FireRed's cave door, which stays Kanto's: a door in the rock
# face right of the Plateau's steps, at the top of Route 23, (15,0), the player in front of it at
# (15,1). Route 23's layout is not changed: the face is plain rock in FireRed's file, and the map's
# script puts the door tile there on loading, from the Theft on (so the Kanto campaign has no cave
# there). Route 23 is FireRed's hand-drawn map, so this adds the warp and the guard to its map.json
# in place; run again, it changes nothing.
R23_MOUTH = (15, 0)


def gen_plateau_mouth(argv: Sequence[str] = ()) -> None:
    """Add Johto's Victory Road mouth (its warp) and the guard at Kanto's cave door to Route 23."""
    p = os.path.join(GAME, 'data/maps/Route23/map.json')
    text = open(p).read()
    d = json.loads(text)
    d['warp_events'] = [w for w in d['warp_events'] if w['dest_map'] != 'MAP_VICTORY_ROAD_JOHTO']
    d['warp_events'].append(warp(*R23_MOUTH, 'MAP_VICTORY_ROAD_JOHTO', 9) | {"elevation": 3})
    # Kanto's cave door (18,28) is shut by a guard while the Lockout lasts (ADR 0011); the map's
    # script shows him only then
    if not any(o.get('script') == 'Route23_EventScript_CaveGuard' for o in d['object_events']):
        d['object_events'].append(obj('POLICEMAN', 18, 29, 'Route23_EventScript_CaveGuard', 'FACE_DOWN', flag='FLAG_HIDE_ROUTE23_CAVE_GUARD'))
    out = json.dumps(d, indent=2, ensure_ascii=False) + '\n'
    if out != text:
        open(p, 'w').write(out)
