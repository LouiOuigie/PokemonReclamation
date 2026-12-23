"""No Johto shore puts a surfer out of sight.

Run: tools/reclamation.py py tools/tests/check_hidden_land.py
BLACKTHORN GYM's roof had a walkable top row with the pond behind it: a surfer who stepped ashore there showed only a
cap, and walking back towards the water did nothing, so the game seemed frozen (a blind playtest, 2026-12-23). This
looks for cells of land beside water that scenery draws over completely, on patches with no other way off.
"""
import struct
import sys
from pathlib import Path

from reclamation import ROOT as TOP
from reclamation import Grid, map_table, tileset_attrs, tileset_dirs

WATER = {0x10, 0x11, 0x12, 0x13, 0x15, 0x1A}        # MB_POND_WATER to MB_UNUSED_WATER: where the player surfs
KNOWN = {'VermilionCity', 'NavelRock_Exterior', 'TwoIsland', 'Route12', 'Route23'}        # FireRed's own, left alone


def metatiles(symbol: str) -> bytes:
    return (Path(TOP) / 'game' / tileset_dirs()[symbol] / 'metatiles.bin').read_bytes()


bad = looked = 0
for rec in map_table():
    g = Grid.of(rec)
    if not any(mb in WATER for mb in g.mb.values()):
        continue
    looked += 1
    sets = [(metatiles(rec.layout[k]), tileset_attrs(rec.layout[k])) for k in ('primary_tileset', 'secondary_tileset')]

    def covered(x: int, y: int) -> bool:
        m = rec.own(x, y) & 0x3FF
        metas, attrs = sets[m >= 640]
        i = m % 640
        return attrs[i] >> 29 & 3 != 1 and all(t & 0x3FF for t in struct.unpack_from('<4H', metas, 16 * i + 8))

    water = {p for p, mb in g.mb.items() if g.free[p] and mb in WATER}
    land = {p for p, ok in g.free.items() if ok} - water
    ways_out = {p for cells in g.exits().values() for p in cells}
    todo = set(land)
    while todo:
        patch = g.reach([next(iter(todo))], water)
        todo -= patch
        shore = {(x, y) for x, y in patch if {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} & water}
        hidden = sorted(p for p in shore if covered(*p))
        if hidden and not patch & ways_out:
            known = rec.name in KNOWN
            bad += not known
            print('known ' if known else 'FAILED', f'{rec.name}: a surfer lands out of sight at {hidden}')
print('FAILED' if bad else 'ok    ', f'{looked} maps with water, {bad} with a hidden shore')
sys.exit(bool(bad))
