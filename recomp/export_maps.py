#!/usr/bin/env python3
"""Export maps of the ROM hack (pokeTBD/) as map records for the native mod.

    recomp/export_maps.py            writes recomp/mod/johto_maps.lua

The ROM hack stays the source of truth (ADR 0011): this reads its map.json, layout bins,
scripts.inc and text.inc and writes what the engine's `maps`, `text` and `map_scripts`
registries take. Run it again whenever those files change. Plain Python, no packages.

What is carried over: the block grid (metatile, collision, elevation), the border, people,
signs, connections between exported maps, and scripts that only show a message (msgbox).
What is not, and is listed in the output under `skipped`: warps to maps that are not exported,
connections to maps that are not exported, and scripts that do more than show a message.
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
DIRECTIONS = {'left': 'west', 'right': 'east', 'up': 'north', 'down': 'south'}
MSGBOX_STD = {'MSGBOX_NPC': 2, 'MSGBOX_SIGN': 3, 'MSGBOX_DEFAULT': 4}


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


def scripts(name: str) -> tuple[dict[str, list], list[str]]:
    """scripts.inc: the scripts that are one msgbox and `end`, as the engine's script rows."""
    rows, skipped = {}, []
    for label, body in re.findall(r'^(\w+)::\n((?:\t.*\n?)+)', read(f'data/maps/{name}/scripts.inc'), re.M):
        lines = [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith('@')]
        if lines in (['.byte 0'], ['walk_right', 'step_end']):
            continue  # an empty map-script table; a movement
        match = re.fullmatch(r'msgbox (\w+), (MSGBOX_\w+)', lines[0])
        if len(lines) == 2 and match and lines[1] == 'end':
            rows[label] = [{'op': 'loadword', 'dest': 0, 'value': match[1]},
                           {'op': 'callstd', 'std': MSGBOX_STD[match[2]]}, {'op': 'end'}]
        else:
            skipped.append(f'script {label} (more than a message)')
    return rows, skipped


def export(name: str, layouts: dict) -> tuple[dict, dict, dict, list[str]]:
    info = json.loads(read(f'data/maps/{name}/map.json'))
    layout = layouts[info['layout']]
    pair, tileset = PAIRS[(layout['primary_tileset'], layout['secondary_tileset'])]
    blocks = words(layout['blockdata_filepath'])
    assert len(blocks) == layout['width'] * layout['height'], name
    text, (rows, skipped) = texts(name), scripts(name)

    record = {
        'name': name, 'width': layout['width'], 'height': layout['height'], 'pair': pair, 'tileset': tileset,
        'blocks': blocks,
        'border': [word & 0x3FF for word in words(layout['border_filepath'])],  # border cells are always solid
        'borderWidth': layout.get('border_width', 2), 'borderHeight': layout.get('border_height', 2),
        'mapType': constant(info['map_type']), 'weather': constant(info['weather']),
        'allowRunning': int(info['allow_running']), 'bikingAllowed': int(info['allow_cycling']),
        'allowEscaping': int(info['allow_escaping']), 'floorNum': info['floor_number'], 'showMapName': 0,
        'objects': [], 'bgEvents': [], 'coordEvents': [], 'warps': [], 'connections': [],
    }
    for i, o in enumerate(info['object_events'], 1):
        if o['graphics_id'] not in CONSTANTS or o['script'] not in rows:
            skipped.append(f'person {o["graphics_id"]} at {o["x"]},{o["y"]} ({o["script"]})')
            continue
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
        skipped.append(f'trigger at {c["x"]},{c["y"]} ({c["script"]})')
    for w in info['warp_events']:
        skipped.append(f'warp at {w["x"]},{w["y"]} to {w["dest_map"]}')
    for c in info.get('connections') or []:
        other = c['map'].removeprefix('MAP_')
        target = next((MAPS[n] for n in MAPS if json.loads(read(f'data/maps/{n}/map.json'))['id'] == c['map']), None)
        if target:
            record['connections'].append({'dir': DIRECTIONS[c['direction']], 'offset': c['offset'], 'map': target})
        else:
            skipped.append(f'connection {c["direction"]} to {other}')
    return record, text, rows, skipped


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
        if all(isinstance(item, int) for item in value):  # block grids: 16 to a line
            chunks = [', '.join(map(str, value[i:i + 16])) for i in range(0, len(value), 16)]
            return '{ ' + chunks[0] + ' }' if len(chunks) <= 1 else '{\n' + ''.join(f'{pad}  {c},\n' for c in chunks) + pad + '}'
        return '{\n' + ''.join(f'{pad}  {lua(item, indent + 1)},\n' for item in value) + pad + '}'
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def main() -> None:
    layouts = {entry['id']: entry for entry in json.loads(read('data/layouts/layouts.json'))['layouts'] if entry}
    out = {'maps': {}, 'text': {}, 'scripts': {}, 'skipped': {}}
    for name, map_id in MAPS.items():
        record, text, rows, skipped = export(name, layouts)
        out['maps'][map_id] = record
        out['text'] |= text
        out['scripts'] |= rows
        out['skipped'][map_id] = skipped
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('-- Written by recomp/export_maps.py from pokeTBD/. Do not edit: change the ROM hack and export again.\n')
        f.write('return ' + lua(out) + '\n')
    for map_id, skipped in out['skipped'].items():
        print(map_id, f'{len(out["maps"][map_id]["blocks"])} blocks,', f'{len(out["maps"][map_id]["objects"])} people;',
              'skipped:', '; '.join(skipped) or 'nothing')


if __name__ == '__main__':
    main()
