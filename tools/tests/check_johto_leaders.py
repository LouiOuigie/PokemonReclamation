"""Johto's eight Leaders battle again in the Masters League, for whoever wants it (the project owner, 2026-12-24).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_johto_leaders.py [NAMES]
(all eight, four at a time, or only those named)
Before the summit each says what they always said. From it on they ask first; refusing costs nothing. Each has the
owner's team, trained, and battles as often as asked; their first battles and BADGES stay as they were.
Pictures: .reclamation/shots/johto-leaders/.
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from reclamation import GAME, ROOT, decode_text, defines, emu_run_line, flag_address, in_battle, open_target, read

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/opponents.h',
                'include/constants/vars.h', 'include/constants/species.h', 'include/constants/moves.h')
# name, map, where the player stands, the strongest's level, IV
LEADERS = [('FALKNER', 'VioletCity_Gym', (5, 2), 70, 17),
           ('BUGSY', 'AzaleaTown_Gym', (5, 8), 71, 19),
           ('WHITNEY', 'GoldenrodCity_Gym', (8, 4), 72, 21),
           ('MORTY', 'EcruteakCity_Gym', (5, 2), 73, 23),
           ('CHUCK', 'CianwoodCity_Gym', (4, 2), 74, 25),
           ('JASMINE', 'OlivineCity_Gym', (5, 4), 75, 27),
           ('PRYCE', 'MahoganyGym', (6, 4), 76, 29),
           ('CLAIR', 'BlackthornGym_1F', (5, 4), 77, 31)]
HEAL = ('warp CeruleanCity_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'johto-leaders')
PARTIES = read(f'{GAME}/src/data/trainer_parties.h')
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'johto-leaders')


def beaten(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, f'TRAINER_LEADER_{name}_MASTERS')
    return bool(emu.r8(addr) >> bit & 1)


def free() -> bool:
    return emu.in_overworld() and not emu.r8('sLockFieldControls')


def said_now() -> str:
    return ' '.join(decode_text(emu.read('gStringVar4', 400)).replace('?', ' ').split())


def go(where: str, xy: tuple[int, int]) -> None:
    run(f'warp {where} {xy[0]} {xy[1]}', 'frames 60', 'press UP 2 30')


def speak(key: str) -> str:
    """Talk, press KEY until the player is free or a battle starts, and return all that was said."""
    said = []
    run('press A 4 60')
    for _ in range(120):
        if free() or in_battle(emu):
            break
        if said_now() not in said:
            said.append(said_now())
        run(f'press {key} 4 30')
    return ' '.join(said)


def team(name: str) -> list[tuple]:
    block = re.search(rf'sParty_Leader{name.title()}Masters\[\] = \{{(.*?)\n\}};', PARTIES, re.S)[1]
    return [(CONST[f'SPECIES_{s}'], int(lv), CONST[f'ITEM_{it}'], [CONST[m.strip()] for m in mv.split(',')]) for lv, s, it, mv in
            re.findall(r'\.lvl = (\d+),.*?SPECIES_(\w+),.*?ITEM_(\w+),.*?\.moves = \{(.*?)\}', block, re.S)]


def battle(name: str, top: int) -> None:
    run('wait battle-menu 4000')
    check(f'{name}: the battle is with them', emu.r16('gTrainerBattleOpponent_A') == CONST[f'TRAINER_LEADER_{name}_MASTERS'])
    foes = [(m['species'], m['level'], m['item'], list(m['moves'])) for m in emu.party('gEnemyParty', count=6)]
    check(f'{name}: the team, items and moves as planned, {top - 5} to {top}', foes == team(name) and [f[1] for f in foes] == list(range(top - 5, top + 1)), foes)


def hp(name: str, mon: dict, iv: int) -> int:
    """The HP that a POKeMON of this level has with the planned IV and 85 EVs."""
    base = int(re.search(rf'\[SPECIES_{SPECIES[mon["species"]]}\] =\s*\{{.*?\.baseHP\s*= (\d+)', read(f'{GAME}/src/data/pokemon/species_info.h'), re.S)[1])
    return 1 if base == 1 else (2 * base + iv + 85 // 4) * mon['level'] // 100 + mon['level'] + 10


SPECIES = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
os.makedirs(SHOTS, exist_ok=True)
if len(sys.argv) == 1:                         # every Leader in a game of their own
    def alone(name: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, *sys.orig_argv[1:], name], cwd=ROOT, capture_output=True, text=True)
    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(alone, [leader[0] for leader in LEADERS]))
    print(''.join(p.stdout + p.stderr for p in done))
    raise SystemExit(any(p.returncode for p in done))

emu, _ = open_target('playtest')
mine = [leader for leader in LEADERS if leader[0] in sys.argv]
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'setvar VAR_MASTERS_LEAGUE 1')
    for name, where, xy, *_ in mine:
        go(where, xy)
        said = speak('A')
        check(f'{name}: the old words before the summit, and no battle', free() and len(said) > 20 and not in_battle(emu), said)
    for name, where, xy, top, iv in mine:
        run('setvar VAR_MASTERS_LEAGUE 2')
        go(where, xy)
        said = speak('B')
        run(f'shot {SHOTS}/{name.lower()}.png')
        check(f'{name}: asks first, and refusing costs nothing', free() and not beaten(name) and len(said) > 100, said)
        run(*HEAL)                             # the first move's PP
        go(where, xy)
        speak('A')
        battle(name, top)
        foes = emu.party('gEnemyParty', count=6)
        check(f'{name}: trained (IV {iv}, 85 EVs)', [m['max_hp'] for m in foes] == [hp(name, m, iv) for m in foes], [m['max_hp'] for m in foes])
        check(f"{name}: Johto's Leader theme", emu.r32(emu.addr('gMPlayInfo_BGM')) == emu.addr('mus_vs_johto_gym_leader'))
        run(f'shot {SHOTS}/{name.lower()}-battle.png', 'win 60000')
        for _ in range(150):
            if free():
                break
            run('press B 4 30')
        check(f'{name}: beaten', beaten(name) and free())
        go(where, xy)
        said = speak('B')
        check(f'{name}: offers another battle', free() and len(said) > 40, said)
        speak('A')
        battle(name, top)
        run('win 60000', 'mash B 60 30')
        check(f'{name}: the second win ends as the first', free())
raise SystemExit(bool(bad))
