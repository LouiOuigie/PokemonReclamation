#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/Route31. See tools/jmap.py for the legend.
Crystal's Route 31 shifted 2 columns east of x=5 to make room for the FireRed gate (x0-7)."""
import jmap
from jmap import seg

T, W, G, R = 'T', '~', '.', '"'
PLAN = [
    T * 42,                                                                          # 0
    T * 42,                                                                          # 1
    seg((T, 18), (W, 6), (T, 10), (G, 6), 'TT'),                                     # 2
    seg((T, 18), (W, 6), (T, 10), (G, 6), 'TT'),                                     # 3   cave mound x34-38, y3-5
    seg((G, 8), (G, 10), (W, 10), 'TT', (G, 4), (G, 6), 'TT'),                       # 4   gate x0-7, y4-9
    seg((G, 8), '.S', (G, 8), (W, 10), 'TT', '...S', (G, 6), 'TT'),                  # 5
    seg((G, 8), (G, 7), '>', (G, 6), (W, 6), 'TT', (G, 10), 'TT'),                   # 6
    seg((G, 8), (G, 7), '>', '..F...', (W, 6), 'TT', (G, 10), 'TT'),                 # 7   gate entrance tile (7,7)
    seg((G, 8), (G, 7), '>', (G, 24), 'TT'),                                         # 8
    seg((G, 8), 'vvv.vvve', (G, 24), 'TT'),                                          # 9
    seg((T, 8), (R, 8), 'TT', (G, 6), (T, 10), (R, 2), (G, 4), 'TT'),                # 10
    seg((T, 8), (R, 8), 'TT', 'vvv.vv', (T, 10), (R, 2), (G, 4), 'TT'),              # 11
    seg((T, 10), (R, 6), '..', (R, 2), (G, 4), 'TT', (G, 4), (T, 4), (R, 4), (T, 4)),  # 12
    seg((T, 10), (R, 6), '..', (R, 2), (G, 4), 'TT', (G, 4), (T, 4), (R, 4), (T, 4)),  # 13
    seg((T, 12), (R, 2), '..', (R, 2), (G, 6), 'TT', (G, 4), (R, 6), (T, 6)),        # 14
    seg((T, 12), (R, 2), '..', (R, 2), (G, 6), 'TT', (G, 4), (R, 6), (T, 6)),        # 15
    seg((T, 26), (G, 4), (T, 12)),                                                   # 16  south lane x26-29 (Route 30)
    seg((T, 26), (G, 4), (T, 12)),                                                   # 17
]
GATE = (0, 4)       # east-face entrance tile (7,7)
CAVE = (34, 3)      # mouth (36,5)


def build():
    mp = jmap.Map(PLAN)
    mp.build()
    jmap.gate_ew(mp, *GATE)
    jmap.cave_mound(mp, *CAVE)
    return mp


if __name__ == '__main__':
    build().write('Route31')
