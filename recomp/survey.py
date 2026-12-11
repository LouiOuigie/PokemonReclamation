#!/usr/bin/env python3
"""How much of the ROM hack would the map exporter carry today?

    recomp/survey.py [PATH_TO_A_CLONE_WITH_PRET_AS_origin]

Counts, over every map the ROM hack added to FireRed: whose tiles are stock FireRed, appended
metatiles or a tileset the hack made; people and trainers; and scripts by what the exporter can do
with them (recomp/export_maps.py). 'Added' and 'stock' are judged against unmodified FireRed, read
from a clone of the game whose `origin` remote is pret/pokefirered (default: ~/PokemonTBD/pokeTBD,
read only). Plain Python.
"""
import collections
import importlib.util
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('export_maps', os.path.join(ROOT, 'recomp', 'export_maps.py'))
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)
BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/PokemonTBD/pokeTBD')
KNOWN = ex.IMPLIED | {'msgbox', 'faceplayer', 'applymovement'}


def vanilla(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(['git', '-C', BASE, *args], capture_output=True, text=True)


def main() -> None:
    layouts = {e['id']: e for e in json.loads(ex.read('data/layouts/layouts.json'))['layouts'] if e}
    firered = {os.path.basename(p) for p in vanilla('ls-tree', '-d', '--name-only', 'origin/master', 'data/maps/').stdout.split()}
    assert firered, f'{BASE} has no origin/master to compare with'
    maps = sorted(d for d in os.listdir(os.path.join(ex.GAME, 'data/maps'))
                  if os.path.isdir(os.path.join(ex.GAME, 'data/maps', d)) and d not in firered)
    headers = ex.read('src/data/tilesets/headers.h')
    metatiles_of = {name: (re.search(r'\.metatiles = (\w+)', body) or [None, None])[1]
                    for name, body in re.findall(r'const struct Tileset (gTileset_\w+) =\s*\{(.*?)\};', headers, re.S)}
    file_of = dict(re.findall(r'const u16 (\w+)\[\] = INCBIN_U16\("([^"]+)"\)', ex.read('src/data/tilesets/metatiles.h')))

    def vanilla_count(path: str | None) -> int | None:
        size = vanilla('cat-file', '-s', f'origin/master:{path}') if path else None
        return int(size.stdout) // 16 if size and size.returncode == 0 else None

    tiles, people, scripts, missing = (collections.Counter() for _ in range(4))
    for name in maps:
        info = json.loads(ex.read(f'data/maps/{name}/map.json'))
        layout = layouts.get(info.get('layout'))
        if not layout:
            continue
        used = {word & 0x3FF for word in ex.words(layout['blockdata_filepath'])}
        status = 'stock FireRed tiles'
        for tileset, primary in ((layout['primary_tileset'], True), (layout['secondary_tileset'], False)):
            count = vanilla_count(file_of.get(metatiles_of.get(tileset)))
            if count is None:
                status = 'a tileset the hack made'
            elif status == 'stock FireRed tiles' and any((m < 640) == primary and (m if primary else m - 640) >= count for m in used):
                status = 'metatiles the hack appended'
        tiles[status] += 1
        for o in info.get('object_events', []):
            people['trainers' if o.get('trainer_type', 'TRAINER_TYPE_NONE') != 'TRAINER_TYPE_NONE' else 'people'] += 1
        path = os.path.join(ex.GAME, f'data/maps/{name}/scripts.inc')
        if not os.path.exists(path):
            continue
        for _, body in re.findall(r'^(\w+)::\n((?:\t.*\n?)+)', open(path, encoding='utf-8').read(), re.M):
            lines = [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith('@')]
            if not lines or lines[-1] == 'step_end' or lines[0].startswith(('map_script', '.2byte', '.byte', '.4byte')):
                continue
            if len(lines) == 2 and re.fullmatch(r'msgbox \w+, MSGBOX_(NPC|SIGN|DEFAULT)', lines[0]) and lines[1] == 'end':
                scripts['a message only (exported today)'] += 1
                continue
            unknown = {line.split(' ')[0] for line in lines} - KNOWN
            scripts['only commands the exporter knows (exported today)' if not unknown else 'needs commands it lacks'] += 1
            missing.update(unknown)
    print(f'maps the ROM hack added: {len(maps)} (FireRed has {len(firered)})')
    for title, counter in (('tiles', tiles), ('people', people), ('scripts', scripts)):
        print(f'{title}: ' + ', '.join(f'{count} {what}' for what, count in counter.most_common()))
    print('commands the exporter lacks, by scripts using them: ' + ', '.join(f'{c} {n}' for c, n in missing.most_common(16)))


if __name__ == '__main__':
    main()
