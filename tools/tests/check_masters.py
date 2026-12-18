"""The Masters League, part 1: who fights with what before and after the summit, and BROCK's rematch.

Run (the MASTERS scenario): tools/tbd.py build-playtest masters, then
  tools/tbd.py py tools/tests/check_masters.py
Before the summit a Kanto trainer has his old team. After it: beaten trainers want another battle, the first
one explains, every team is grown up at the table's level; the Sevii Islands' and Team Rocket's do not change.
BROCK has the project owner's team with IV 17 and EV 85, gives TM37 once, and battles again when asked.
"""
import re, sys
from tbd import GAME, defines, emu_run_line, open_target, read

CONST = defines('include/constants/flags.h', 'include/constants/items.h', 'include/constants/species.h',
                'include/constants/moves.h', 'include/constants/opponents.h', 'include/constants/vars.h')
NAME = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
LEVEL = {m[1]: int(m[2]) for m in re.finditer(r'\[TRAINER_(\w+)\] = (\d+)', read(f'{GAME}/src/data/masters_league_levels.h'))}
bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'masters')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def beaten(trainer: str) -> bool:
    return bool(emu.flag(0x500 + CONST['TRAINER_' + trainer]))


def foes(n: int) -> list[tuple[str, int]]:
    return [(NAME[m['species']], m['level']) for m in emu.party('gEnemyParty', n)]


def talk(where: str, face: str, presses: int) -> None:
    run(f'warp {where}', 'frames 60', f'press {face}', 'press A 4 60', f'mash A {presses} 60', 'wait battle-menu 3000')


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    talk('PewterCity_Gym 3 9', 'UP', 3)
    check('before the summit LIAM has his old team', foes(2) == [('GEODUDE', 10), ('SANDSHREW', 11)], foes(2))
    run('win', 'mash B 10 40')
    check('LIAM is beaten', beaten('CAMPER_LIAM'))
    run('setflag TRAINER_PICNICKER_CLAIRE', 'warp IndigoPlateau_Exterior 11 7', 'frames 200', 'mash B 330 20', 'frames 200')
    check('the summit ends when the player lands by the door', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 2)
    check('LIAM wants another battle', not beaten('CAMPER_LIAM'))
    talk('PewterCity_Gym 3 9', 'UP', 14)
    want = LEVEL['CAMPER_LIAM']
    check('LIAM has grown up', foes(2) == [('GOLEM', want - 1), ('SANDSLASH', want)], foes(2))
    check('he explained first', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 3)
    run('win', 'mash B 10 40')
    check('LIAM is beaten again', beaten('CAMPER_LIAM'))
    talk('PewterCity_Gym 6 6', 'UP', 14)
    team = foes(6)
    check("BROCK's team", team == [('TYRANITAR', 69), ('GOLEM', 65), ('CRADILY', 66), ('AERODACTYL', 67), ('OMASTAR', 68), ('REGIROCK', 70)], team)
    run('shot')
    print('      BROCK, as the game stores him:', emu.party('gEnemyParty', 6)[0])
    run('win 60000', 'mash B 60 40', 'shot')
    check('BROCK gave TM37', bool(emu.flag(CONST['FLAG_GOT_TM37_FROM_BROCK'])))
    run('press UP', 'press A 4 60', 'mash A 8 60', 'wait battle-menu 3000')
    check('BROCK battles again', foes(1) == [('TYRANITAR', 69)], foes(1))
sys.exit(1 if bad else 0)
