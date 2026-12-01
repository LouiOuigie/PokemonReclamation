#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/Route46. See tools/jmap.py for the legend.
Crystal's Route 46, simplified: the gate at the south end only reaches the lower area;
every way north is a one-way ledge. G = north face of the Route 29 gate (from Route 5)."""
import jmap

PLAN = [
    'TTTTTTTTTTTTTTTTTTTT',  # 0   north end closed with trees until Route 45 exists
    'TTTTTTTTTTTTTTTTTTTT',  # 1
    'TT................TT',  # 2
    'TT................TT',  # 3
    'TT..TTTTTTTTTT....TT',  # 4
    'TT..TTTTTTTTTT....TT',  # 5
    'TT..TT.FF.........TT',  # 6
    'TT..TT............TT',  # 7
    'TT..TT............TT',  # 8
    'TT..TTvvvvvvvv....TT',  # 9
    'TT................TT',  # 10
    'TT................TT',  # 11
    'TTTTTTTTTTTTvvvvvvTT',  # 12
    'TTTTTTTTTTTT......TT',  # 13
    'TT......<.........TT',  # 14
    'TT......<.........TT',  # 15
    'TT....TTwvvvvvTTTTTT',  # 16
    'TT....TT......TTTTTT',  # 17
    'TT..TTTT......TTTTTT',  # 18
    'TT..TTTT......TTTTTT',  # 19
    'TT..TTTT......TTTTTT',  # 20
    'TTvvTTTT......TTTTTT',  # 21
    'TT""""<.......TTTTTT',  # 22
    'TT""""<.......TTTTTT',  # 23
    'TT""""<.......TTTTTT',  # 24
    'TT""""wvvvvvvvTTTTTT',  # 25
    'TTTT""""""""""TTTTTT',  # 26  lower area (reachable from the gate)
    'TTTT""""""""""TTTTTT',  # 27
    'TTTT""....""""TTTTTT',  # 28
    'TTTT""...S""""TTTTTT',  # 29
    'TTTT........""TTTTTT',  # 30
    'TTTT........""TTTTTT',  # 31
    'TTTTTT......TTTTTTTT',  # 32
    'TTTTTT......TTTTTTTT',  # 33
] + ['TTTTTT......TTTTTTTT'] * 8      # 34-41 gate, stamped below
GATE = (6, 34)   # entry tiles (8,34) (9,34)


def build():
    mp = jmap.Map(PLAN)
    mp.build()
    mp.stamp(jmap.load('Route5', 48), 22, 32, 6, 8, *GATE)
    return mp


if __name__ == '__main__':
    build().write('Route46')
