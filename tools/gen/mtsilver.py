"""Mt. Silver generator: Route 28, the mountain's foot and its caves, Crystal's maps cell for cell."""
import json, os
from collections.abc import Sequence
from gen.cianwood import sea_plan, surf_reach
from gen.common import SOLID, WALK, center, layout_entry, layouts_json_upsert, no_cut_trees, shore_lips, write_layout_bins
from gen.mahogany import no_single_ledges
from gen.olivine import SeaMap, house4
from gen.route27 import add_to_group, trigger, warp, write_house
from gen.route45 import cave_door, item, obj, rock_walls, sign
from gen.unioncave import ROCK_TOP as CAVE_ROCK, cave_floor
from reclamation import GAME, game, read

# ---------------------------------------------------------------------------------------------
# gen_route28, gen_mt_silver

# The Masters League's last road (docs/masters-league-plan.md, part 4): out of the League gate's west
# door, along Route 28 (40x18) to the foot of Mt. Silver (40x36; Route 28's y 0 is its y 18), and up
# through two cave rooms to the summit and BLUE, where Crystal has a third room and RED. The mountain is General's rock plateau, as
# Routes 45 and 46. The gate on this side is Crystal's small building (house4).
R28, OUT, SUMMIT = 'Route28', 'MtSilver_Exterior', 'MtSilver_3F'
MAP_ID = {'Route28': 'MAP_ROUTE28', 'MtSilver_Exterior': 'MAP_MT_SILVER_EXTERIOR', 'MtSilver_1F': 'MAP_MT_SILVER_1F', 'MtSilver_2F': 'MAP_MT_SILVER_2F', 'MtSilver_3F': 'MAP_MT_SILVER_3F', 'MtSilver_ItemRooms': 'MAP_MT_SILVER_ITEM_ROOMS'}
R28_AT_OUT = 18
R28_GATE, R28_HOUSE = (32, 2), (6, 0)               # house4: doors (33,5) (7,3)
R28_SIGNS = [(31, 5)]
OUT_CAVE, OUT_CENTER = (18, 11), (21, 15)           # the cave's mouth; the Center's door (23,19)
OUT_SIGNS = [(17, 13)]
OUT_CUT = [(31, 24), (34, 23)]                       # CUT trees (objects): the way up to Route 28's house


class RockMap(SeaMap):
    """A plan whose 'T' is rock (rock_walls draws its rims), so it needs no 2x2 trees."""
    def tree(self, x: int, y: int) -> int:
        from gen.route45 import ROCK_TOP
        return ROCK_TOP


def all_rock(plan: list[str], boxes: Sequence[tuple[int, int, int, int]]) -> list[str]:
    """Bushes 'F' in a solid block at least two cells thick become rock too; single ones stay bushes."""
    inside = lambda x, y: any(x0 <= x < x0 + w and y0 <= y < y0 + h for x0, y0, w, h in boxes)
    W, H = len(plan[0]), len(plan)
    solid = lambda x, y: not (0 <= x < W and 0 <= y < H) or plan[y][x] in 'TF' and not inside(x, y)
    thick = lambda x, y: any(all(solid(x + i + a, y + j + b) for a in (0, 1) for b in (0, 1)) for i in (-1, 0) for j in (-1, 0))
    return [''.join('T' if c == 'F' and not inside(x, y) and thick(x, y) else c for x, c in enumerate(row)) for y, row in enumerate(plan)]


def route28_plan() -> list[str]:
    rows = [''.join(r) for r in sea_plan('Route28', [(33, 6), (0, 3), (0, 12)], R28_SIGNS, [(33, 5), (7, 3)])]
    b = [(*p, 4, 4) for p in (R28_GATE, R28_HOUSE)]
    return shore_lips(all_rock(no_single_ledges(no_cut_trees(rows, b), b), b), b)


def exterior_plan() -> list[str]:
    rows = [''.join(r) for r in sea_plan('SilverCaveOutside', [(18, 12), (23, 20), (39, 21), (39, 30)], OUT_SIGNS, [OUT_CAVE, (23, 19)], OUT_CUT)]
    b = [(*OUT_CENTER, 5, 5)]
    return shore_lips(all_rock(no_single_ledges(no_cut_trees(rows, b), b), b), b)


def person(gfx: str, x: int, y: int, script: str, move: str, local: str) -> dict:
    return obj(gfx, x, y, script, move) | {"local_id": local}


def hidden(x: int, y: int, name: str, at: str) -> dict:
    return {"type": "hidden_item", "x": x, "y": y, "elevation": 0, "item": 'ITEM_' + name,
            "flag": f'FLAG_HIDDEN_ITEM_{at}_{name}', "quantity": 1, "underfoot": False}


# Crystal's items at Crystal's cells, and our nine trainers (it has none): three carry the teams BLUE
# had in Red, in Yellow and in FireRed's rematch. Then BRENDAN, MAY and SILVER where the way is
# narrow (VAR_MAP_SCENE_MT_SILVER counts them), and BLUE where Crystal has RED.
SCENE = 'VAR_MAP_SCENE_MT_SILVER'
OBJECTS = {
    'Route28': [obj('COOLTRAINER_M', 28, 8, 'Route28_EventScript_Corwin', 'FACE_RIGHT', 2),
                obj('COOLTRAINER_F', 17, 6, 'Route28_EventScript_Sabine', 'FACE_DOWN', 3)],
    'MtSilver_Exterior': [obj('BLACK_BELT', 27, 26, 'MtSilver_Exterior_EventScript_Torin', 'FACE_LEFT', 2)]
        + [obj('CUT_TREE', x, y, 'EventScript_CutTree', flag=f'FLAG_TEMP_{11 + i}') for i, (x, y) in enumerate(OUT_CUT)],
    'MtSilver_1F': [obj('COOLTRAINER_M', 13, 15, 'MtSilver_1F_EventScript_Kaz', 'FACE_RIGHT', 3),
                    obj('HIKER', 3, 16, 'MtSilver_1F_EventScript_Bram', 'FACE_DOWN', 4),
                    obj('POKE_MANIAC', 10, 2, 'MtSilver_1F_EventScript_Gideon', 'FACE_DOWN', 2),
                    person('RS_BRENDAN', 15, 2, 'MtSilver_1F_EventScript_Brendan', 'FACE_DOWN', 'LOCALID_MT_SILVER_BRENDAN'),
                    item('MtSilver', 4, 9, 'MAX_ELIXIR'), item('MtSilver', 15, 29, 'PROTEIN'),
                    item('MtSilver', 5, 30, 'ESCAPE_ROPE'), item('MtSilver', 7, 18, 'ULTRA_BALL')],
    'MtSilver_2F': [obj('COOLTRAINER_M', 20, 21, 'MtSilver_2F_EventScript_Gary', 'FACE_LEFT', 3),
                    obj('CHANNELER', 12, 18, 'MtSilver_2F_EventScript_Ysolde', 'FACE_UP', 1),
                    obj('COOLTRAINER_M', 8, 9, 'MtSilver_2F_EventScript_Toru', 'FACE_LEFT', 3),
                    person('RS_MAY', 11, 6, 'MtSilver_2F_EventScript_May', 'FACE_DOWN', 'LOCALID_MT_SILVER_MAY'),
                    item('MtSilver', 24, 10, 'CALCIUM'), item('MtSilver', 22, 24, 'ULTRA_BALL') | {'flag': 'FLAG_ITEM_MTSILVER_2F_ULTRA_BALL'},
                    item('MtSilver', 4, 20, 'PP_UP')],
    'MtSilver_3F': [person('SILVER', 9, 20, 'MtSilver_3F_EventScript_Silver', 'FACE_DOWN', 'LOCALID_MT_SILVER_SILVER'),
                    person('BLUE', 9, 10, 'MtSilver_3F_EventScript_Blue', 'FACE_UP', 'LOCALID_MT_SILVER_BLUE')],
    'MtSilver_ItemRooms': [item('MtSilver', 6, 3, 'MAX_REVIVE'), item('MtSilver', 15, 11, 'FULL_RESTORE'),
                           obj('ASH', 17, 10, 'MtSilver_ItemRooms_EventScript_Ash', 'FACE_LEFT')],
}
TRIGGERS = {
    'MtSilver_1F': [trigger(14, 4, SCENE, 0, 'MtSilver_1F_EventScript_BrendanLeft'), trigger(15, 4, SCENE, 0, 'MtSilver_1F_EventScript_BrendanRight')],
    'MtSilver_2F': [trigger(10, 6, SCENE, 1, 'MtSilver_2F_EventScript_MayFromLeft'), trigger(12, 6, SCENE, 1, 'MtSilver_2F_EventScript_MayFromRight'),
                    trigger(11, 7, SCENE, 1, 'MtSilver_2F_EventScript_MayFromBelow')],
    'MtSilver_3F': [trigger(9, 26, SCENE, 2, 'MtSilver_3F_EventScript_SilverLeft'), trigger(10, 26, SCENE, 2, 'MtSilver_3F_EventScript_SilverRight')],
}
BGS = {
    'Route28': [sign(*R28_SIGNS[0], 'Route28_EventScript_Sign'), hidden(25, 2, 'RARE_CANDY', 'ROUTE28')],
    'MtSilver_Exterior': [sign(*OUT_SIGNS[0], 'MtSilver_Exterior_EventScript_Sign'), hidden(9, 25, 'FULL_RESTORE', 'MT_SILVER')],
    'MtSilver_1F': [hidden(16, 23, 'DIRE_HIT', 'MT_SILVER'), hidden(17, 12, 'ULTRA_BALL', 'MT_SILVER')],
    'MtSilver_2F': [hidden(14, 31, 'MAX_POTION', 'MT_SILVER')],
}
WARPS = {       # in Crystal's order
    'Route28': [(33, 5, 'MAP_VICTORY_ROAD_GATE', 4), (7, 3, 'MAP_ROUTE28_HOUSE', 1)],
    'MtSilver_Exterior': [(23, 19, 'MAP_MT_SILVER_POKEMON_CENTER_1F', 1), (18, 11, 'MAP_MT_SILVER_1F', 0)],
    'MtSilver_1F': [(9, 33, 'MAP_MT_SILVER_EXTERIOR', 1), (15, 1, 'MAP_MT_SILVER_2F', 0)],
    'MtSilver_2F': [(17, 31, 'MAP_MT_SILVER_1F', 1), (11, 5, 'MAP_MT_SILVER_3F', 0), (13, 21, 'MAP_MT_SILVER_ITEM_ROOMS', 0), (23, 3, 'MAP_MT_SILVER_ITEM_ROOMS', 1)],
    'MtSilver_3F': [(9, 33, 'MAP_MT_SILVER_2F', 1)],
    'MtSilver_ItemRooms': [(13, 3, 'MAP_MT_SILVER_2F', 2), (7, 15, 'MAP_MT_SILVER_2F', 3)],
}


def write_map_json(name: str, ground: set[tuple[int, int]], connections: list[dict] | None = None) -> None:
    """The map's map.json. Outside as the Plateau (Crystal plays its music here too); the caves are lit (Crystal's Room 1 is dark; the project owner, 2026-12-27)."""
    cave = name.startswith('MtSilver_') and name != OUT
    for o in OBJECTS[name]:
        assert (o['x'], o['y']) in ground, ('off the ground', name, o['x'], o['y'], o['script'])
    for b in BGS.get(name, []):             # read from the cell beside it (two of Crystal's hidden items are in rocks)
        assert any((b['x'] + dx, b['y'] + dy) in ground for dx, dy in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))), ('out of reach', name, b)
    m = {"id": MAP_ID[name], "name": name, "layout": 'LAYOUT_' + MAP_ID[name][4:], "music": "MUS_LIGHTHOUSE" if cave else "MUS_VICTORY_ROAD",
         "region_map_section": "MAPSEC_ROUTE_28" if name == R28 else "MAPSEC_SILVER_CAVE", "requires_flash": False,
         "weather": "WEATHER_SNOW" if name == SUMMIT else "WEATHER_NONE" if cave else "WEATHER_SUNNY",
         "map_type": "MAP_TYPE_UNDERGROUND" if cave else "MAP_TYPE_ROUTE" if name == R28 else "MAP_TYPE_TOWN",
         "allow_cycling": True, "allow_escaping": cave, "allow_running": True, "show_map_name": True, "floor_number": 0,
         "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": connections, "object_events": OBJECTS[name],
         "warp_events": [warp(*w) | {"elevation": 3} for w in WARPS[name]], "coord_events": TRIGGERS.get(name, []), "bg_events": BGS.get(name, [])}
    d = os.path.join(GAME, 'data/maps', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group(name)


def write(mp: SeaMap, name: str, lid: str) -> None:
    from gen.route45 import ROCK_TOP
    mp.check()
    write_layout_bins(name, mp.m, [ROCK_TOP | SOLID] * 4)
    layouts_json_upsert([layout_entry(name, lid, mp.m, 'gTileset_General', 'gTileset_ViridianCity')])


def gen_route28(argv: Sequence[str] = ()) -> None:
    mp = RockMap(route28_plan(), left=(exterior_plan(), -R28_AT_OUT))
    mp.build()
    for at in (R28_GATE, R28_HOUSE):
        mp.stamp(house4(), 0, 0, 4, 4, *at)
    rock_walls(mp, (-9, -9))
    for row in mp.plan:
        print(row)
    write(mp, R28, 'LAYOUT_ROUTE28')
    write_map_json(R28, surf_reach(mp.m, (33, 6)) | surf_reach(mp.m, (0, 3)), [{"map": 'MAP_MT_SILVER_EXTERIOR', "offset": -R28_AT_OUT, "direction": "left"}])
    write_house('Route28_House', 'MAPSEC_ROUTE_28', 'MAP_ROUTE28', 1,
                [obj('COOLTRAINER_F', 4, 3, 'Route28_House_EventScript_Celebrity'), obj('FEAROW', 7, 4, 'Route28_House_EventScript_Fearow')])


def gen_mt_silver(argv: Sequence[str] = ()) -> None:
    mp = RockMap(exterior_plan(), right=(route28_plan(), R28_AT_OUT))
    mp.build()
    center(mp, *OUT_CENTER)
    for j in range(5):
        for i in range(5):
            mp.stamped.add((OUT_CENTER[0] + i, OUT_CENTER[1] + j))
    rock_walls(mp, (-9, -9))
    cave_door(mp, *OUT_CAVE)
    for row in mp.plan:
        print(row)
    write(mp, OUT, 'LAYOUT_MT_SILVER_EXTERIOR')
    write_map_json(OUT, surf_reach(mp.m, (23, 20)) | surf_reach(mp.m, (39, 21)) | set(OUT_CUT), [{"map": 'MAP_ROUTE28', "offset": R28_AT_OUT, "direction": "right"}])


ROOMS = {'MtSilver_1F': 'SilverCaveRoom1', 'MtSilver_2F': 'SilverCaveRoom2', 'MtSilver_ItemRooms': 'SilverCaveItemRooms'}
# Crystal's Room 1 draws the dark ground outside the cave as floor: rock here.
VOID = {'MtSilver_1F': [(x, y) for x in range(20) for y in range(36) if x in (0, 19) or y in (0, 34, 35)]}


# The summit, where BLUE looks out: a peak under the open sky, snowing (the project owner, 2026-12-27; Crystal's
# is one more cave room). NAVEL ROCK's tiles. The peak itself, its stairs and the court below are NAVEL ROCK's own;
# under them a ridge two cells wide, where SILVER waits, comes up from the hole that leads down to Room 2.
SKY, STEPS, HOLE = 0x2B7, 0x284, 0x2AF
SUMMIT_W, SUMMIT_H = 19, 40
PEAK = [(8, (0x30E, 0x307, 0x30F)), (7, (0x30E, 0x2C6, 0x306, 0x2C7, 0x30F)), (6, (0x30E, 0x2C6, 0x2C6, 0x306, 0x2C7, 0x2C7, 0x30F)),
        (6, (0x313, 0x2C6, 0x2C3, STEPS, 0x2C5, 0x2C7, 0x315)), (6, (0x313, 0x2C3, 0x299, STEPS, 0x299, 0x2C5, 0x315)),
        (6, (0x313, 0x2D0, 0x2D3, 0x2D9, 0x2D4, 0x2D2, 0x315))]     # from y 10
SUMMIT_GROUND = {0x307, 0x306, STEPS, 0x2D0, 0x2D1, 0x2D2, 0x2D3, 0x2D4, 0x2D8, 0x2D9, 0x2DA, 0x2E0, 0x2E1, 0x2E2, HOLE}


# NAVEL ROCK's green stone and the light sides of its rocks, as snow
SNOW = {(0xc5, 0xd5, 0xcd): (0xee, 0xf6, 0xff), (0xb4, 0xc5, 0xbd): (0xd5, 0xde, 0xf6), (0xa4, 0xac, 0xac): (0xbd, 0xcd, 0xe6),
        (0xf6, 0xf6, 0xee): (0xf6, 0xf6, 0xff), (0xde, 0xde, 0xd5): (0xd5, 0xde, 0xee), (0xbd, 0xbd, 0xb4): (0xa4, 0xac, 0xbd), (0x9c, 0x9c, 0x8b): (0x83, 0x8b, 0x9c)}


def summit_palettes() -> None:
    """NAVEL ROCK's palettes with SNOW's colors; the summit's tileset shares everything else with it."""
    src, out = (game('data/tilesets/secondary', d, 'palettes') for d in ('navel_rock', 'mt_silver_summit'))
    os.makedirs(out, exist_ok=True)
    for i in range(16):
        lines = read(f'{src}/{i:02}.pal').splitlines()
        rgb = [SNOW.get(c, c) for c in (tuple(map(int, l.split())) for l in lines[3:19])]
        with open(f'{out}/{i:02}.pal', 'w', newline='') as fh:
            fh.write('\r\n'.join(lines[:3] + ['%d %d %d' % c for c in rgb]) + '\r\n')


def summit_rows() -> list[list[int]]:
    m = [[SKY] * SUMMIT_W for _ in range(SUMMIT_H)]
    # the mountain below: its outline goes out one cell a row, then rock to the edges
    for y in range(17, SUMMIT_H):
        left = max(-1, 21 - y)
        for x in range(10):
            for at, tiles in ((x, (0x310, 0x33A, 0x314, 0x316, 0x31A)), (SUMMIT_W - 1 - x, (0x312, 0x339, 0x314, 0x316, 0x31B))):
                if x == left:
                    m[y][at] = tiles[0]
                elif x > left:
                    m[y][at] = tiles[1] if x == left + 1 and y > 17 else tiles[4] if (x * 5 + y * 3) % 11 == 0 else tiles[2 + (x + y) % 2]
    def floor(x0: int, x1: int, y0: int, y1: int) -> None:
        """A terrace with its rim: the slopes beside it and the cliff below."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                col = 0 if x == x0 else 2 if x == x1 else 1
                m[y][x] = ((0x2D0, 0x2D1, 0x2D2) if y == y0 else (0x2E0, 0x2E1, 0x2E2) if y == y1 else (0x2D8, 0x2D9, 0x2DA))[col]
            sky = y < 18
            m[y][x0 - 1], m[y][x1 + 1] = (0x313, 0x315) if sky else (0x31C, 0x31D)
        for y, (l, c, r) in ((y1 + 1, (0x2E3, 0x2E4, 0x2E5)), (y1 + 2, (0x308, 0x309, 0x30A)), (y1 + 3, (0x30B, 0x30C, 0x30D))):
            for x in range(x0 - 1, x1 + 2):
                m[y][x] = l if x == x0 - 1 else r if x == x1 + 1 else c
    floor(7, 11, 15, 18)                                # the court
    floor(9, 10, 21, 29)                                # the ridge
    floor(7, 11, 32, 34)                                # where the hole comes up
    for i, (x0, tiles) in enumerate(PEAK):
        m[10 + i][x0:x0 + len(tiles)] = tiles
    for y in (19, 20, 30, 31):
        m[y][9] = m[y][10] = STEPS
    m[33][9] = HOLE
    return [[t | (WALK if t in SUMMIT_GROUND else SOLID) for t in row] for row in m]


def gen_mt_silver_summit(argv: Sequence[str] = ()) -> None:
    rows = summit_rows()
    ground = {(x, y) for y, row in enumerate(rows) for x, b in enumerate(row) if b & 0x3FF in SUMMIT_GROUND}
    summit_palettes()
    write_layout_bins(SUMMIT, rows, [SKY | SOLID] * 4)
    layouts_json_upsert([layout_entry(SUMMIT, 'LAYOUT_MT_SILVER_3F', rows, 'gTileset_General', 'gTileset_MtSilverSummit')])
    write_map_json(SUMMIT, ground)


def gen_mt_silver_caves(argv: Sequence[str] = ()) -> None:
    for name, cmap in ROOMS.items():
        rows, ground = cave_floor(name, cmap, [], [], climb=True, walls=VOID.get(name, ()))
        lid = 'LAYOUT_' + MAP_ID[name][4:]
        write_layout_bins(name, rows, [SOLID | CAVE_ROCK] * 4)
        layouts_json_upsert([layout_entry(name, lid, rows, 'gTileset_General', 'gTileset_Cave')])
        write_map_json(name, ground)
