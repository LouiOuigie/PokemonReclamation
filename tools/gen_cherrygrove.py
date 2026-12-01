#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/CherrygroveCity. See tools/jmap.py for the legend."""
import jmap

T4, S8 = 'TTTT', '~' * 8
PLAN = (
    ['T' * 16 + '..' + 'T' * 24] * 2 +                              # 0-1   north exit lane (Route 30), grass like the route
    ['T' * 10 + ':' * 28 + T4] * 2 +                                # 2-3
    ['T' * 10 + ':' * 9 + '.' * 14 + ':' * 5 + T4] * 4 +            # 4-7   lawn of the Mart and Center
    [S8 + '..' + ':' * 9 + '.' * 14 + ':' * 5 + T4] +               # 8
    [S8 + '..' + ':' * 28 + T4] * 5 +                               # 9-13
    [S8 + '..' + ':' * 28 + '....'] * 2 +                           # 14-15 east exit lane (Route 29), grass like the route
    [S8 + '..' + ':' * 28 + T4] * 2 +                               # 16-17
    [S8 + '.' * 30 + T4] * 2 +                                      # 18-19 shore
    ['~' * 38 + T4] * 6                                             # 20-25 sea
)

MART = (20, 5)       # door (22,8)
CENTER = (26, 4)     # door (28,8)
HOUSES = [(11, 11), (19, 11), (27, 11)]   # doors (14,15) (22,15) (30,15); mailboxes (12,15) (20,15) (28,15)
TOWN_SIGN = (14, 7)


def build():
    mp = jmap.Map(PLAN)
    for bx, by, w in ((MART[0], MART[1] + 3, 4), (CENTER[0], CENTER[1] + 4, 5)):
        door = bx + 2
        mp.pathlike |= {(door - 1, by), (door, by), (door + 1, by)}
    mp.build()
    jmap.mart(mp, *MART)
    jmap.center(mp, *CENTER)
    for h in HOUSES:
        jmap.house(mp, *h)
    jmap.fence_sign(mp, *TOWN_SIGN)
    return mp


if __name__ == '__main__':
    build().write('CherrygroveCity')
