#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/Route30. See tools/jmap.py for the legend.
Crystal's Route 30 with 2 tree columns added on the west (so nothing walkable touches the
map edge), 4 extra columns on the east and room for FireRed-size houses."""
import jmap

PLAN = [
    'TTTTTTTTTTTTTTTTTTTTTTTTTT',  # 0   north end closed with trees until Route 31 exists (lane is x6-9)
    'TTTTTTTTTTTTTTTTTTTTTTTTTT',  # 1
    'TTTTTT....TTTT::::::::::TT',  # 2   Mr. Pokemon's yard x14-23, y2-9
    'TTTTTTvv..TTTT::::::::::TT',  # 3
    'TTTT......TT..::::::::::TT',  # 4
    'TTTT......TTF.::::::::::TT',  # 5
    'TT""......TT..::::::::::TT',  # 6
    'TT""......TT..::::::::::TT',  # 7
    'TT""......TT..::::::::::TT',  # 8
    'TT""......TT..::::::::::TT',  # 9
    'TT""....TTTTTT......TTTTTT',  # 10
    'TT""vvvvTTTTTT......TTTTTT',  # 11
    'TT""....TTTTTT..""""TTTTTT',  # 12
    'TT""....TTTTTT..""""TTTTTT',  # 13
    'TT..""....TTTT""TT""""TTTT',  # 14
    'TT..""....TTTT""TT""""TTTT',  # 15
    'TTTT""....TT....TTTT""TTTT',  # 16
    'TTTT""vvvvTT....TTTT""TTTT',  # 17
    'TTTT""....TT""TTTT""""TTTT',  # 18
    'TTTT""....TT""TTTT""""TTTT',  # 19
    'TTTT......TT""TT....TTTTTT',  # 20
    'TTTT.S....TT""TT....TTTTTT',  # 21
    'TTTT....TTTT..""""TTTTTTTT',  # 22
    'TTTT....TTTT..""""TTTTTTTT',  # 23
    'TTTT....TTTTTT""..TTTTTTTT',  # 24
    'TTTTvvv.TTTTTT""..TTTTTTTT',  # 25
    'TTTT....""TTTTTT..TTTTTTTT',  # 26
    'TTTT....""TTTTTT..TTTTTTTT',  # 27
    'TTTT....""""TT....TTTTTTTT',  # 28
    'TTTT....""""TT.S..TTTTTTTT',  # 29
    'TTTT................TTTTTT',  # 30
    'TTTT................TTTTTT',  # 31
    'TTTT............""""TTTTTT',  # 32
    'TTTT............""""TTTTTT',  # 33
    'TTTT..TTTT..""""""TTTTTTTT',  # 34
    'TTTT..TTTT..""""""TTTTTTTT',  # 35
    'TTTT..TTTTTTTT""""TTTTTTTT',  # 36
    'TTTTvvTTTTTTTT""""TTTTTTTT',  # 37
    'TTTT::::::::::""..~~~~TTTT',  # 38  berry house yard x4-13, y38-45
    'TTTT::::::::::""..~~~~TTTT',  # 39
    'TTTT::::::::::""..~~~~TTTT',  # 40
    'TTTT::::::::::""..~~~~TTTT',  # 41
    'TTTT::::::::::.F..~~~~TTTT',  # 42
    'TTTT::::::::::....~~~~TTTT',  # 43
    'TTTT::::::::::........TTTT',  # 44
    'TTTT::::::::::..S.....TTTT',  # 45
    'TTTTTTTT........TTTTTTTTTT',  # 46
    'TTTTTTTT........TTTTTTTTTT',  # 47
    'TTTTTTTT......""TTTTTTTTTT',  # 48
    'TTTTTTTTvvvvvv""TTTTTTTTTT',  # 49
    'TTTTTTTT..""""""TTTTTTTTTT',  # 50
    'TTTTTTTT..""""""TTTTTTTTTT',  # 51
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 52  south end (Cherrygrove City)
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 53
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 54
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 55
]
MR_POKEMON = (15, 3)    # door (18,7), mailbox (16,7)
BERRY = (5, 39)         # door (8,43), mailbox (6,43)


def build():
    mp = jmap.Map(PLAN)
    mp.build()
    jmap.house(mp, *MR_POKEMON)
    jmap.house(mp, *BERRY)
    return mp


if __name__ == '__main__':
    build().write('Route30')
