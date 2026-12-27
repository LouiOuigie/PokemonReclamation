"""In the Masters League no Kanto Gym's Leader can be reached only with CUT (the project owner, 2026-12-23, for ERIKA).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_gym_ways.py [ROM]
Before the League ERIKA's two trees stand, as in FireRed. After the summit the player walks, pressing real keys, from
CELADON's POKeMON CENTER to ERIKA, and from the other cities' to their GYM's door, cutting nothing and on dry land.
VERMILION's is the exception: its tree stands, and SURF goes around it. In JOHTO, CHUCK's three boulders bar the way
until the summit and are gone afterwards, so nobody needs STRENGTH for his other battle (2026-12-27).
"""
import sys
from collections import deque
from reclamation import Grid, emu_run_line, find_map, open_target

KEYS = {(0, 1): 'DOWN', (0, -1): 'UP', (1, 0): 'RIGHT', (-1, 0): 'LEFT'}
CITIES = ('PewterCity', 'CeruleanCity', 'FuchsiaCity', 'SaffronCity', 'CinnabarIsland', 'ViridianCity')
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'gym-ways')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def trees(name: str) -> set[tuple[int, int]]:
    return {(o['x'], o['y']) for o in find_map(name).json['object_events'] if o.get('graphics_id') == 'OBJ_EVENT_GFX_CUT_TREE'}


def water(grid: Grid) -> set[tuple[int, int]]:
    return {p for p, b in grid.mb.items() if 0x10 <= b <= 0x1B}


def walk(name: str, to: tuple[int, int], avoid: set[tuple[int, int]]) -> bool:
    """One key at a time along the shortest way; a square someone stands on is tried again, then gone around."""
    grid, stuck = Grid.of(find_map(name)), 0
    avoid = avoid | water(grid)
    for _ in range(600):
        here = emu.player()[2:4]
        if here == to:
            return True
        came, todo = {here: None}, deque([here])
        while todo and to not in came:
            at = todo.popleft()
            for n in grid.steps(*at, avoid):
                if n not in came:
                    came[n] = at
                    todo.append(n)
        if to not in came:
            return False
        step = to
        while came[step] != here:
            step = came[step]
        dx, dy = step[0] - here[0], step[1] - here[1]
        run(f'press {KEYS[(dx > 0) - (dx < 0), (dy > 0) - (dy < 0)]} 6 14')
        stuck = stuck + 1 if emu.player()[2:4] == here else 0
        if stuck == 6:
            avoid.add(step)
            stuck = 0
    return False


def center(city: str) -> tuple[int, int]:
    w = next(w for w in find_map(city).json['warp_events'] if 'POKEMON_CENTER' in w['dest_map'])
    return w['x'], w['y'] + 1


def door(city: str) -> tuple[int, int]:
    w = next(w for w in find_map(city).json['warp_events'] if w['dest_map'] == find_map(city + '_Gym').id)
    return w['x'], w['y'] + 1


def go(name: str, at: tuple[int, int]) -> None:
    run(f'warp {name} {at[0]} {at[1]}', 'frames 200')


def solid(at: tuple[int, int], key: str) -> bool:
    """Pressing KEY does not move the player (from beside a tree)."""
    run(f'press {key} 20 20')
    return emu.player()[2:4] == at


with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setvar VAR_MASTERS_RIVAL_PLACE 0', 'setvar VAR_MASTERS_LEAGUE 0')
    go('CeladonCity', (40, 34))
    outside = solid((40, 34), 'DOWN')
    go('CeladonCity_Gym', (6, 9))
    check("before the League ERIKA's two trees stand", outside and solid((6, 9), 'UP'), outside)
    run('setvar VAR_MASTERS_LEAGUE 3', *(f'setflag TRAINER_{t}' for t in (
        'BRENDAN_MASTERS_BULBASAUR', 'BRENDAN_MASTERS_SQUIRTLE', 'BRENDAN_MASTERS_CHARMANDER', 'LASS_KAY', 'BEAUTY_BRIDGET',
        'PICNICKER_TINA', 'MAY_MASTERS_BULBASAUR', 'BEAUTY_TAMIA', 'BEAUTY_LORI', 'LASS_LISA', 'COOLTRAINER_MARY')),
        'setflag FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY')         # CINNABAR's GYM is unlocked
    go('CeladonCity', center('CeladonCity'))
    there = walk('CeladonCity', door('CeladonCity'), trees('CeladonCity') - {(40, 35)})
    check('CELADON CITY: from the POKeMON CENTER to the GYM', there, emu.player())
    run('press UP 20 200')
    check('and in', emu.player()[:2] == (find_map('CeladonCity_Gym').group, find_map('CeladonCity_Gym').num), emu.player())
    there = walk('CeladonCity_Gym', (6, 5), trees('CeladonCity_Gym') - {(6, 8)})
    check('through the GYM to ERIKA', there, emu.player())
    run('press UP 4 20', 'shot .reclamation/erika-no-cut.png')
    for city in CITIES:
        go(city, center(city))
        check(f'{city}: to the GYM without CUT', walk(city, door(city), trees(city)), emu.player())
    beaten = [f'setflag TRAINER_BLACK_BELT_{t}' for t in ('YOSHI', 'LAO', 'NOB', 'LUNG')] + [
        'setflag FLAG_JOHTO_BADGE05_GET', 'setflag FLAG_HIDE_CIANWOOD_GYM_BOULDER', 'setflag FLAG_GOT_TM01_FROM_CHUCK']
    for league in (0, 2):               # CHUCK is beaten in both, as in a save from before
        run(*beaten, f'setvar VAR_MASTERS_LEAGUE {league}')
        go('CianwoodCity_Gym', (4, 8))
        people = [emu.addr('gObjectEvents') + 0x24 * i for i in range(16)]
        spots = {(emu.r16(p + 0x10) - 7, emu.r16(p + 0x12) - 7) for p in people if emu.r8(p) & 1}
        run(f'shot .reclamation/shots/chuck-boulders-{league}.png')
        there = [rock in spots for rock in ((3, 7), (4, 7), (5, 7))]
        check(f"CHUCK's boulders are {'gone after' if league else 'there before'} the summit", there == [not league] * 3, there)
    go('CianwoodCity_Gym', (4, 16))
    check('through the GYM to CHUCK without STRENGTH', walk('CianwoodCity_Gym', (4, 2), set()), emu.player())
    run('press UP 4 20', 'press A 4 90', 'shot .reclamation/shots/chuck-rematch.png')
    check('and he speaks', bool(emu.r8('sLockFieldControls')))
    run('mash B 20 40')
    grid = Grid.of(find_map('VermilionCity'))
    ways = [door('VermilionCity') in grid.reach([center('VermilionCity')], avoid)
            for avoid in (trees('VermilionCity') | water(grid), water(grid), trees('VermilionCity'))]
    check('VermilionCity: to the GYM with CUT or with SURF, not without both (map data)', ways == [False, True, True], ways)
sys.exit(bool(bad))
