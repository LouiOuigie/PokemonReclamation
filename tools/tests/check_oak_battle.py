"""PROF. OAK's last battle, played through in the emulator.

Run (the PROF. OAK scenario): tools/tbd.py build-playtest oak, then
  tools/tbd.py py tools/tests/check_oak_battle.py
The RAINBOW WING comes first; NO leaves OAK waiting; his team has docs/oak-battle-plan.md's levels, items, moves,
natures and EVs; a loss heals the player and costs nothing; MEW comes out last, ROAR or not; the win brings JIRACHI,
which waits for a free place in the party; rematches give nothing more and MEW's moves vary.
Whole battles against a simulated player: tools/oak_trials.py.
"""
import re, struct
from tbd import ROOT, defines, emu_run_line, flag_address, in_battle, open_target, read

CONST = defines('include/constants/flags.h', 'include/constants/species.h', 'include/constants/opponents.h', 'include/constants/vars.h',
                'include/constants/moves.h', 'include/constants/items.h')
PLAN = read(f'{ROOT}/docs/oak-battle-plan.md')
NATURES = ('Hardy Lonely Brave Adamant Naughty Bold Docile Relaxed Impish Lax Timid Hasty Serious Jolly Naive '
           'Modest Mild Quiet Bashful Rash Calm Gentle Sassy Careful Quirky').split()
EVS = ('HP', 'Atk', 'Def', 'Spe', 'SpA', 'SpD')
bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'oak')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def name(prefix: str, text: str) -> int:
    return CONST[prefix + re.sub(r'[ -]', '_', text.replace('*', '')).upper()]


def flagged(flag: str) -> bool:
    addr, bit = flag_address(emu, CONST, flag)
    return bool(emu.r8(addr) >> bit & 1)


def planned() -> list[tuple]:
    rows = re.findall(r'^\| ([A-Z]+) \| (\d+) \| ([^|]+) \| ([^|]+) \| (\w+) \| ([^|]+) \|$', PLAN, re.M)
    return [(name('SPECIES_', s), int(lv), name('ITEM_', it), [name('MOVE_', m) for m in mv.split(', ')], nat,
             tuple(int(dict(e.split() for e in ev.strip().split(', ')).get(k, 0)) for k in EVS)) for s, lv, it, mv, nat, ev in rows]


def evs(i: int) -> tuple:
    order = [p for p in __import__('itertools').permutations('GAEM')]
    b = emu.read(emu.addr('gEnemyParty') + i * 100, 100)
    pid, ot = struct.unpack('<II', b[:8])
    sec = b''.join(struct.pack('<I', struct.unpack('<I', b[32 + j:36 + j])[0] ^ pid ^ ot) for j in range(0, 48, 4))
    return tuple(sec[order[pid % 24].index('E') * 12:][:6])


def team() -> list[tuple]:
    return [(m['species'], m['level'], m['item'], m['moves'], NATURES[m['personality'] % 25], evs(i))
            for i, m in enumerate(emu.party('gEnemyParty', 6))]


def lab() -> None:
    run('warp PalletTown_ProfessorOaksLab 6 5', 'frames 40', 'walk up 1', 'press UP', 'frames 20')


def to_battle(presses: int = 60) -> None:
    for _ in range(presses):
        if in_battle(emu):
            return run('wait battle-menu 6000')
        run('press A 4 40')
    check('a battle begins', False)


def win() -> list[int]:
    """Win with the cheat, and say which of his party came out in what order."""
    global revives
    seen: list[int] = []
    revives = 0
    menu = {x | 1 for x in emu.addrs('HandleInputChooseAction')}
    moves = {x | 1 for x in emu.addrs('HandleInputChooseMove')}
    at = emu.addr('gBattlerControllerFuncs')
    for _ in range(4000):
        if not in_battle(emu):
            return seen
        i = emu.r16(emu.addr('gBattlerPartyIndexes') + 2)
        if i not in seen:
            seen.append(i)
            if i == 5:
                run('shot', 'frames 40', 'shot', 'frames 60', 'shot')
        if emu.r32(at) in menu:
            revives += (emu.r8(emu.addr('gChosenActionByBattler') + 1), emu.r16(emu.r32('gBattleStruct') + 192)) == (1, CONST['ITEM_REVIVE'])
            run('press A 4 30')
        elif emu.r32(at) in moves:
            run('press A 4 30')
        else:
            run('press B 4 20')
    check('the battle ends', False)
    return seen


def talk_until_free(shots: bool = False) -> None:
    """B through the text (NO to questions) until the player can walk again."""
    still = 0
    for _ in range(150):
        if shots:
            run('shot')
        run('press B 4 50')
        still = still + 1 if emu.in_overworld() and not emu.r8('sLockFieldControls') else 0
        if still == 3:
            return
    run('shot')
    check('the talk ends', False)


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'clearflag FLAG_RECEIVED_RAINBOW_WING')
    lab()
    run('press A 4 60')
    talk_until_free()
    check('the RAINBOW WING comes first', flagged('FLAG_RECEIVED_RAINBOW_WING') and not flagged('FLAG_OAK_ASKED_FOR_LAST_BATTLE'))
    lab()
    run('press A 4 60')
    talk_until_free()
    check('NO: he has asked, and waits', flagged('FLAG_OAK_ASKED_FOR_LAST_BATTLE') and not in_battle(emu) and emu.in_overworld())

    # a loss: one POKeMON with 1 HP left
    run('clearflag FLAG_CHEAT_ONE_HIT_KO', 'clearflag FLAG_CHEAT_NO_DAMAGE')
    lab()
    for i in range(6):
        emu.raw(f'w16 {emu.addr("gPlayerParty") + i * 100 + 86} {int(i == 0)}')
    to_battle()
    check('the Gen 1 Champion theme plays', emu.r32('gMPlayInfo_BGM') == emu.addr('mus_vs_oak'))
    want, seen = planned(), team()
    for w, s in zip(want, seen):
        check(f'the plan\'s {s[0]}', w == s, (w, s))
    check('six planned', len(want) == 6, want)
    win()
    run('frames 120', 'shot')
    talk_until_free()
    party = emu.party()
    check('a loss heals the team and changes nothing', all(m['hp'] == m['max_hp'] for m in party) and not flagged('FLAG_BEAT_OAK_LAST_BATTLE')
          and emu.player()[2:4] == (6, 4), party)

    # a win, with a full party
    run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    lab()
    to_battle()
    order = win()
    check('MEW comes out last', sorted(order) == [0, 1, 2, 3, 4, 5] and order[-1] == 5, order)
    check('he used no more than two REVIVEs', revives <= 2, revives)
    run('frames 60', 'shot')
    talk_until_free(True)
    check('a full party: JIRACHI waits', flagged('FLAG_BEAT_OAK_LAST_BATTLE') and not flagged('FLAG_GOT_JIRACHI_FROM_OAK'))
    emu.raw(f'w8 {emu.addr("gPlayerPartyCount")} 5')
    for j in range(0, 100, 4):
        emu.raw(f'w32 {emu.addr("gPlayerParty") + 500 + j} 0')
    lab()
    run('press A 4 60')
    talk_until_free()
    last = emu.party()[-1]
    check('JIRACHI, level 70', flagged('FLAG_GOT_JIRACHI_FROM_OAK') and (last['species'], last['level']) == (CONST['SPECIES_JIRACHI'], 70), last)

    sets = set()
    for n in range(8):
        lab()
        run(f'frames {7 * n + 1}')
        to_battle()
        sets.add(tuple(emu.party('gEnemyParty', 6)[5]['moves']))
        order = win()
        check('rematch: MEW last', order[-1] == 5 and len(order) == 6, order)
        talk_until_free()
    check('MEW knows different moves in rematches', len(sets) > 1, sets)
    check('no second JIRACHI', sum(m['species'] == CONST['SPECIES_JIRACHI'] for m in emu.party()) == 1)
    print(len(sets), 'of 3 MEW sets seen; screenshots in', emu.shot_dir)
raise SystemExit(bool(bad))
