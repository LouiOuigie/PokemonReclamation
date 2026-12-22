"""CELEBI's three endings at the Ilex Forest shrine: caught, run from, knocked out; and whether it is back after.

Run (the CELEBI scenario): tools/reclamation.py build-playtest celebi, then
  tools/reclamation.py py tools/tests/check_celebi.py
Caught: KURT comes, and it is never back (FLAG_CAUGHT_CELEBI). Run from: not back while the player stays, back
on the next visit. Knocked out: gone (FLAG_CELEBI_FLEW_AWAY) until that flag is cleared, as a LEAGUE win does.
"""
import sys
from reclamation import defines, emu_run_line, open_target

BALLS = 0x430       # SaveBlock1's bagPocket_PokeBalls
CONST = defines('include/constants/flags.h', 'include/constants/items.h', 'include/constants/species.h',
                'include/constants/moves.h')
MOVES = [CONST['MOVE_' + m] for m in ('RECOVER', 'ANCIENT_POWER', 'FUTURE_SIGHT', 'HEAL_BELL')]


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'celebi')


def read_shrine(presses: int) -> bool:
    """Read the shrine from below; whether CELEBI's battle starts."""
    run('walk up 1', 'press UP', 'press A 4 60', f'mash A {presses} 120', 'frames 900')
    return not emu.in_overworld()


def visit(presses: int) -> bool:
    run('warp IlexForest 10 26', 'frames 60')
    return read_shrine(presses)


bad = 0
for ending in ('run from', 'caught', 'knocked out'):
    emu, _ = open_target('playtest')
    with emu:
        run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'setvar VAR_CELEBI_SCENE 5')
        met = visit(9)
        run('wait battle-menu 2400')
        mon = emu.party('gEnemyParty', 1)[0]
        met = met and (mon['species'], mon['level'], list(mon['moves'])) == (CONST['SPECIES_CELEBI'], 70, MOVES)
        if ending == 'run from':
            for _ in range(12):         # RUN, until it works
                if emu.in_overworld():
                    break
                run('press DOWN', 'press RIGHT', 'press A 4 200', 'mash B 4 60')
        elif ending == 'caught':
            emu.raw(f'w16 0x{emu.r32("gSaveBlock1Ptr") + BALLS:X} {CONST["ITEM_MASTER_BALL"]}')
            run('press RIGHT', 'press A 4 120', 'press RIGHT 4 60', 'press RIGHT 4 60', 'press A 4 40', 'press A 4 60', 'mash B 40 60')
        else:
            run('win')
        run('frames 120', 'shot', 'mash B 40 60', 'shot')
        caught, flew = emu.flag(CONST['FLAG_CAUGHT_CELEBI']), emu.flag(CONST['FLAG_CELEBI_FLEW_AWAY'])
        here = read_shrine(4)
        run('mash B 10 60')
        again = visit(4)
        if ending == 'knocked out':
            run('mash B 10 60', 'clearflag FLAG_CELEBI_FLEW_AWAY')
            met = met and visit(4)      # after a LEAGUE win
        ok = met and (caught, flew, here, again) == {'run from': (False, False, False, True), 'caught': (True, False, False, False),
                                                     'knocked out': (False, True, False, False)}[ending]
        bad += not ok
        print('ok    ' if ok else 'FAILED', ending, f'met={met} caught={caught} flew_away={flew} same_visit={here} next_visit={again}')
sys.exit(1 if bad else 0)
