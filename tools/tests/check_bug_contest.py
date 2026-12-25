"""The Bug-Catching Contest's endings: each prize place, a full party, and fainting in battle.

Run (the Route 34 debug start): tools/reclamation.py rebuild-all route34 --no-release, then
  tools/reclamation.py py tools/tests/check_bug_contest.py
Registration, the catch (a real wild battle and a PARK BALL), RETIRE and the results are played with
the buttons. To land on a chosen place the check then rewrites two things in the contest's memory
(src/bug_contest.c, sContest): which five contestants take part, and the caught POKeMON's max HP, which
Crystal's score formula counts four times. Four contests in a row fill the party, so the fourth catch
goes to the PC. Catching and switching catches: tools/scenarios/bug-contest.txt.
"""
import struct
from reclamation import ROOT, SUBSTRUCT_ORDERS, debug_rom, defines, emu_run_line, flag_address, in_battle, map_name, open_target

CONST = defines('include/constants/flags.h', 'include/constants/species.h', 'include/constants/vars.h', 'include/constants/items.h')
NAME = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
CAUGHT, CONTESTANTS, HAS_CAUGHT, PLACES = 500, 704, 707, 712     # offsets in sContest: five held POKeMON of 100 bytes come first
DON, ED, NICK, BARRY, SAMUEL, KIPP = 0, 1, 2, 5, 8, 9
# Scores after the game's scaling (x 29 / 20, plus 0-7): NICK 506-540, BARRY 455-537, DON 327-442, ED 343-421,
# SAMUEL 363-415, KIPP 368-394. So 480 is second behind NICK, and 440 third behind NICK and BARRY.
CASES = [   # what happens, the five contestants (None: as drawn), the player's score, place, prize
    ('first place', None, 900, 1, 'ITEM_SUN_STONE'),
    ('second place', (NICK, DON, ED, SAMUEL, KIPP), 480, 2, 'ITEM_EVERSTONE'),
    ('third place', (NICK, BARRY, ED, SAMUEL, KIPP), 440, 3, 'ITEM_SITRUS_BERRY'),
    ('no place, with a full party', None, 0, 0, 'ITEM_ORAN_BERRY'),
]
bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'bug-contest')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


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


def boxed() -> list[str]:
    """The species in box 1, in order."""
    out = []
    for slot in range(30):
        mon = emu.read(emu.r32('gPokemonStoragePtr') + 4 + 80 * slot, 80)
        pid, ot = struct.unpack('<II', mon[:8])
        g = 12 * SUBSTRUCT_ORDERS[pid % 24].index('G')
        species = (struct.unpack('<I', mon[0x20 + g:0x24 + g])[0] ^ pid ^ ot) & 0xFFFF
        if species:
            out.append(NAME[species])
    return out


def party() -> list[str]:
    return [NAME[m['species']] for m in emu.party()]


def register() -> None:
    """Talk to the Route 36 gate's officer: into the park with the first POKeMON."""
    run('warp Route36_NationalParkGate 8 4', 'frames 30', 'press UP 2 10', 'mash A 100 30', 'frames 60')


def meet_a_bug() -> None:
    run('walk left 6', 'walk up 3', 'walk left 3')
    for _ in range(40):
        if in_battle(emu):
            break
        run('walk down 2', 'walk up 2')
    run('wait battle-menu 900')


def retire() -> None:
    # the menu opens where it was left: put it back on its first line, then down three to RETIRE
    run('mash B 6 30', 'frames 30', 'w8 sStartMenuCursorPos 0', 'press START 4 30', 'press DOWN 2 8', 'press DOWN 2 8', 'press DOWN 2 8', 'press A 4 150', 'press A 4 60', 'frames 200')   # RETIRE, its question printed in full, YES


def results() -> None:
    """B through the results until the contest is over and the player can walk."""
    for _ in range(200):
        if emu.var(CONST['VAR_BUG_CONTEST']) == 0 and emu.in_overworld():
            break
        run('press B 4 30')
    run('mash B 14 40', 'frames 60')


def set_score(target: int) -> int:
    """Give the catch the max HP that brings its score to TARGET (within 3); returns the score."""
    at = emu.addr('sContest') + CAUGHT
    mon = emu.read(at, 100)
    pid, ot = struct.unpack('<II', mon[:8])
    words = [w ^ pid ^ ot for w in struct.unpack('<12I', mon[0x20:0x50])]
    order = SUBSTRUCT_ORDERS[pid % 24]
    item, ivs = words[3 * order.index('G')] >> 16, words[3 * order.index('M') + 1]
    iv = lambda n: ivs >> 5 * n + 1 & 1                                  # bit 1 of IV n: HP, ATK, DEF, SPEED, SPATK, SPDEF
    hp, _, *stats = struct.unpack('<7H', mon[0x56:0x64])
    rest = sum(stats) + iv(2) * 16 + iv(1) * 8 + iv(4) * 4 + iv(3) + hp // 8 + (item != 0)
    max_hp = max(1, (target - rest) // 4)
    emu.raw(f'w16 {at + 0x58} {max_hp}')
    return max_hp * 4 + rest


emu, _ = open_target(debug_rom('route34'))
with emu:
    run('boot', 'setflag FLAG_CHEAT_REPEL')
    for what, who, target, place, prize in CASES:
        before, had, in_box = party(), bag(prize), boxed()
        register()
        check(f'{what}: the contest starts with the first POKeMON only',
              emu.var(CONST['VAR_BUG_CONTEST']) == 1 and party() == before[:1], (emu.var(CONST['VAR_BUG_CONTEST']), party()))
        run('clearflag FLAG_CHEAT_REPEL')
        meet_a_bug()
        run('setflag FLAG_CHEAT_REPEL')
        base = emu.addr('sContest')
        met = NAME[emu.party('gEnemyParty', count=1)[0]['species']]
        throws = 0
        while in_battle(emu) and throws < 15:       # a BUTTERFREE or SCYTHER can break out, even at 1 HP and asleep
            run('w16 gBattleMons+0x80 1', 'w32 gBattleMons+0xA4 3', 'press RIGHT 2 10', 'press A 4 10', 'frames 600', 'mash B 16 40', 'frames 60')
            throws += 1
        print(f'       {met}: {throws} PARK BALL(s)')
        caught = emu.r8(base + HAS_CAUGHT)
        if who:
            emu.raw(f'w16 {base + CONTESTANTS} {sum(1 << c for c in who)}')
        score = set_score(target) if caught else 0
        retire()
        results()
        places = [struct.unpack('<BxHH', emu.read(base + PLACES + 8 * i, 6)) for i in range(3)]   # who (0: the player), species, score
        mine = next((i + 1 for i, (w, _, _) in enumerate(places) if w == 0), 0)
        check(f'{what}: a bug was caught and judged at {score} points', caught == 1 and (mine == 0 or places[mine - 1][2] == score), (caught, places))
        check(f'{what}: the player is placed {place or "nowhere"}', mine == place, places)
        check(f'{what}: the prize is one {prize[5:]}', bag(prize) == had + 1, (bag(prize), had))
        after = party()
        if len(before) < 6:
            check(f'{what}: the party is back with the catch added', after[:-1] == before and after[-1] == NAME[places[mine - 1][1]] if mine else after[:-1] == before, after)
        else:
            check(f'{what}: the party is back as it was, and the catch is in the PC', after == before and len(boxed()) == len(in_box) + 1, (after, boxed()))
        check(f'{what}: the contest is over, in the gate', emu.var(CONST['VAR_BUG_CONTEST']) == 0 and emu.in_overworld()
              and map_name(*emu.player()[:2]) == 'Route36_NationalParkGate', emu.var(CONST['VAR_BUG_CONTEST']))
        check(f"{what}: the contestants {'congratulate the winner' if place == 1 else 'do not treat the player as the winner'}",
              flagged('FLAG_TEMP_B') == (place == 1))
        if place == 1:      # the first contestant present in the front row (x 3-7, y 5), spoken to from above
            x = next(3 + i for i in range(5) if not flagged(f'FLAG_TEMP_{i + 1}'))
            run(f'walk left {8 - x}', 'press DOWN 2 10', 'press A 4 90', f'shot {ROOT}/.reclamation/shots/bug-contest-winner-line.png', 'mash B 6 30')
    # Fainting in battle: 1 HP and badly poisoned, so the first turn ends it.
    before = party()
    register()
    run('clearflag FLAG_CHEAT_REPEL')
    meet_a_bug()
    run('setflag FLAG_CHEAT_REPEL', 'w16 gBattleMons+0x28 1', 'w32 gBattleMons+0x4C 8', 'press A 4 30', 'press A 4 30')
    results()
    here = map_name(*emu.player()[:2])
    check('fainting in battle: the results are read in the gate, not a POKeMON CENTER', here == 'Route36_NationalParkGate', here)
    check('fainting in battle: the contest is over and the party is back', emu.var(CONST['VAR_BUG_CONTEST']) == 0 and party() == before, party())
    lead = emu.party()[0]
    check('fainting in battle: the first POKeMON is healed', lead['hp'] == lead['max_hp'] > 0, (lead['hp'], lead['max_hp']))
raise SystemExit(bool(bad))
