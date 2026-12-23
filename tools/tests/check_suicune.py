"""SUICUNE in the Tin Tower can be battled again after the player runs from it or loses to it.

Run: tools/reclamation.py rebuild-all tintower --no-release, then
  tools/reclamation.py py tools/tests/check_suicune.py [ROM]
Run from: it waits where the player can reach it, also after leaving and coming back. (It used to go back behind
the dais, out of reach for good; wren's playtest, 2026-12-23.) Lost to: the whole scene plays again, EUSINE with it.
"""
import sys
from reclamation import decode_text, defines, emu_run_line, map_name, open_target

CONST = defines('include/constants/flags.h', 'include/constants/vars.h', 'include/constants/species.h')
ROM = sys.argv[1] if len(sys.argv) > 1 else 'tintower'


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'suicune')


def battle() -> bool:
    """Whether SUICUNE's battle has started."""
    run('wait battle-menu 2400')
    return not emu.in_overworld() and emu.party('gEnemyParty', 1)[0]['species'] == CONST['SPECIES_SUICUNE']


def enter() -> None:
    run('warp TinTower_1F 9 14', 'frames 60')


def talk() -> bool:
    run('walk up 3', 'press UP', 'press A 4 200')
    return not emu.in_overworld() and battle()


def flee() -> None:
    for _ in range(40):
        if emu.in_overworld():
            break
        run('press DOWN', 'press RIGHT', 'press A 4 200', 'mash B 4 60')


def eusine() -> bool:
    """Page through whatever is said; whether EUSINE is among it."""
    said = ''
    for _ in range(120):
        said += decode_text(emu.read('gStringVar4', 60))
        run('press B 4 16')
    return 'EUSINE' in said


bad = 0
for ending in ('run from', 'lost to'):
    emu, _ = open_target(ROM)
    with emu:
        run('boot')
        mon = emu.addr('gPlayerParty')
        if ending == 'lost to':             # one POKéMON, asleep, with 1 HP
            run(f'w16 {mon + 86:#x} 1', f'w32 {mon + 80:#x} 7', *(f'w16 {mon + 100 * i + 86:#x} 0' for i in range(1, 6)))
        enter()
        first = battle()
        if ending == 'run from':
            flee()
            came = eusine()
            run('warp EcruteakCity 36 8', 'frames 60')
            enter()
            again = talk()
        else:
            for _ in range(300):
                if emu.in_overworld() and not emu.r8('sLockFieldControls') and map_name(*emu.player()[:2]) != 'TinTower_1F':
                    break
                run('press A 4 26')
            for i in range(6):
                run(f'w16 {mon + 100 * i + 86:#x} {emu.r16(mon + 100 * i + 88)}', f'w32 {mon + 100 * i + 80:#x} 0')
            enter()
            again = bool(emu.r8('sLockFieldControls')) and battle()     # locked: the scene has begun
            if again:
                run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'win')
            came = again and eusine()
        ok = first and again and came
        bad += not ok
        print('ok    ' if ok else 'FAILED', f'{ending}: battled={first} battled_again={again} eusine={came}')
sys.exit(bool(bad))
