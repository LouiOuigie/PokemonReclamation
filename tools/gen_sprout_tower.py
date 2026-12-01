#!/usr/bin/env python3
"""Generate the three Sprout Tower floor layouts from Pokemon Tower 1F-3F
(gTileset_Building + gTileset_PokemonTower): same shells and staircases, with the
gravestones inside the rooms removed (those on the rim, next to the void, stay as
they close the rounded wall)."""
import os, shutil, struct
import jmap

W, H = 24, 20
FLOOR, GRAVE, VOID = 0x282, 0x291, 0x281


def build(floor):
    m = jmap.load('PokemonTower_%dF' % floor, W)
    out = [row[:] for row in m]
    for y in range(H):
        for x in range(W):
            if m[y][x] & 0x3FF != GRAVE:
                continue
            rim = any(not (0 <= x + dx < W and 0 <= y + dy < H) or m[y + dy][x + dx] & 0x3FF == VOID
                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not rim:
                out[y][x] = FLOOR | jmap.WALK
    return out


if __name__ == '__main__':
    for f in (1, 2, 3):
        m = build(f)
        out = os.path.join(jmap.ROOT, 'data/layouts/VioletCity_SproutTower_%dF' % f)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'map.bin'), 'wb') as fh:
            for row in m:
                fh.write(struct.pack('<%dH' % W, *row))
        shutil.copy(os.path.join(jmap.ROOT, 'data/layouts/PokemonTower_%dF/border.bin' % f), os.path.join(out, 'border.bin'))
        print('wrote', out)
