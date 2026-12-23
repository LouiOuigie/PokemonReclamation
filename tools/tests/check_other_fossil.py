"""BROCK's Masters League prize is the MT. MOON fossil the player left behind, and CINNABAR's lab revives it (#109).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_other_fossil.py [ROM]
Both first choices, each with the first fossil revived long ago, and with it and the OLD AMBER still in the bag.
check_masters.py wins the battle itself. SANDSTORM, BROCK's prize before, must still come from ROUTE 27 and VICTORY ROAD.
"""
import sys
from reclamation import Grid, decode_text, defines, emu_run_line, find_map, open_target

CONST = defines('include/constants/flags.h', 'include/constants/items.h', 'include/constants/species.h', 'include/constants/vars.h')
LAB, ROOM = 'CinnabarIsland_PokemonLab_Entrance', 'CinnabarIsland_PokemonLab_ExperimentRoom'
REVIVE = CONST['VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_REVIVE_STATE']
MON = {'HELIX': 'OMANYTE', 'DOME': 'KABUTO', 'AMBER': 'AERODACTYL'}
KEY_ITEMS, TMS = (0x3B8, 30), (0x464, 58)       # SaveBlock1's pockets: where, how many slots
STATE = '.reclamation/other-fossil.state'
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'other-fossil')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def flag(name: str) -> bool:
    return bool(emu.flag(CONST[name]))


def has(item: str, pocket: tuple[int, int] = KEY_ITEMS) -> bool:
    at = emu.r32('gSaveBlock1Ptr') + pocket[0]
    return CONST['ITEM_' + item] in [emu.r16(at + 4 * i) for i in range(pocket[1])]


def talk(where: str, face: str = 'UP', answer: str = 'A') -> str:
    """Everything said, answering each question with A (yes) or B."""
    said = []
    run(f'warp {where}', 'frames 40', f'press {face} 4 12', 'press A 4 40')
    for _ in range(80):
        if not emu.r8('sLockFieldControls'):
            break
        text = ' '.join(decode_text(emu.read('gStringVar4', 300)).split())
        if text not in said:
            said.append(text)
        run(f'press {answer} 4 40')
    return ' / '.join(said)


def scientist(answer: str = 'A') -> str:
    for _ in range(12):         # he wanders about
        said = talk(f'{ROOM} 12 4', answer=answer)
        if said:
            return said
    raise AssertionError('never met the scientist')


def revive(fossil: str) -> None:
    before = [m['species'] for m in emu.party()].count(CONST['SPECIES_' + MON[fossil]])
    item = 'OLD_AMBER' if fossil == 'AMBER' else fossil + '_FOSSIL'
    scientist()
    took = emu.var(REVIVE) == 1 and not has(item)
    run(f'warp {LAB} 5 5', 'frames 60')           # a walk outside his room
    talk_once = emu.var(REVIVE) == 2
    for _ in range(12):
        talk(f'{ROOM} 12 4', answer='A')
        if flag('FLAG_REVIVED_' + fossil):
            break
        run('mash B 6 30')
    after = [m['species'] for m in emu.party()].count(CONST['SPECIES_' + MON[fossil]])
    check(f'  the lab takes the {item} and gives {MON[fossil]}', took and talk_once and after == before + 1, (took, talk_once, before, after))


def befriend_lead() -> None:
    """The first POKéMON's friendship to 255, in memory (its data is XORed and has a checksum)."""
    mon = emu.addr('gPlayerParty')
    order, key = emu.r32(mon) % 24, emu.r32(mon) ^ emu.r32(mon + 4)
    word = mon + 32 + 12 * (0 if order < 6 else (1, 1, 2, 3, 2, 3)[order % 6]) + 8
    old = emu.r32(word) ^ key
    new = old | 0xFF00
    run(f'w32 {word:#x} {new ^ key}', f'w16 {mon + 28:#x} {(emu.r16(mon + 28) + new - old) & 0xFFFF}')


with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL')
    g = Grid.of(find_map('MtMoon_B2F'))
    fossils = {(o['x'], o['y']) for o in find_map('MtMoon_B2F').json['object_events'] if 'FOSSIL' in o['graphics_id']}
    *ways_in, way_out = [(w['x'], w['y']) for w in find_map('MtMoon_B2F').json['warp_events']]     # the last leads to CERULEAN
    check('nobody leaves MT. MOON without a fossil', any(way_out in g.reach([p]) for p in ways_in)
          and not any(way_out in g.reach([p], fossils) for p in ways_in))
    run(f'savestate {STATE}')
    mons = emu.addr('gPlayerParty')
    alone = [f'w32 {a:#x} 0' for a in range(mons + 100, mons + 600, 4)]        # one POKéMON, so the revived fit
    for first, other in (('HELIX', 'DOME'), ('DOME', 'HELIX')):
        for kept in (False, True):
            print(f'{first} chosen in MT. MOON, {"still in the bag with the OLD AMBER" if kept else "revived long ago"}:')
            run(f'loadstate {STATE}', *alone, f'w8 {emu.addr("gPlayerPartyCount"):#x} 1')
            for name in ('HELIX', 'DOME'):
                run(f'clearflag FLAG_GOT_{name}_FOSSIL', f'clearflag FLAG_REVIVED_{name}')
            run(f'setflag FLAG_GOT_{first}_FOSSIL', 'setflag FLAG_GOT_FOSSIL_FROM_MT_MOON', 'setflag FLAG_GOT_OLD_AMBER',
                'setflag TRAINER_LEADER_ROXANNE_MASTERS', 'setflag TRAINER_LEADER_BROCK_MASTERS', 'setvar VAR_MASTERS_LEAGUE 3',
                *(f'{"clear" if kept else "set"}flag FLAG_REVIVED_{f}' for f in (first, 'AMBER')))
            zoo = flag('FLAG_GOT_DOME_FOSSIL')
            if kept:                # the bag's quantities are XORed with the save's key
                at, key = emu.r32('gSaveBlock1Ptr') + KEY_ITEMS[0], emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF
                free = next(i for i in range(30) if not emu.r16(at + 4 * i))
                for i, item in enumerate((first + '_FOSSIL', 'OLD_AMBER')):
                    run(f'w16 {at + 4 * (free + i):#x} {CONST["ITEM_" + item]}', f'w16 {at + 4 * (free + i) + 2:#x} {1 ^ key}')
            said = talk('PewterCity_Gym 6 6')
            run('shot .reclamation/brock-fossil.png')
            check(f'  BROCK gives the {other} FOSSIL', has(other + '_FOSSIL') and f'received the {other} FOSSIL' in said
                  and flag('FLAG_GOT_FOSSIL_FROM_BROCK'), said)
            check("  FUCHSIA's zoo keeps its fossil POKéMON", flag('FLAG_GOT_DOME_FOSSIL') == zoo)
            for fossil in (('HELIX', 'DOME', 'AMBER') if kept else (other,)):
                revive(fossil)
            check('  then he has nothing more to revive', 'You come again' in scientist())
            said = talk('PewterCity_Gym 6 6', answer='B')
            check('  BROCK gives it once, and offers a battle', 'Shall we go again' in said and not has(other + '_FOSSIL'), said)

    run(f'loadstate {STATE}')
    check('SANDSTORM: not in the bag yet', not has('TM37', TMS))
    run('clearflag FLAG_GOT_TM37_FROM_SANDSTORM_HOUSE')
    befriend_lead()
    said = talk('Route27_SandstormHouse 2 5')
    check('SANDSTORM from the house on ROUTE 27', has('TM37', TMS) and flag('FLAG_GOT_TM37_FROM_SANDSTORM_HOUSE'), said)
    run(f'loadstate {STATE}', 'clearflag FLAG_HIDE_VICTORY_ROAD_2F_TM37')
    near = Grid.of(find_map('VictoryRoad_2F'))
    x, y, face = next((14 + dx, 13 + dy, f) for f, (dx, dy) in {'UP': (0, 1), 'DOWN': (0, -1), 'LEFT': (1, 0), 'RIGHT': (-1, 0)}.items()
                      if near.free.get((14 + dx, 13 + dy)))
    said = talk(f'VictoryRoad_2F {x} {y}', face)
    check('SANDSTORM on VICTORY ROAD', has('TM37', TMS) and flag('FLAG_HIDE_VICTORY_ROAD_2F_TM37'), said)
sys.exit(bool(bad))
