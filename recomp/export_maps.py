#!/usr/bin/env python3
"""Export maps of the ROM hack (pokeTBD/) as map records for the native mod.

    recomp/export_maps.py            writes recomp/mod/johto_maps.lua

The ROM hack stays the source of truth (the native decision record): this reads its map.json, layout bins,
scripts.inc and text.inc and writes what the engine's `maps`, `text` and `map_scripts`
registries take. Run it again whenever those files change. Plain Python, no packages.

What is carried over: the block grid (metatile, collision, elevation), the border, people,
signs, connections between exported maps, scripts that only show a message (as the engine's own
script rows), and longer scripts made of the commands this file knows (as rows for the mod's
script runner, with the people and step triggers that use them).
What is not, and is listed in the output under `skipped`: warps and connections to maps that are
not exported, and scripts with a command this file does not know.
"""
import json
import os
import re
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'pokeTBD')
OUT = os.path.join(ROOT, 'recomp', 'mod', 'johto_maps.lua')

# ROM hack map name -> the id the engine knows it by (FireRed map ids start with FR_).
MAPS = {'NewBarkTown': 'FR_NEW_BARK_TOWN', 'Route29': 'FR_ROUTE29'}
# The engine names a pair of tilesets after the vanilla maps that use it.
PAIRS = {('gTileset_General', 'gTileset_PalletTown'): ('pallet_outdoor', 'FR_PALLET_OUTDOOR')}
# ROM hack map name -> Crystal's name for its grass (pokecrystal/data/wild/johto_grass.asm).
CRYSTAL_GRASS = {'Route29': 'ROUTE_29'}
DIRECTIONS = {'left': 'west', 'right': 'east', 'up': 'north', 'down': 'south'}
MSGBOX_STD = {'MSGBOX_NPC': 2, 'MSGBOX_SIGN': 3, 'MSGBOX_DEFAULT': 4}
# People the ROM hack added: graphics id -> the mod sprite `recomp/clip.py sprites` makes for it.
NEW_SPRITES = {'OBJ_EVENT_GFX_SILVER': 'TBD_SILVER'}


def read(path: str) -> str:
    with open(os.path.join(GAME, path), encoding='utf-8') as f:
        return f.read()


def defines(path: str) -> dict[str, int]:
    """#define NAME value, for plain numbers."""
    out = {}
    for name, value in re.findall(r'^#define\s+(\w+)\s+(0x[0-9A-Fa-f]+|\d+)\b', read(path), re.M):
        out[name] = int(value, 0)
    return out


CONSTANTS = (defines('include/constants/event_object_movement.h') | defines('include/constants/event_objects.h')
             | defines('include/constants/map_types.h') | defines('include/constants/flags.h')
             | defines('include/constants/vars.h') | defines('include/constants/weather.h'))


def constant(name) -> int:
    return int(name, 0) if re.fullmatch(r'0x[0-9A-Fa-f]+|\d+', str(name)) else CONSTANTS[name]


def words(path: str) -> list[int]:
    with open(os.path.join(GAME, path), 'rb') as f:
        data = f.read()
    return list(struct.unpack(f'<{len(data) // 2}H', data))


def texts(name: str) -> dict[str, str]:
    """text.inc: label -> the string, with FireRed's line marks kept (\\n line, \\l scroll, \\p page)."""
    out = {}
    for label, body in re.findall(r'^(\w+)::\n((?:\s+\.string .*\n?)+)', read(f'data/maps/{name}/text.inc'), re.M):
        text = ''.join(re.findall(r'\.string "(.*)"', body))
        assert text.endswith('$'), label
        out[label] = text[:-1]
    return out


FACING = {'Common_Movement_FaceRight': 'right', 'Common_Movement_FaceLeft': 'left',
          'Common_Movement_FaceUp': 'up', 'Common_Movement_FaceDown': 'down'}
# Commands the mod's script runner does by itself (it locks the world and closes its text).
IMPLIED = {'lock', 'lockall', 'release', 'releaseall', 'end', 'closemessage', 'waitmovement', 'textcolor'}


def scripts(name: str) -> tuple[dict[str, list], dict[str, list], list[str]]:
    """scripts.inc, in two kinds. A script that is one msgbox and `end` becomes the engine's own
    script rows (`native`). A longer one becomes rows for the mod's script runner (`staged`), when
    every command in it is known here; otherwise it is reported as skipped."""
    blocks = {label: [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith('@')]
              for label, body in re.findall(r'^(\w+)::\n((?:\t.*\n?)+)', read(f'data/maps/{name}/scripts.inc'), re.M)}
    movements = {label: [line.removeprefix('walk_') for line in lines[:-1]]
                 for label, lines in blocks.items() if lines[-1] == 'step_end'}
    native, staged, skipped = {}, {}, []
    for label, lines in blocks.items():
        if lines == ['.byte 0'] or label in movements:
            continue
        match = re.fullmatch(r'msgbox (\w+), (MSGBOX_\w+)', lines[0])
        if len(lines) == 2 and match and lines[1] == 'end':
            native[label] = [{'op': 'loadword', 'dest': 0, 'value': match[1]},
                             {'op': 'callstd', 'std': MSGBOX_STD[match[2]]}, {'op': 'end'}]
            continue
        rows = []
        for line in lines:
            command, _, rest = line.partition(' ')
            args = [a.strip() for a in rest.split(',')] if rest else []
            if command in IMPLIED:
                continue
            if command == 'msgbox' and len(args) == 1:
                rows.append(['show_text', args[0]])
            elif command == 'faceplayer':
                rows.append(['face_player'])
            elif command == 'applymovement' and args[0] == 'VAR_LAST_TALKED' and args[1] in FACING:
                rows.append(['face', FACING[args[1]]])
            elif command == 'applymovement' and args[0] == 'LOCALID_PLAYER' and args[1] in movements:
                rows += [['move_player', direction, 1] for direction in movements[args[1]]]
            else:
                rows = None
                skipped.append(f'script {label} (command not known to the exporter: {line})')
                break
        if rows:
            staged[label] = rows
    return native, staged, skipped


LANDMARKS: dict[str, dict] = {}  # map section -> the engine's landmark record, filled as maps are exported
FIRST_LANDMARK = 230              # the engine's FireRed sections end below this; ours count up from it


def landmark(section: str) -> dict:
    """The name shown when a map is entered. The ROM hack's Johto sections are new, so each gets
    the next free index in the engine."""
    if section not in LANDMARKS:
        sections = json.loads(read('src/data/region_map/region_map_sections.json'))['map_sections']
        name = next(entry['name'] for entry in sections if entry['id'] == section)
        LANDMARKS[section] = {'id': section, 'name': name, 'index': FIRST_LANDMARK + len(LANDMARKS)}
    return LANDMARKS[section]


PERIODS = ('morn', 'day', 'nite')  # Crystal's three times of day


def crystal_times(crystal_map: str) -> dict[str, list[str]]:
    """Crystal's species in the grass of a map, for each of its three times of day."""
    with open(os.path.join(ROOT, 'pokecrystal/data/wild/johto_grass.asm'), encoding='utf-8') as f:
        block = re.search(rf'def_grass_wildmons {crystal_map}\n(.*?)end_grass_wildmons', f.read(), re.S)[1]
    species = re.findall(r'db \d+, (\w+)', block)
    assert len(species) == 21, crystal_map  # 7 slots for each of the three times
    return {period: species[i * 7:i * 7 + 7] for i, period in enumerate(PERIODS)}


def encounters(info: dict) -> dict | None:
    """The ROM hack's grass table, split by time of day (issue #56). The ROM has one table that
    mixes Crystal's daytime and night-time species. Here each time of day keeps the ROM's slots,
    levels and rate, and a slot whose species Crystal does not have at that time takes the species
    Crystal has in the same place of its own list."""
    crystal_map = CRYSTAL_GRASS.get(info['name'])
    if not crystal_map:
        return None
    groups = json.loads(read('src/data/wild_encounters.json'))['wild_encounter_groups']
    table = next(e for g in groups for e in g.get('encounters', [])
                 if e.get('map') == info['id'] and e['base_label'].endswith('_FireRed'))['land_mons']
    times = crystal_times(crystal_map)
    out = {}
    for period in PERIODS:
        allowed = times[period]
        out[period] = {'rate': table['encounter_rate'], 'slots': [
            {'species': (mon['species'].removeprefix('SPECIES_') if mon['species'].removeprefix('SPECIES_') in allowed
                         else allowed[i % len(allowed)]),
             'minLevel': mon['min_level'], 'maxLevel': mon['max_level']} for i, mon in enumerate(table['mons'])]}
    return out


def export(name: str, layouts: dict) -> tuple:
    info = json.loads(read(f'data/maps/{name}/map.json'))
    layout = layouts[info['layout']]
    pair, tileset = PAIRS[(layout['primary_tileset'], layout['secondary_tileset'])]
    blocks = words(layout['blockdata_filepath'])
    assert len(blocks) == layout['width'] * layout['height'], name
    text, (rows, staged, skipped) = texts(name), scripts(name)
    actors, triggers = [], []

    record = {
        'name': name, 'width': layout['width'], 'height': layout['height'], 'pair': pair, 'tileset': tileset,
        'blocks': blocks,
        'border': [word & 0x3FF for word in words(layout['border_filepath'])],  # border cells are always solid
        'borderWidth': layout.get('border_width', 2), 'borderHeight': layout.get('border_height', 2),
        'mapType': constant(info['map_type']), 'weather': constant(info['weather']),
        'allowRunning': int(info['allow_running']), 'bikingAllowed': int(info['allow_cycling']),
        'allowEscaping': int(info['allow_escaping']), 'floorNum': info['floor_number'],
        'showMapName': int(info['show_map_name']), 'regionMapSectionId': landmark(info['region_map_section'])['index'],
        'objects': [], 'bgEvents': [], 'coordEvents': [], 'warps': [], 'connections': [],
    }
    for i, o in enumerate(info['object_events'], 1):
        if o['script'] in staged or o['graphics_id'] in NEW_SPRITES:
            # A person the mod puts on the map itself: a new sprite, or a script with staging.
            assert o['script'] in staged and o['graphics_id'] in NEW_SPRITES, o
            actors.append({'x': o['x'], 'y': o['y'], 'sprite': NEW_SPRITES[o['graphics_id']],
                           'facing': o['movement_type'].removeprefix('MOVEMENT_TYPE_FACE_').lower(),
                           'hideFlag': constant(o['flag']), 'script': o['script']})
            continue
        assert o['script'] in rows, o
        record['objects'].append({
            'index': i, 'localId': i, 'kind': 0, 'x': o['x'], 'y': o['y'], 'elevation': o['elevation'],
            'graphicsId': constant(o['graphics_id']), 'graphics': constant(o['graphics_id']),
            'movementType': constant(o['movement_type']),
            'rangeX': o['movement_range_x'], 'rangeY': o['movement_range_y'],
            'radius': {'x': o['movement_range_x'], 'y': o['movement_range_y']},
            'trainerType': 0, 'sight': 0, 'trainerRange': 0, 'flag': constant(o['flag']), 'scriptKey': o['script'],
        })
    for b in info['bg_events']:
        assert b['type'] == 'sign' and b['script'] in rows, b
        record['bgEvents'].append({'type': 'sign', 'kind': 0, 'x': b['x'], 'y': b['y'],
                                   'elevation': b['elevation'], 'scriptKey': b['script']})
    for c in info.get('coord_events', []):
        assert c['script'] in staged, c
        triggers.append({'x': c['x'], 'y': c['y'], 'var': constant(c['var']), 'value': constant(c['var_value']),
                         'script': c['script']})
    for w in info['warp_events']:
        skipped.append(f'warp at {w["x"]},{w["y"]} to {w["dest_map"]}')
    for c in info.get('connections') or []:
        other = c['map'].removeprefix('MAP_')
        target = next((MAPS[n] for n in MAPS if json.loads(read(f'data/maps/{n}/map.json'))['id'] == c['map']), None)
        if target:
            record['connections'].append({'dir': DIRECTIONS[c['direction']], 'offset': c['offset'], 'map': target})
        else:
            skipped.append(f'connection {c["direction"]} to {other}')
    return record, text, rows, staged, actors, triggers, encounters(info), skipped


def lua_key(key: str) -> str:
    return key if re.fullmatch(r'[A-Za-z_]\w*', key) else f'[{json.dumps(key)}]'


def lua(value, indent: int = 0) -> str:
    pad = '  ' * indent
    if isinstance(value, dict):
        body = ''.join(f'{pad}  {lua_key(key)} = {lua(item, indent + 1)},\n' for key, item in value.items())
        return '{\n' + body + pad + '}'
    if isinstance(value, list):
        if not value:
            return '{}'
        if all(isinstance(item, (int, str)) for item in value) and any(isinstance(item, str) for item in value):
            return '{ ' + ', '.join(lua(item) for item in value) + ' }'  # one script row
        if all(isinstance(item, int) for item in value):  # block grids: 16 to a line
            chunks = [', '.join(map(str, value[i:i + 16])) for i in range(0, len(value), 16)]
            return '{ ' + chunks[0] + ' }' if len(chunks) <= 1 else '{\n' + ''.join(f'{pad}  {c},\n' for c in chunks) + pad + '}'
        return '{\n' + ''.join(f'{pad}  {lua(item, indent + 1)},\n' for item in value) + pad + '}'
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def main() -> None:
    layouts = {entry['id']: entry for entry in json.loads(read('data/layouts/layouts.json'))['layouts'] if entry}
    out = {'maps': {}, 'text': {}, 'scripts': {}, 'staged': {}, 'actors': {}, 'triggers': {}, 'encounters': {}, 'skipped': {}}
    for name, map_id in MAPS.items():
        record, text, rows, staged, actors, triggers, wild, skipped = export(name, layouts)
        out['maps'][map_id] = record
        out['text'] |= text
        out['scripts'] |= rows
        out['staged'] |= staged
        out['actors'][map_id] = actors
        out['triggers'][map_id] = triggers
        if wild:
            out['encounters'][map_id] = wild
        out['skipped'][map_id] = skipped
    out['landmarks'] = list(LANDMARKS.values())
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('-- Written by recomp/export_maps.py from pokeTBD/. Do not edit: change the ROM hack and export again.\n')
        f.write('return ' + lua(out) + '\n')
    for map_id, skipped in out['skipped'].items():
        print(map_id, f'{len(out["maps"][map_id]["blocks"])} blocks,', f'{len(out["maps"][map_id]["objects"])} people;',
              'skipped:', '; '.join(skipped) or 'nothing')


if __name__ == '__main__':
    main()
