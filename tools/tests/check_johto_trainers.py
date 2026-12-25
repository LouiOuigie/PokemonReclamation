"""Johto's trainers all want another battle since the Masters League's summit (the project owner, 2026-12-25).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_johto_trainers.py [NAMES]
(everyone, six games side by side, or only the trainers named, as SAGE_CHOW)
A saved game whose summit was before this existed: every ordinary trainer beaten once wants another battle after the next
map loads, once; the story's battles stay won. Then every one of them is talked to: the battle is with them, the
strongest at their own level (50 on ROUTE 30 to 66 on VICTORY ROAD), all fully grown; and those who once gave something do not give it again.
"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from reclamation import GAME, ROOT, Grid, decode_text, defines, emu_run_line, find_map, flag_address, in_battle, open_target, read

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/opponents.h',
                'include/constants/vars.h', 'include/constants/species.h', 'include/constants/moves.h')
SPECIES = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
LEVELS = {m[1]: int(m[2]) for m in re.finditer(r'\{TRAINER_(\w+), (\d+)\}', read(f'{GAME}/src/data/masters_league_levels.h'))}
TRAINERS = list(LEVELS)
GROWS = {m[1] for m in re.finditer(r'\[SPECIES_(\w+)\]\s*= \{\{', read(f'{GAME}/src/data/pokemon/evolution.h'))}
STORY = ('LEADER_FALKNER', 'ROCKET_GRUNT_SLOWPOKE_WELL_1', 'SILVER_AZALEA_TOTODILE', 'EUSINE_CIANWOOD', 'ELITE_FOUR_WILL')
GIFTS = {'ELDER_LI': 'HM05', 'COOLTRAINER_KATE': 'SOFT_SAND'}
FACE = {'UP': (0, 1), 'DOWN': (0, -1), 'LEFT': (1, 0), 'RIGHT': (-1, 0)}
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'johto-trainers')


def beaten(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, 'TRAINER_' + name)
    return bool(emu.r8(addr) >> bit & 1)


def free() -> bool:
    return emu.in_overworld() and not emu.r8('sLockFieldControls')


def settle(key: str = 'B') -> None:
    for _ in range(200):
        if free():
            return
        run(f'press {key} 4 20')


def people() -> dict[str, tuple[str, dict]]:
    """Where each trainer stands: the WISE TRIO in TIN TOWER, where they are once SUICUNE has been met."""
    groups, found = json.loads(read(f'{GAME}/data/maps/map_groups.json')), {}
    for where in groups['gMapGroup_JohtoTowns'] + groups['gMapGroup_JohtoRoutes']:
        scripts = re.split(r'^(\w+)::', read(f'{GAME}/data/maps/{where}/scripts.inc'), flags=re.M)
        fights = {label: m[1] for label, body in zip(scripts[1::2], scripts[2::2]) if (m := re.search(r'trainerbattle_(?:single|double|no_intro) TRAINER_(\w+)', body))}
        fights |= {f'MtMortar_1F_Inside_EventScript_{who}': name for who, name in (('Hank', 'BLACK_BELT_HANK'), ('Kiyo', 'KARATE_KING_KIYO'))}
        for person in json.loads(read(f'{GAME}/data/maps/{where}/map.json')).get('object_events') or []:
            if (name := fights.get(person.get('script'))) in TRAINERS and (name not in found or where == 'TinTower_1F'):
                found[name] = where, person
    return found


def stand(where: str, person: dict) -> tuple[str, int, int]:
    grid = Grid.of(find_map(where))
    taken = {(o['x'], o['y']) for o in grid.rec.json['object_events']}
    for key, (dx, dy) in FACE.items():
        at = person['x'] + dx, person['y'] + dy
        if grid.free.get(at) and at not in taken and at not in grid.warps and grid.elev[at] == grid.elev[person['x'], person['y']]:
            return key, *at
    raise SystemExit(f'nowhere to stand beside {person}')


def talk(name: str) -> bool:
    where, person = PEOPLE[name]
    key, x, y = stand(where, person)
    run(f'warp {where} {x} {y}', 'frames 50')
    for _ in range(60):                       # someone else may see the player first; their battle is won and the talk tried again
        if in_battle(emu):
            break
        if free():
            run(f'press {key} 2 12')
        run('press A 4 30')
    run('wait battle-menu 4000')
    return emu.r16('gTrainerBattleOpponent_A') == CONST['TRAINER_' + name]


def win() -> None:
    """With AERIAL ACE in the first slot: nobody is immune to it, and it never misses."""
    for mon in (0, 2):                        # struct BattlePokemon: moves at 0x0C, PP at 0x24
        at = emu.addr('gBattleMons') + 0x58 * mon
        run(f"w16 {at + 0xC} {CONST['MOVE_AERIAL_ACE']}", f'w8 {at + 0x24} 20')
    run('win 60000')


names = [n for n in sys.argv[1:] if n in TRAINERS]
if not names:
    def part(some: list[str]) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, *sys.orig_argv[1:], *some], cwd=ROOT, capture_output=True, text=True)
    with ThreadPoolExecutor(6) as pool:
        done = list(pool.map(part, [TRAINERS[i::18] for i in range(18)]))
    print(''.join(p.stdout + p.stderr for p in done))
    raise SystemExit(any(p.returncode for p in done))

PEOPLE = people()
emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    run(*(f'setflag TRAINER_{n}' for n in (*TRAINERS, *STORY)))
    run('setflag FLAG_GOT_HM05_FROM_ELDER', 'setflag FLAG_GOT_SOFT_SAND_FROM_KATE', 'setflag FLAG_MOVED_MT_MORTAR_BOULDER',
        'setflag FLAG_GOT_TYROGUE_FROM_KIYO', 'setflag FLAG_FOUGHT_SUICUNE', 'setvar VAR_MAP_SCENE_TIN_TOWER_1F 1',
        'setvar VAR_MAP_SCENE_SPROUT_TOWER_3F 1', 'setvar VAR_MASTERS_LEAGUE 1', 'warp VioletCity 20 20', 'frames 60')
    if 'SAGE_CHOW' in names:
        check('before the summit everyone stays beaten', all(map(beaten, TRAINERS)) and emu.var(CONST['VAR_MASTERS_JOHTO']) == 0)
    run('setvar VAR_MASTERS_LEAGUE 3', 'warp VioletCity 21 20', 'frames 60')   # as a save long past the summit
    if 'SAGE_CHOW' in names:
        check('after it all want another battle', not any(map(beaten, TRAINERS)) and emu.var(CONST['VAR_MASTERS_JOHTO']) == 1, [*filter(beaten, TRAINERS)])
        check("the story's battles stay won", all(map(beaten, STORY)))
    for n, name in enumerate(names):
        right = False
        for _ in range(8):
            right = talk(name)
            if right:
                break
            win()                             # another trainer saw the player first
            settle()
        if n == 0:
            check('the first one explained', emu.var(CONST['VAR_MASTERS_JOHTO']) == 2)
        team = [(SPECIES[m['species']], m['level']) for m in emu.party('gEnemyParty', 6) if m['species']]
        check(f'{name}: {team}', right and max(lv for _, lv in team) == LEVELS[name] and not any(s in GROWS for s, _ in team), emu.r16('gTrainerBattleOpponent_A'))
        party, item = emu.r8('gPlayerPartyCount'), CONST.get(f"ITEM_{GIFTS.get(name)}")
        win()
        said = ''
        for _ in range(200):
            if free():
                break
            said += decode_text(emu.read('gStringVar4', 200))
            run('press B 4 20')
        check(f'{name}: beaten, and the player can go on', beaten(name) and free())
        if item or name == 'KARATE_KING_KIYO':
            check(f'{name}: gives nothing twice', 'FLASH HM' not in said and 'received' not in said and emu.r8('gPlayerPartyCount') == party, said[-300:])
        run('warp CeruleanCity_PokemonCenter_1F 7 4', 'frames 50')
        if n == 0:
            check('and stays beaten on another map', beaten(name))
raise SystemExit(bool(bad))
