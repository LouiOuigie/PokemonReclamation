"""MT. SILVER and the end of the game, played through in the emulator.

Run (the MT. SILVER scenario): tools/reclamation.py build-playtest mtsilver, then
  tools/reclamation.py py tools/tests/check_mt_silver.py
The west door opens, every trainer has the plan's team, BRENDAN, MAY and SILVER stop the player on every way up
and let them by afterwards, a loss to BLUE leaves him waiting, and the first win leads through the Hall of Fame
and the credits to PALLET TOWN, with the AURORA TICKET. ASH, in the room above the WATERFALL, takes NO, battles with
the plan's team, items and moves, and battles again. BRENDAN, MAY and SILVER battle again before BLUE is beaten
and, five levels higher, afterwards. Then BLUE again, and the League again, without credits. The Johto League has
no Champion once the way to MT. SILVER is open, and has SILVER before.
"""
import re, sys
from reclamation import ROOT, map_name, defines, emu_run_line, flag_address, open_target, read

CONST = defines('include/constants/flags.h', 'include/constants/species.h', 'include/constants/opponents.h', 'include/constants/vars.h')
NAME = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
PLAN = read(f'{ROOT}/docs/masters-league-plan.md')
STARTERS = ('BULBASAUR', 'SQUIRTLE', 'CHARMANDER')
JOHTO = ('SWAMPERT', 'SCEPTILE', 'BLAZIKEN')
bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'mt-silver')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def tables(who: str) -> list[list[list[str]]]:
    blocks = re.findall(r'(?:^\|.*\n)+', PLAN[PLAN.index(f'\n**{who}**'):], re.M)
    return [[[c.strip() for c in r.strip('|').split('|')] for r in b.strip().split('\n')[2:]] for b in blocks[:3]]


def plan(who: str, starter: int) -> list[tuple[str, int]]:
    """The team in the plan, with the Pokemon that follow the player's starter filled in."""
    if who == 'Silver':
        return list(zip(('SNEASEL', 'CROBAT', 'MAGNETON', 'GENGAR', 'ALAKAZAM', JOHTO[starter]), (88, 89, 90, 90, 90, 93)))
    if who == 'Blue':
        rows, by, _ = tables(who)
        mine = iter(next(r[1:] for r in by if r[0] == STARTERS[starter]))
        return [((next(mine) if r[0].startswith('*') else r[0]).upper(), int(r[1])) for r in rows]
    rows = tables(who)[0]
    by = re.search(rf'^\| {STARTERS[starter]} \| (\w+) \| (\w+) \|$', PLAN, re.M)
    hoenn = by[1 if who == 'Brendan' else 2]
    return [((hoenn if r[0] == 'Hoenn starter' else r[0].split(' (')[0]).upper(), int(r[2])) for r in rows]


def foes() -> list[tuple[str, int]]:
    return [(NAME[m['species']], m['level']) for m in emu.party('gEnemyParty', 6) if m['species']]


def at() -> tuple:
    g, n, x, y = emu.player()[:4]
    return map_name(g, n), x, y


def flagged(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, name)
    return bool(emu.r8(addr) >> bit & 1)


def scene() -> int:
    return emu.var(CONST['VAR_MAP_SCENE_MT_SILVER'])


def fight(who: str, starter: int, move: int = 1, higher: int = 0) -> None:
    run('mash A 30 60', 'wait battle-menu 6000', 'shot')
    team = [(name, level + higher) for name, level in plan(who, starter)]
    check(f"{who}'s team {starter}{f', {higher} levels higher' if higher else ''}", foes() == team, (foes(), team))
    run(f'win 60000 move {move}')


def meet(who: str, starter: int, state: int, place: str, walk: str) -> None:
    """Walk into one of the three on one of the ways to them, win, and walk on."""
    run(f'setvar VAR_MAP_SCENE_MT_SILVER {state}', f"setvar {'VAR_JOHTO_STARTER' if who == 'Silver' else 'VAR_STARTER_MON'} {starter}",
        f'warp {place}', 'frames 40', walk, 'frames 200', 'shot')
    fight(who, starter)
    run('mash B 40 60', 'shot')
    check(f'{who} is beaten ({place}) and the player can walk', scene() == state + 1 and emu.in_overworld(), scene())


def again(state: int, starter: int) -> None:
    """BRENDAN, MAY and SILVER, beaten before: NO, then YES."""
    for who, place, x, y in (('Brendan', 'MtSilver_1F', 14, 3), ('May', 'MtSilver_2F', 12, 6), ('Silver', 'MtSilver_3F', 9, 20)):
        run('warp MtSilver_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')     # PP
        run(f'setvar VAR_MAP_SCENE_MT_SILVER {state}', f"setvar {'VAR_JOHTO_STARTER' if who == 'Silver' else 'VAR_STARTER_MON'} {starter}",
            f'warp {place} {x} {y + 1}', 'frames 60', 'press UP', 'press A 4 90', 'shot', 'mash B 12 60')
        check(f'{who} takes NO for an answer ({state})', emu.in_overworld() and at() == (place, x, y + 1), at())
        run('press UP', 'press A 4 60')
        fight(who, starter, 1, 5 if state == 4 else 0)
        run('mash B 20 60', 'shot')
        check(f'{who} stays for more ({state})', at() == (place, x, y + 1) and emu.in_overworld() and scene() == state, at())


def ash() -> None:
    """ASH: up the WATERFALL to his room, NO, a win, and another battle; his team, items and moves are the plan's."""
    moves, items = ({v: k[len(p):].replace('_', '') for k, v in defines(f'include/constants/{f}.h').items() if k.startswith(p)} for f, p in (('moves', 'MOVE_'), ('items', 'ITEM_')))
    plain = lambda s: re.sub(r'[^A-Z]', '', s.upper())
    rows = tables('Ash')[0]
    team = [(plain(r[0]), int(r[1]), plain(r[2]), [plain(m) for m in r[3].split(',')]) for r in rows]
    run('warp MtSilver_2F 23 4', 'frames 60', 'walk up 1', 'frames 200')
    check("the door above the second WATERFALL leads to ASH's room", at() == ('MtSilver_ItemRooms', 7, 15), at())
    run('warp MtSilver_ItemRooms 16 10', 'frames 60', 'press RIGHT', 'press A 4 90', 'shot', 'mash A 7 60', 'mash B 12 60')
    check('ASH takes NO for an answer', emu.in_overworld() and at() == ('MtSilver_ItemRooms', 16, 10), at())
    for again in (False, True):
        run('press RIGHT', 'press A 4 60', 'mash A 30 60', 'wait battle-menu 6000', 'shot')
        seen = [(plain(NAME[m['species']]), m['level'], items[m['item']], [moves[v] for v in m['moves']]) for m in emu.party('gEnemyParty', 6) if m['species']]
        check(f"ASH has the plan's team{' again' if again else ''}", seen == team, (seen, team))
        check("ASH's battle plays FireRed's Champion music", emu.r32('gMPlayInfo_BGM') == emu.addr('mus_vs_champion'))
        run('win 60000 move 3', 'mash B 20 60', 'shot')
        check('and he stays for more', emu.in_overworld() and at() == ('MtSilver_ItemRooms', 16, 10), at())


def johto_champion(masters: int, battle: bool) -> None:
    """Into the Johto Champion's room, with or without SILVER's battle, and on to the Plateau's lobby."""
    # LANCE may still be saying in the lobby where BLUE is
    run('frames 300', 'mash B 60 60', f'setvar VAR_MASTERS_LEAGUE {masters}', 'warp JohtoLeague_ChampionsRoom 0', 'frames 400', 'shot')
    if battle:
        run('mash A 40 60', 'wait battle-menu 6000', 'shot', 'win 60000 move 1')
    for i in range(120):                # without the battle: a battle would never end, A alone does not win it
        run('mash A 4 60')
        if i in (2, 5, 8):
            run('shot')
        if at()[0] == 'IndigoPlateau_PokemonCenter_1F':
            break
    check(f"the Johto League {'with' if battle else 'without'} SILVER ends in the lobby", at()[0] == 'IndigoPlateau_PokemonCenter_1F', at())


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'shot')
    # LANCE, after the win over GOLD: out of the Hall of Fame into the lobby
    run('setvar VAR_MASTERS_LEAGUE 3', 'warp PokemonLeague_HallOfFame 5 12')
    for i in range(60):
        run('mash A 4 60')
        if at()[0] == 'IndigoPlateau_PokemonCenter_1F':
            break
    run('frames 260', 'shot', 'mash B 45 60', 'shot')
    check('LANCE tells the player where BLUE is', flagged('FLAG_LANCE_TOLD_OF_MT_SILVER') and emu.in_overworld() and emu.var(CONST['VAR_MASTERS_LEAGUE']) == 4, at())
    run('warp IndigoPlateau_PokemonCenter_1F 4 6', 'frames 60', 'shot')
    run('clearflag FLAG_SYS_FLASH_ACTIVE', 'warp MtSilver_1F 9 32', 'frames 90', 'shot')
    check('Room 1 is lit without FLASH', emu.r8(emu.r32('gSaveBlock1Ptr') + 0x30) == 0)
    # the gate's west door, before and after
    run('setvar VAR_MASTERS_LEAGUE 3', 'warp VictoryRoadGate 3 5', 'frames 60', 'walk left 1', 'frames 60', 'shot', 'mash B 6 40', 'walk left 4', 'mash B 6 40')
    check('the west door is shut before GOLD is beaten', at()[0] == 'VictoryRoadGate', at())
    run('setvar VAR_MASTERS_LEAGUE 4', 'warp VictoryRoadGate 3 6', 'frames 60', 'walk left 4', 'frames 200', 'shot')
    check('and leads to Route 28 afterwards', at()[0] == 'Route28', at())
    # the rivals, by every way and every starter
    for i, (place, walk) in enumerate((('MtSilver_1F 14 6', 'walk up 2'), ('MtSilver_1F 15 6', 'walk up 2'), ('MtSilver_1F 15 5', 'walk up 1'))):
        meet('Brendan', i, 0, place, walk)
    run('walk up 4', 'frames 200')
    check('BRENDAN lets the player into Room 2', at()[0] == 'MtSilver_2F', at())
    for i, (place, walk, on) in enumerate((('MtSilver_2F 9 6', 'walk right 1', 'walk right 1'), ('MtSilver_2F 13 6', 'walk left 1', 'walk left 1'), ('MtSilver_2F 11 8', 'walk up 1', 'walk up 1'))):
        meet('May', i, 1, place, walk)
        run(on, 'walk up 1', 'frames 200')
        check('MAY lets the player into Room 3', at()[0] == 'MtSilver_3F', at())
    for i, (place, x) in enumerate((('MtSilver_3F 9 27', 9), ('MtSilver_3F 10 27', 10), ('MtSilver_3F 9 27', 9))):
        meet('Silver', i, 2, place, 'walk up 1')
        run('setvar VAR_REPEL_STEP_COUNT 200', 'walk right 1' if x == 9 else 'walk left 1', 'walk up 14')
        check('SILVER lets the player by', at()[2] == (15 if x == 9 else 12), at())     # the court, or the peak's stairs and top
    again(3, 2)
    ash()
    # the summit: under the sky, with snow that keeps falling, and the hole down to Room 2
    run('warp MtSilver_3F 9 32', 'frames 1500', 'shot')
    sprites = [emu.r32(emu.r32('gWeatherPtr') + 4 * (24 + i)) for i in range(16)]        # after MAX_RAIN_SPRITES
    check('sixteen snowflakes still fall after a while', len(set(sprites)) == 16 and sum(not emu.r8(s + 0x3E) & 4 for s in sprites) >= 10, [hex(s) for s in sprites])
    run('walk down 1', 'frames 200')
    check('the hole leads down to Room 2', at() == ('MtSilver_2F', 11, 6), at())
    trainers = read(f'{ROOT}/game/src/data/trainers.h')
    for who, count in (('CORWIN', 1), ('SABINE', 1), ('KAZ', 2), ('GARY', 2), ('TORU', 2)):     # the project owner, 2026-12-27
        items = re.findall(rf'\[TRAINER_COOLTRAINER_{who}(?:_\w+)?\] = \{{.*?\.items = \{{(.*?)\}}', trainers, re.S)
        check(f'{who} has {count} FULL RESTORE', all(i == ', '.join(['ITEM_FULL_RESTORE'] * count) for i in items), items)
    # KAZ and TORU: BLUE's first and rematch teams of FireRed, as they were against this player's starter
    for who, his, place, key in (('Kaz', 'ChampionFirst', 'MtSilver_1F 14 15', 'LEFT'), ('Toru', 'ChampionRematch', 'MtSilver_2F 7 9', 'RIGHT')):
        for starter, rival in enumerate(('Charmander', 'Bulbasaur', 'Squirtle')):
            run('warp MtSilver_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')     # PP
            body = re.search(rf'sParty_{his}{rival}\[\] = \{{(.*?)\n\}};', read(f'{ROOT}/game/src/data/trainer_parties.h'), re.S)[1]
            run(f'setvar VAR_STARTER_MON {starter}', f'clearflag TRAINER_COOLTRAINER_{who.upper()}', f'warp {place}', 'frames 40', f'press {key}', 'press A 4 60', 'mash A 12 60', 'wait battle-menu 6000', 'shot')
            top = 87 if who == 'Kaz' else 90
            check(f"{who} has BLUE's team {starter}", foes() == list(zip(re.findall(r'SPECIES_(\w+)', body), range(top - 5, top + 1))), foes())
            run('win 60000 move 3', 'mash B 20 60')
    # BLUE: a loss, then the first win
    run('setvar VAR_STARTER_MON 0', 'setvar VAR_MAP_SCENE_MT_SILVER 3', 'warp MtSilver_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')
    run('clearflag FLAG_CHEAT_ONE_HIT_KO', 'clearflag FLAG_CHEAT_NO_DAMAGE', 'clearflag FLAG_RECEIVED_AURORA_TICKET', 'warp MtSilver_3F 9 11', 'frames 60')
    for m in range(6):                                  # one Pokemon left, with one hit point, and only CUT to use
        run(f'w16 gPlayerParty+{100 * m + 0x56} {int(m == 0)}')
    run('press UP', 'press A 4 60', 'mash A 60 60', 'wait battle-menu 6000', 'shot')
    check("BLUE's battle plays Red and Blue's last-battle theme, on Game Boy voices", emu.r32('gMPlayInfo_BGM') == emu.addr('mus_vs_blue_last'))
    terrain = emu.r8('gBattleTerrain')
    run('press A 4 60', 'press DOWN', 'press RIGHT')
    for _ in range(40):
        run('mash A 5 60')
        if emu.in_overworld() and at()[0] != 'MtSilver_3F':
            break
    run('mash B 20 60', 'shot')
    check('a loss to BLUE ends in the POKeMON CENTER at the foot', at()[0] == 'MtSilver_PokemonCenter_1F', at())
    check("BLUE's battle is on the mountain", terrain == 6, terrain)
    check('and he still waits', scene() == 3 and emu.var(CONST['VAR_MASTERS_LEAGUE']) == 4)
    run('mash B 20 60', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    # the first win: the ticket, the title, the credits, home
    run('warp MtSilver_3F 9 12', 'frames 60', 'walk up 1', 'press UP', 'shot', 'press A 4 60', 'frames 120', 'shot')
    fight('Blue', 0)
    heard = set()
    for i in range(80):
        run('mash A 4 60')
        if at()[0] == 'MtSilver_3F' and emu.in_overworld():
            heard.add(emu.r32('gMPlayInfo_BGM'))
        if i % 6 == 0:
            run('shot')
        if at()[0] == 'PokemonLeague_HallOfFame':
            break
    check('the win leads to the HALL OF FAME', at()[0] == 'PokemonLeague_HallOfFame', at())
    check('no music while BLUE speaks after the battle', heard == {emu.addr('mus_dummy')}, [hex(h) for h in heard])
    check('with the ticket', flagged('FLAG_RECEIVED_AURORA_TICKET'))
    for i in range(60):
        run('frames 120', 'press A 4 10')
        if i % 3 == 0:
            run('shot')
        if at()[0] == 'IndigoPlateau_Exterior':
            break
    check('the credits begin outside', at()[0] == 'IndigoPlateau_Exterior', at())
    check('VAR_MASTERS_LEAGUE says POKeMON MASTER', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 6)
    run('savedata .reclamation/mt-silver.sav')
    for i in range(16):                                 # the game restarts after THE END; this ROM in its scenario
        run('frames 1500')
        if i % 4 == 0:
            run('shot')
    # afterwards: BLUE again, and the League again without credits
    run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'setvar VAR_MASTERS_LEAGUE 6', 'setvar VAR_MAP_SCENE_MT_SILVER 4')
    for starter in (1, 2):
        run(f'setvar VAR_STARTER_MON {starter}', 'warp MtSilver_3F 9 11', 'frames 60', 'press UP', 'press A 4 60')
        fight('Blue', starter, 3)                       # not FLAMETHROWER: FLAREON has FLASH FIRE
        run('mash B 20 60', 'shot')
        check('and BLUE stays for more', at() == ('MtSilver_3F', 9, 11) and emu.in_overworld(), at())
    again(4, 1)
    run('warp PokemonLeague_HallOfFame 5 12')
    for i in range(60):
        run('mash A 4 60')
        if i == 5:
            run('shot')
        if at()[0] in ('IndigoPlateau_PokemonCenter_1F', 'IndigoPlateau_Exterior'):
            break
    check('the League again ends in the lobby', at()[0] == 'IndigoPlateau_PokemonCenter_1F' and emu.var(CONST['VAR_MASTERS_LEAGUE']) == 6, at())
    johto_champion(3, True)     # until MT. SILVER is open he is the Champion
    johto_champion(4, False)
sys.exit(1 if bad else 0)
