#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/VioletCity (General + ViridianCity tilesets).
See tools/jmap.py for the legend. ':' is grey pavement here."""
import jmap
from jmap import seg

T, W, G, P = 'T', '~', '.', ':'
top = seg((T, 8), (W, 12), G, (G, 9), '..', (W, 8), (T, 4))                 # ponds either side of the tower
body = seg((T, 2), (G, 38), (T, 4))
street = seg((T, 2), '..', (P, 34), '..', (T, 4))
PLAN = (
    [seg((T, 20), G, (G, 9), '..', (T, 12))] * 2 +                           # 0-1   Sprout Tower roof runs off the top
    [top] * 5 +                                                              # 2-6   tower x21-29, door (25,5)
    [seg((T, 8), (W, 12), (G, 12), (W, 8), (T, 4))] * 3 +                    # 7-9   approach between the ponds
    [seg((T, 8), (W, 12), (G, 20), (T, 4))] * 4 +                            # 10-13
    [body] * 7 +                                                             # 14-20 houses, Mart, Gym, academy (doors on y19)
    [street] * 4 +                                                           # 21-24 main street
    [body] +                                                                 # 25
    [seg((T, 2), (G, 34), (G, 8))] * 2 +                                     # 26-27 east gate x36-43, y26-31
    [seg((T, 10), (G, 26), (G, 8))] * 4 +                                    # 28-31
    [seg((T, 10), (G, 26), (T, 8))] * 4 +                                    # 32-35
    [T * 44] * 4                                                             # 36-39
)
# Closed exits (trees for now). To reopen: west lane (Route 36) = x0-1, y14-15;
# south lane (Route 32) = x14-15, y36-39.
TOWER = (21, 0)        # door (25,5)
NICKNAME = (3, 16)     # door (5,19)
MART = (11, 16)        # door (13,19)
GYM = (18, 15)         # door (21,19), Gym sign (17,19)
ACADEMY = (27, 16)     # door (29,19)
CENTER = (29, 26)      # door (31,30)
KYLE = (18, 27)        # door (20,30)
GATE = (36, 26)        # west-face entrance tile (36,29)
SIGNS = [(28, 8), (24, 20), (33, 19)]   # Sprout Tower, city, academy
FRUIT = (14, 33)
HEDGE_X = (20, 30, 31)


def build():
    rows = [list(r) for r in PLAN]
    for x, y in SIGNS:
        rows[y][x] = 'S'
    rows[FRUIT[1]][FRUIT[0]] = 'F'
    # Hedges close the strips beside the tower (x20 and x30-31, y0-6): nobody can walk up to
    # the top edge there and see the border trees cut against the roof.
    for y in range(0, 7):
        for x in HEDGE_X:
            rows[y][x] = 'F'
    mp = jmap.Map([''.join(r) for r in rows], ground='pavement')
    mp.build()
    jmap.tall_building(mp, *TOWER)
    jmap.house_v(mp, *NICKNAME)
    jmap.mart(mp, *MART)
    jmap.gym_v(mp, *GYM)
    jmap.school_v(mp, *ACADEMY)
    jmap.center(mp, *CENTER)
    jmap.house_v(mp, *KYLE)
    jmap.gate_ew(mp, *GATE)
    return mp


if __name__ == '__main__':
    build().write('VioletCity')
