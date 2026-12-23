"""Nobody the player must find stands beneath scenery that covers them.

Run: tools/reclamation.py py tools/tests/check_hidden_people.py
A metatile's top layer is drawn over people when its layer type is NORMAL or SPLIT. Treetops of that kind hid the
Farfetch'd at two of its ten spots in ILEX FOREST (a blind playtest, 2026-12-23), and herding it is how the player gets
CUT. For each place a person is put, by map.json or by a script, this counts the pixels drawn over their tile.
"""
import json
import re
import struct
import sys
from pathlib import Path

from reclamation import ROOT as TOP
from reclamation import map_table

ROOT = Path(TOP)
DATA = ROOT / 'game/data'
LAYOUTS = {l['id']: l for l in json.loads((DATA / 'layouts/layouts.json').read_text())['layouts'] if 'id' in l}

# FireRed's own, left as they are, and GIOVANNI, who only begins his walk into the scene there.
KNOWN = {('SilphCo_8F', 29, 9), ('SafariZone_East', 36, 17), ('BirthIsland_Exterior', 15, 3), ('ViridianCity', 17, 5),
         ('ThreeIsland', 18, 17), ('Route11', 63, 13), ('Route14', 12, 35), ('ThreeIsland_BondBridge', 86, 13),
         ('FiveIsland_Meadow', 8, 9), ('FiveIsland_Meadow', 12, 11), ('IndigoPlateau_Exterior', 11, 17)}

def folder(symbol: str) -> str:
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[a-z])(?=[0-9])', '_', symbol.removeprefix('gTileset_')).lower()


def tileset(kind: str, symbol: str) -> tuple[bytes, bytes] | None:
    d = DATA / 'tilesets' / kind / folder(symbol)
    if not (d / 'metatiles.bin').exists():
        return None
    return (d / 'metatiles.bin').read_bytes(), (d / 'metatile_attributes.bin').read_bytes()


bad = looked = skipped = 0
for r in map_table():
    lay = LAYOUTS.get(r.json['layout'])
    sets = lay and [tileset('primary', lay['primary_tileset']), tileset('secondary', lay['secondary_tileset'])]
    if not sets or None in sets:
        skipped += 1
        continue
    blocks = (ROOT / 'game' / lay['blockdata_filepath']).read_bytes()
    script = DATA / 'maps' / r.name / 'scripts.inc'
    spots = {(o['x'], o['y'], o.get('local_id') or o['graphics_id']) for o in r.json['object_events'] if o.get('type') != 'clone'}
    if script.exists():
        spots |= {(int(x), int(y), w) for w, x, y in re.findall(r'setobjectxy(?:perm)? (\w+), (\d+), (\d+)', script.read_text())}
    for x, y, who in sorted(spots):
        if not (0 <= x < lay['width'] and 0 <= y < lay['height']):
            continue
        looked += 1
        m = struct.unpack_from('<H', blocks, 2 * (y * lay['width'] + x))[0] & 0x3FF
        metas, attrs = sets[m >= 0x280]
        i = m - 0x280 if m >= 0x280 else m
        layer = struct.unpack_from('<I', attrs, 4 * i)[0] >> 29 & 3
        top = struct.unpack_from('<4H', metas, 16 * i + 8)
        if layer != 1 and all(t & 0x3FF for t in top) and (r.name, x, y) not in KNOWN:
            bad += 1
            print(f'covered  {r.name} {who} at {(x, y)}: metatile {m:#x}')
print('FAILED' if bad else 'ok    ', f'{looked} places looked at, {bad} covered, {skipped} maps skipped')
sys.exit(bool(bad))
