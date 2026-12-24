"""Hoenn's ELITE FOUR and STEVEN, the Masters League's guests (2026-12-24).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_hoenn_guests.py
Nobody is there before the summit; STEVEN comes only once the other four are beaten. Refusing costs nothing. Each
has the project owner's team with trained POKéMON, says where the next one is, stays, and battles again. Nobody
stands in anybody's way. Pictures: .reclamation/shots/hoenn/.
"""
import os, re
from reclamation import GAME, ROOT, Grid, decode_text, defines, emu_run_line, find_map, flag_address, in_battle, open_target, read

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/opponents.h',
                'include/constants/vars.h', 'include/constants/species.h', 'include/constants/moves.h')
# name, map, where they stand, the first of their levels, the next one's place as the hint says it
GUESTS = [('SIDNEY', 'DarkCave_BlackthornEntrance', (20, 5), 73, 'TOWER'),
          ('PHOEBE', 'PokemonTower_7F', (11, 3), 74, 'ICE PATH'),
          ('GLACIA', 'IcePath_1F', (27, 3), 75, 'DEN'),
          ('DRAKE', 'DragonsDen_B1F', (26, 4), 76, 'MT. MOON'),
          ('STEVEN', 'MtMoon_B2F', (16, 9), 79, '')]
HEAL = ('warp CeruleanCity_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'hoenn')
PARTIES = read(f'{GAME}/src/data/trainer_parties.h')
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'hoenn')


def trainer(name: str) -> str:
    return f"TRAINER_{'CHAMPION' if name == 'STEVEN' else 'ELITE_FOUR'}_{name}_MASTERS"


def beaten(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, trainer(name))
    return bool(emu.r8(addr) >> bit & 1)


def free() -> bool:
    return emu.in_overworld() and not emu.r8('sLockFieldControls')


def go(where: str, xy: tuple[int, int]) -> None:
    run(f'warp {where} {xy[0]} {xy[1] + 1}', 'frames 60', 'press UP 2 30')


def speak(key: str) -> str:
    """Talk, press KEY until the player is free or a battle starts, and return all that was said."""
    said, run_on = [], 0
    run('press A 4 60')
    while not free() and not in_battle(emu) and run_on < 120:
        text = ' '.join(decode_text(emu.read('gStringVar4', 400)).replace('?', ' ').split())
        if text not in said:
            said.append(text)
        run(f'press {key} 4 30')
        run_on += 1
    return ' '.join(said)


def team(name: str) -> list[tuple]:
    block = re.search(rf'sParty_\w*{name.title()}Masters\[\] = \{{(.*?)\n\}};', PARTIES, re.S)[1]
    return [(CONST[f'SPECIES_{s}'], int(lv), CONST[f'ITEM_{it}'], [CONST[m.strip()] for m in mv.split(',')]) for lv, s, it, mv in
            re.findall(r'\.lvl = (\d+),.*?SPECIES_(\w+),.*?ITEM_(\w+),.*?\.moves = \{(.*?)\}', block, re.S)]


def battle(name: str) -> None:
    run('wait battle-menu 4000')
    check(f'{name}: the battle is with them', emu.r16('gTrainerBattleOpponent_A') == CONST[trainer(name)])
    foes = [(m['species'], m['level'], m['item'], [v for v in m['moves']]) for m in emu.party('gEnemyParty', count=6)]
    check(f'{name}: the team, items and moves as planned', foes == team(name), foes)


os.makedirs(SHOTS, exist_ok=True)
for name, where, xy, *_ in GUESTS:
    g = Grid.of(find_map(where))
    start = (xy[0], xy[1] + 1)
    check(f'{name} stands on open ground and blocks nobody', xy in g.free and not set(g.reach([start], set())) - set(g.reach([start], {xy})) - {xy})

emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    run('setvar VAR_MASTERS_LEAGUE 1')
    for name, where, xy, *_ in GUESTS:
        go(where, xy)
        run('press A 4 60')
        check(f'{name} is not there before the summit', free())
    run('setvar VAR_MASTERS_LEAGUE 2')
    go('MtMoon_B2F', GUESTS[4][2])
    run('press A 4 60')
    check('STEVEN is not there before the four are beaten', free())
    for name, where, xy, level, hint in GUESTS:
        go(where, xy)
        run(f'shot {SHOTS}/{name.lower()}.png')
        said = speak('B')
        check(f'{name}: refusing costs nothing', name in said and free() and not beaten(name), said)
        run(*HEAL)                             # the first move's PP
        go(where, xy)
        speak('A')
        battle(name)
        check(f'{name}: levels {level} to {level + 5}', [m[1] for m in team(name)] == list(range(level, level + 6)))
        ev = emu.r8('gBattleTypeFlags') & 8
        check(f'{name}: a trainer battle, with the right music', bool(ev) and emu.r32(emu.addr('gMPlayInfo_BGM')) == emu.addr('mus_vs_hoenn_champion' if name == 'STEVEN' else 'mus_vs_gym_leader'))
        run(f'shot {SHOTS}/{name.lower()}-battle.png', 'win 60000')
        said = ''
        for _ in range(150):
            if free():
                break
            text = ' '.join(decode_text(emu.read('gStringVar4', 400)).replace('?', ' ').split())
            said += '' if text in said else text + ' '
            run('press B 4 30')
        check(f'{name}: beaten, and says where the next one is', beaten(name) and hint in said, said)
        go(where, xy)
        said = speak('B')
        check(f'{name}: stays, and offers another battle', name in said and hint in said and free(), said)
    go(*GUESTS[0][1:3])
    speak('A')
    battle('SIDNEY')
print(f'{bad} failed')
raise SystemExit(bool(bad))
