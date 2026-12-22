"""HO-OH's three endings on the Tin Tower's roof: caught, run from, knocked out; and who stands there after.

Run (the HO-OH scenario): tools/reclamation.py build-playtest hooh, then
  tools/reclamation.py py tools/tests/check_ho_oh.py
Caught: never back (FLAG_FOUGHT_HO_OH), holding the SACRED ASH. Run from: back on the next climb. Knocked
out: gone (FLAG_HO_OH_FLEW_AWAY) until that flag is cleared, which a LEAGUE win does (rainbow-wing.txt).
"""
import sys
from reclamation import defines, emu_run_line, open_target

BALLS = 0x430       # SaveBlock1's bagPocket_PokeBalls
CONST = defines('include/constants/flags.h', 'include/constants/items.h', 'include/constants/species.h')


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'ho-oh')


def climb() -> bool:
    """Onto the ridge from the ladder; whether HO-OH's battle starts."""
    run('warp TinTower_Roof 9 12', 'frames 60', 'walk up 3', 'frames 700')
    return not emu.in_overworld()


bad = 0
for ending in ('run from', 'caught', 'knocked out'):
    emu, _ = open_target('playtest')
    with emu:
        run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
        emu.raw(f'w16 0x{emu.r32("gSaveBlock1Ptr") + BALLS:X} {CONST["ITEM_MASTER_BALL"]}')      # the ULTRA BALLs' slot
        met = climb()
        run('wait battle-menu 2400')
        mon = emu.party('gEnemyParty', 1)[0]
        met = met and (mon['species'], mon['level'], mon['item']) == (CONST['SPECIES_HO_OH'], 70, CONST['ITEM_SACRED_ASH'])
        if ending == 'run from':
            for _ in range(12):         # RUN, until it works
                if emu.in_overworld():
                    break
                run('press DOWN', 'press RIGHT', 'press A 4 200', 'mash B 4 60')
        elif ending == 'caught':
            run('press RIGHT', 'press A 4 120', 'press RIGHT 4 60', 'press RIGHT 4 60', 'press A 4 40', 'press A 4 60', 'mash B 60 60')
        else:
            run('win')
        run('mash B 10 60', 'shot')
        fought, flew = emu.flag(CONST['FLAG_FOUGHT_HO_OH']), emu.flag(CONST['FLAG_HO_OH_FLEW_AWAY'])
        again = climb()
        ok = met and (fought, flew, again) == {'run from': (False, False, True), 'caught': (True, False, False),
                                               'knocked out': (False, True, False)}[ending]
        bad += not ok
        print('ok    ' if ok else 'FAILED', ending, f'met={met} fought={fought} flew_away={flew} there_again={again}')
sys.exit(1 if bad else 0)
