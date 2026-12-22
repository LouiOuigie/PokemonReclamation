"""The way between KANTO's League gate (Route 22), JOHTO's (Route 26) and ROUTE 28, walked in the emulator.

Run (the MT. SILVER scenario, where KANTO is open and BLUE is on the mountain): tools/reclamation.py build-playtest mtsilver, then
  tools/reclamation.py py tools/tests/check_league_gates.py
KANTO's gate has a west doorway to JOHTO's gate, whose east doorway leads back and whose west doorway leads to
ROUTE 28. Until KANTO is open again (VAR_KANTO_OPEN) there is wall where the doorway is, as in FireRed.
"""
from reclamation import map_name, emu_run_line, open_target

bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'league-gates')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def at() -> tuple:
    g, n, x, y = emu.player()[:4]
    return map_name(g, n), x, y


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL')
    # in from Route 22, onto the mat of the room that is now a column wider
    run('warp Route22 8 6', 'frames 40', 'walk up 1', 'frames 80', 'shot')
    check("Route 22's door leads onto the gate's mat", at() == ('Route22_NorthEntrance', 8, 10), at())
    # the six statues stand on rows 3, 6 and 9; row 5 is clear from wall to wall
    run('walk up 5', 'walk left 6', 'walk down 1', 'walk left 1', 'shot', 'walk left 1', 'frames 80', 'shot')
    check("the west doorway leads to JOHTO's gate, at its east doorway", at() == ('VictoryRoadGate', 15, 6), at())
    run('walk left 1', 'walk up 1', 'walk left 12', 'walk down 1', 'walk left 1', 'shot', 'walk left 1', 'frames 80', 'shot')
    check('and its west doorway to ROUTE 28', at()[0] == 'Route28', at())
    run('walk up 1', 'frames 80')
    check("back into JOHTO's gate", at() == ('VictoryRoadGate', 1, 6), at())
    run('walk right 1', 'walk up 1', 'walk right 12', 'walk down 1', 'walk right 2', 'frames 80', 'shot')
    check("and through its east doorway into KANTO's gate", at() == ('Route22_NorthEntrance', 1, 6), at())
    run('walk right 1', 'walk up 1', 'walk right 6', 'walk down 6', 'frames 80', 'shot')
    check('and out onto Route 22', at()[0] == 'Route22', at())
    # before KANTO is open again: FireRed's room
    run('setvar VAR_KANTO_OPEN 0', 'walk up 1', 'frames 80', 'walk up 5', 'walk left 6', 'walk down 1', 'walk left 3', 'frames 80', 'shot')
    check('while KANTO is not open there is wall: nobody leaves by the west', at() == ('Route22_NorthEntrance', 1, 6), at())
    run('walk right 1', 'walk up 1', 'walk right 6', 'walk up 3', 'frames 120', 'mash A 6 60', 'mash B 6 40', 'walk up 4', 'frames 80', 'shot')
    check('the badge guard lets the player through to Route 23', at()[0] == 'Route23', at())
raise SystemExit(bool(bad))
