"""LEAF, and PROF. ELM's two gifts (2026-12-22).

Run: tools/reclamation.py build-playtest route27, then
  tools/reclamation.py py tools/tests/check_leaf.py
1. ELM's aide outside FALKNER's Gym gives a TOGEPI EGG, once; with a full party he waits and gives it later.
2. The aide in AZALEA's POKeMON CENTER gives the EXP. SHARE, once.
3. LEAF is at the summit, which still runs to its end.
4. LEAF in MT. MOON: not there before the summit; refusing is free; her team, levels and items; the MOON
   STONE; then she is gone. She faces the player while she talks after the battle. In VICTORY ROAD: only after MT. MOON; her
   stronger team; the NUGGET, once. She stays there: refused or battled again, as often as asked (the project owner, 2026-12-27).
Pictures: .reclamation/shots/leaf/.
"""
import os
import struct
from reclamation import ROOT, defines, emu_run_line, flag_address, in_battle, open_target

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/opponents.h',
                'include/constants/vars.h', 'include/constants/species.h')
MOVES = defines('include/constants/moves.h')
SPECIES = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_') and v is not None}
ITEM = {v: k[5:] for k, v in CONST.items() if k.startswith('ITEM_') and v is not None}
TEAM = [('MACHAMP', 'BLACK_BELT'), ('DRAGONITE', 'LEFTOVERS'), ('METAGROSS', 'METAL_COAT'), ('LAPRAS', 'NEVER_MELT_ICE'),
        ('GENGAR', 'LEFTOVERS'), ('TYRANITAR', 'BLACK_GLASSES')]
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'leaf')
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'leaf')


def bag(item: str) -> int:
    key = emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF
    for pocket in range(5):
        slots, size = emu.r32(emu.addr('gBagPockets') + 8 * pocket), emu.r8(emu.addr('gBagPockets') + 8 * pocket + 4)
        for held, count in struct.iter_unpack('<HH', emu.read(slots, 4 * size)):
            if held == CONST[item]:
                return count ^ key
    return 0


def flagged(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, name)
    return bool(emu.r8(addr) >> bit & 1)


def talk_out(key: str = 'B', limit: int = 200) -> None:
    """Press KEY until no script holds the player (or a battle starts)."""
    for _ in range(limit):
        if in_battle(emu) or (emu.in_overworld() and not emu.r8('sLockFieldControls')):
            return
        run(f'press {key} 4 30')


def drop_sixth() -> None:
    """Empty the party's sixth place (the game counts the party from what is in it)."""
    for i in range(25):
        run(f"w32 {emu.addr('gPlayerParty') + 500 + 4 * i:#x} 0")
    run('w8 gPlayerPartyCount 5')


def leaf_battle(where: str, trainer: str, top: int, gift: str, name: str) -> None:
    had = bag(gift)
    x, y = map(int, where.split()[2:])
    run(where, 'frames 40', 'press UP 2 30', 'press A 4 60')
    for _ in range(80):                         # A through her words and the YES of her question
        if in_battle(emu):
            break
        run('press A 4 30')
    check(f'{name}: the battle is with {trainer}', in_battle(emu) and emu.r16('gTrainerBattleOpponent_A') == CONST[trainer], emu.r16('gTrainerBattleOpponent_A'))
    run('frames 200')
    enemy = emu.party('gEnemyParty', count=6)
    foes = [(SPECIES[m['species']], m['level'], ITEM[m['item']]) for m in enemy]
    check(f'{name}: DRAGONITE has AERIAL ACE, not WING ATTACK', MOVES['MOVE_AERIAL_ACE'] in enemy[1]['moves'] and MOVES['MOVE_WING_ATTACK'] not in enemy[1]['moves'], enemy[1]['moves'])
    check(f'{name}: her team, levels {top - 5} to {top}', foes == [(s, top - 5 + i, it) for i, (s, it) in enumerate(TEAM)], foes)
    run(f'shot {SHOTS}/{name}-battle.png', 'win 60000', 'frames 60', f'shot {SHOTS}/{name}-after.png')
    faces = set()
    for _ in range(60):
        run('frames 10')
        faces |= {emu.r8(at + 0x18) & 15 for at in [emu.addr('gObjectEvents') + 0x24 * i for i in range(1, 16)]
                  if emu.r8(at) & 1 and (emu.r16(at + 0x10) - 7, emu.r16(at + 0x12) - 7) == (x, y - 1)}
    check(f'{name}: she keeps facing the player, below her, while talking after the battle', faces == {1}, faces)
    talk_out()
    check(f'{name}: beaten, and she gives the {gift[5:]}', flagged(trainer) and bag(gift) == had + 1, (flagged(trainer), had, bag(gift)))
    if name == 'mt-moon':
        run(where, 'frames 40', 'press UP 2 30', 'press A 4 90')
        check(f'{name}: she has gone', not in_battle(emu) and not emu.r8('sLockFieldControls'))
        talk_out()
        return
    # The map loaded again with her beaten: the state of a save from before she stayed
    for i in (2, 3):
        run(where, 'frames 40', 'press UP 2 30', 'press A 4 90', f'shot {SHOTS}/{name}-again-{i}.png')
        check(f'{name}: beaten, she is there and speaks', bool(emu.r8('sLockFieldControls')))
        talk_out()
        check(f'{name}: she takes NO for an answer', not in_battle(emu))
        run('press A 4 60')
        for _ in range(80):
            if in_battle(emu):
                break
            run('press A 4 30')
        run('frames 200')
        foes = [(SPECIES[m['species']], m['level'], ITEM[m['item']]) for m in emu.party('gEnemyParty', count=6)] if in_battle(emu) else []
        check(f'{name}: battle {i}, the same team', foes == [(s, top - 5 + j, it) for j, (s, it) in enumerate(TEAM)], foes)
        run('win 60000', 'frames 60')
        talk_out()
        check(f'{name}: no second {gift[5:]}, and the player can walk on', bag(gift) == had + 1 and emu.in_overworld(), bag(gift))


os.makedirs(SHOTS, exist_ok=True)
emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')

    # 1. The EGG. The scenario's party is five.
    run('clearflag FLAG_GOT_TOGEPI_EGG_FROM_ELM', 'setvar VAR_MAP_SCENE_VIOLET_CITY 1')
    size = emu.r8('gPlayerPartyCount')
    assert size == 5, size
    run('warp VioletCity 21 20', 'frames 60')
    talk_out()
    run(f'shot {SHOTS}/egg.png')
    egg = emu.party()[-1]
    check('the aide gives an EGG with TOGEPI in it', emu.r8('gPlayerPartyCount') == 6 and SPECIES[egg['species']] == 'TOGEPI' and egg['nickname'] != 'TOGEPI'
          and flagged('FLAG_GOT_TOGEPI_EGG_FROM_ELM'), (emu.r8('gPlayerPartyCount'), egg['species'], egg['nickname']))
    check('and the scene is over, the aide gone', emu.var(CONST['VAR_MAP_SCENE_VIOLET_CITY']) == 2 and flagged('FLAG_HIDE_VIOLET_CITY_ELMS_AIDE'))
    # again with the party full: he waits
    run('clearflag FLAG_GOT_TOGEPI_EGG_FROM_ELM', 'setvar VAR_MAP_SCENE_VIOLET_CITY 1', 'warp VioletCity 21 20', 'frames 60')
    talk_out()
    check('with a full party he gives nothing and waits', emu.r8('gPlayerPartyCount') == 6 and not flagged('FLAG_GOT_TOGEPI_EGG_FROM_ELM')
          and not flagged('FLAG_HIDE_VIOLET_CITY_ELMS_AIDE') and emu.var(CONST['VAR_MAP_SCENE_VIOLET_CITY']) == 2)
    drop_sixth()
    run('warp VioletCity 28 21', 'frames 60', f'shot {SHOTS}/aide-waiting.png', 'press RIGHT 2 30', 'press A 4 60')
    talk_out()
    check('spoken to with room, he gives it and leaves', emu.r8('gPlayerPartyCount') == 6 and flagged('FLAG_GOT_TOGEPI_EGG_FROM_ELM')
          and flagged('FLAG_HIDE_VIOLET_CITY_ELMS_AIDE'),
          (emu.r8('gPlayerPartyCount'), flagged('FLAG_GOT_TOGEPI_EGG_FROM_ELM'), flagged('FLAG_HIDE_VIOLET_CITY_ELMS_AIDE')))
    drop_sixth()

    # 2. The EXP. SHARE
    run('clearflag FLAG_GOT_EXP_SHARE_IN_AZALEA')
    had = bag('ITEM_EXP_SHARE')
    for what in ('the AZALEA aide gives an EXP. SHARE', 'and only one'):
        run('warp AzaleaTown_PokemonCenter_1F 10 7', 'frames 60', 'press UP 2 30', f'shot {SHOTS}/azalea-aide.png', 'press A 4 60')
        talk_out()
        check(what, bag('ITEM_EXP_SHARE') == had + 1 and flagged('FLAG_GOT_EXP_SHARE_IN_AZALEA'), bag('ITEM_EXP_SHARE'))

    # 3. The summit
    run('setvar VAR_MASTERS_LEAGUE 1', 'warp MtMoon_1F 7 6', 'frames 40', 'press UP 2 30', 'press A 4 90')
    check('before the summit LEAF is not in MT. MOON', not emu.r8('sLockFieldControls'))
    run('setvar VAR_RECLAMATION_SCENE 7')       # the summit is held once the player is home from JOHTO
    run('warp IndigoPlateau_Exterior 11 18', 'frames 60', 'walk up 5', 'frames 120', f'shot {SHOTS}/summit.png')
    talk_out(limit=600)
    check('the summit runs to its end with LEAF there', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 2, emu.var(CONST['VAR_MASTERS_LEAGUE']))
    # struct ObjectEvent is 0x24 bytes; the active bit is bit 0 of byte 0. Only the player is left.
    left = [i for i in range(16) if emu.r8(emu.addr('gObjectEvents') + 0x24 * i) & 1]
    run(f'shot {SHOTS}/summit-after.png')
    check('and everyone, LEAF too, has left when the screen comes back', len(left) == 1, left)

    # 4. Her battles
    run('warp VictoryRoad_2F 46 10', 'frames 40', 'press UP 2 30', 'press A 4 90')
    check('LEAF is not in VICTORY ROAD before MT. MOON', not emu.r8('sLockFieldControls'))
    run('warp MtMoon_1F 7 6', 'frames 40', 'press UP 2 30', f'shot {SHOTS}/mt-moon.png', 'press A 4 60')
    for _ in range(60):                         # B through her words: B at the question is NO
        if emu.in_overworld() and not emu.r8('sLockFieldControls'):
            break
        run('press B 4 30')
    check('refusing her costs nothing', not in_battle(emu) and not flagged('TRAINER_LEAF_MT_MOON'))
    leaf_battle('warp MtMoon_1F 7 6', 'TRAINER_LEAF_MT_MOON', 78, 'ITEM_MOON_STONE', 'mt-moon')
    run('warp VictoryRoad_2F 46 10', 'frames 40', f'shot {SHOTS}/victory-road.png')
    leaf_battle('warp VictoryRoad_2F 46 10', 'TRAINER_LEAF_VICTORY_ROAD', 85, 'ITEM_NUGGET', 'victory-road')
print(f'{bad} failed')
raise SystemExit(bool(bad))
