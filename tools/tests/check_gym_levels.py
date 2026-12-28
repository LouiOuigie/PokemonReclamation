"""No Gym trainer is above their Leader in the Masters League, in KANTO or JOHTO, however far the player is.

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_gym_levels.py
Every ordinary trainer of the sixteen Gyms is battled right after the summit and again after BLUE: each time the
strongest is at the table's level (masters_league_levels.h), below the strongest of the Leader's rematch team.
"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor

from reclamation import GAME, Emu, Grid, debug_rom, defines, emu_run_line, find_map, in_battle, read

CONST = defines('include/constants/opponents.h')
TABLE = read(f'{GAME}/src/data/masters_league_levels.h')
LEVEL = {m[1] or m[2]: int(m[3]) for m in re.finditer(r'(?:\[TRAINER_(\w+)\] = |\{TRAINER_(\w+), )(\d+)', TABLE)}
ENTRIES, PARTIES = read(f'{GAME}/src/data/trainers.h'), read(f'{GAME}/src/data/trainer_parties.h')
KANTO = {'BROCK': 'PewterCity_Gym', 'MISTY': 'CeruleanCity_Gym', 'LT_SURGE': 'VermilionCity_Gym', 'ERIKA': 'CeladonCity_Gym',
         'KOGA': 'FuchsiaCity_Gym', 'SABRINA': 'SaffronCity_Gym', 'BLAINE': 'CinnabarIsland_Gym', 'GIOVANNI': 'ViridianCity_Gym'}
JOHTO = {'FALKNER': 'VioletCity_Gym', 'BUGSY': 'AzaleaTown_Gym', 'WHITNEY': 'GoldenrodCity_Gym', 'MORTY': 'EcruteakCity_Gym',
         'CHUCK': 'CianwoodCity_Gym', 'JASMINE': 'OlivineCity_Gym', 'PRYCE': 'MahoganyGym', 'CLAIR': 'BlackthornGym_1F BlackthornGym_2F'}
STAGES = {'after the summit': 3, 'after BLUE': 6}     # VAR_MASTERS_LEAGUE
FACE = {'UP': (0, 1), 'DOWN': (0, -1), 'LEFT': (1, 0), 'RIGHT': (-1, 0)}


def leader_top(leader: str) -> int:
    party = re.search(rf'\[TRAINER_LEADER_{leader}_MASTERS\] = .*?\((sParty_\w+)\)', ENTRIES, re.S)[1]
    return max(map(int, re.findall(r'\.lvl = (\d+)', re.search(rf'{party}\[\] = \{{(.*?)\n\}};', PARTIES, re.S)[1])))


def cases() -> list[tuple]:
    found = []
    for leader, maps in (KANTO | JOHTO).items():
        for where in maps.split():
            fights = dict(re.findall(r'^(\w+)::\n(?:(?!\w+::).*\n)*?\ttrainerbattle_(?:single|double) TRAINER_(\w+)', read(f'{GAME}/data/maps/{where}/scripts.inc'), re.M))
            people = json.loads(read(f'{GAME}/data/maps/{where}/map.json'))['object_events']
            here = [(fights[p['script']], p) for p in people if fights.get(p.get('script')) in LEVEL
                    and p['flag'] != 'FLAG_TEMP_3']           # DIANA and TUCKER: WALLACE and WATTSON have their places since the summit
            found += [(leader, where, name, person, [n for n, _ in here], stage) for name, person in here for stage in STAGES]
    return found


def battle(case: tuple) -> bool:
    leader, where, name, person, everyone, stage = case
    emu = Emu(debug_rom('playtest'))
    run = lambda *lines: [emu_run_line(emu, line, 'gym-levels') for line in lines]
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', f'setvar VAR_MASTERS_LEAGUE {STAGES[stage]}', 'setvar VAR_MASTERS_JOHTO 2')
    run(*(f'setflag FLAG_JOHTO_BADGE0{b}_GET' for b in range(1, 9)), 'setflag FLAG_BEAT_JOHTO_LEAGUE', 'clearflag FLAG_LOCKOUT_ACTIVE')
    if stage == 'after BLUE':
        run(*(f'setflag TRAINER_LEADER_{k}_MASTERS' for k in KANTO))
    run(*(f"{'clearflag' if n == name else 'setflag'} TRAINER_{n}" for n in everyone))   # nobody else sees the player first
    grid = Grid.of(find_map(where))
    taken = {(o['x'], o['y']) for o in grid.rec.json['object_events']}
    for key, (dx, dy) in FACE.items():
        at = person['x'] + dx, person['y'] + dy
        if grid.free.get(at) and at not in taken and at not in grid.warps and grid.elev[at] == grid.elev[person['x'], person['y']]:
            break
    run(f'warp {where} {at[0]} {at[1]}', 'frames 50')
    for _ in range(60):
        if in_battle(emu):
            break
        run(f'press {key} 2 12', 'press A 4 30')
    run('wait battle-menu 4000')
    levels = [m['level'] for m in emu.party('gEnemyParty', 6) if m['species']]
    right = emu.r16('gTrainerBattleOpponent_A') == CONST['TRAINER_' + name]
    emu.close()
    ok = right and max(levels) == LEVEL[name] < leader_top(leader)
    print('ok    ' if ok else 'FAILED', f'{where}, {stage}: {name} {levels}, the table says {LEVEL[name]}; {leader} {leader_top(leader)}', flush=True)
    return ok


with ThreadPoolExecutor(6) as pool:
    sys.exit(not all(list(pool.map(battle, cases()))))
