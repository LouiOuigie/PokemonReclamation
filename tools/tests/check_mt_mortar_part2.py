"""Mt. Mortar's second part (2026-12-22): 2F, B1F, the middle mouth, the items, HUGH.

Run: tools/reclamation.py build-playtest route27, then
  tools/reclamation.py py tools/tests/check_mt_mortar_part2.py
1. Every new warp leads to its partner: stepping onto it lands on the partner's cell.
2. The fourteen new item balls: each is picked up and sets its own flag.
3. HUGH on 2F battles as trainer TRAINER_SUPER_NERD_HUGH and is marked beaten.
The walk in from Route 42, SURF and WATERFALL: tools/scenarios/mt-mortar-part2.txt. The two hidden
items: tools/tests/check_johto_left_out.py.
"""
import os
import struct
import sys
import reclamation
from reclamation import ROOT, defines, emu_run_line, flag_address, in_battle, map_name, open_target
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gen.mtmortar import DOWN, IN, ITEM_PREFIX, ITEMS, MAP_ID, OUT, UP, WARPS

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/opponents.h')
STEP = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}
NAME = {v: k for k, v in MAP_ID.items()} | {'MAP_ROUTE42': 'Route42'}
NEW = {OUT: WARPS[OUT][6:], IN: WARPS[IN][4:], UP: WARPS[UP], DOWN: WARPS[DOWN]}
OLD_ITEMS = {OUT: 2, IN: 4, UP: 0, DOWN: 0}             # part 1's, checked by tools/scenarios/mt-mortar.txt
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'mortar')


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


def beside(name: str, x: int, y: int) -> list[tuple[str, tuple[int, int]]]:
    """Free cells next to (x, y) with the direction to face it, out of every trainer's sight."""
    rec = reclamation.find_map(name)
    free = reclamation.Grid.of(rec).free
    people = {(o['x'], o['y']) for o in rec.json['object_events']}
    eyes = [(o['x'], o['y'], int(o['trainer_sight_or_berry_tree_id'])) for o in rec.json['object_events']
            if o.get('trainer_type', 'TRAINER_TYPE_NONE') != 'TRAINER_TYPE_NONE']
    seen = lambda p: any((p[0] == ex and abs(p[1] - ey) <= r) or (p[1] == ey and abs(p[0] - ex) <= r) for ex, ey, r in eyes)
    return [(d, p) for d, (dx, dy) in STEP.items() if (p := (x - dx, y - dy)) in free and p not in people and not seen(p)]


def where() -> tuple[str, int, int]:
    g, n, x, y = emu.player()
    return map_name(g, n), x, y


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL')

    # 1. The warps, from the land beside each
    for name, warps in NEW.items():
        for x, y, dest, wid in warps:
            spots = [s for s in beside(name, x, y) if reclamation.firered_terrain(reclamation.find_map(name)).get(s[1]) == 'walk']
            assert spots, (name, x, y)
            facing, (sx, sy) = spots[0]
            run(f'warp {name} {sx} {sy}', 'frames 40', f'walk {facing.lower()} 1', 'frames 120')
            if where()[0] == name:                          # a cave mouth: a second step goes through it
                run(f'walk {facing.lower()} 1', 'frames 120')
            want = (NAME[dest],) + tuple((reclamation.find_map(NAME[dest]).json['warp_events'][wid][k]) for k in ('x', 'y'))
            got = where()
            check(f'{name} ({x},{y}) leads to {want[0]} ({want[1]},{want[2]})',
                  got[0] == want[0] and abs(got[1] - want[1]) + abs(got[2] - want[2]) <= 1, got)

    # 2. The new item balls
    for name, items in ITEMS.items():
        for x, y, item in items[OLD_ITEMS[name]:]:
            flag = f'FLAG_ITEM_{ITEM_PREFIX[name].upper()}_{item}'
            facing, (sx, sy) = beside(name, x, y)[0]
            had = bag('ITEM_' + item)
            run(f'warp {name} {sx} {sy}', 'frames 40', f'press {facing} 2 30')
            assert not in_battle(emu) and where()[1:] == (sx, sy), (name, sx, sy, where())
            run('press A 4 90')
            for _ in range(40):
                if not emu.r8('sLockFieldControls'):
                    break
                run('press B 4 30')
            check(f'{item} in {name} at ({x},{y})', flagged(flag) and bag('ITEM_' + item) == had + 1, (flagged(flag), had, bag('ITEM_' + item)))

    # 3. HUGH: spoken to from the cell below him
    hugh = next(o for o in reclamation.find_map(UP).json['object_events'] if o['script'].endswith('_Hugh'))
    run('setflag FLAG_CHEAT_ONE_HIT_KO', f"warp {UP} {hugh['x']} {hugh['y'] + 1}", 'frames 20', 'press UP 2 20', 'press A 4 60')
    for _ in range(60):
        if in_battle(emu):
            break
        run('press A 4 30')
    check('HUGH battles as his own trainer', in_battle(emu) and emu.r16('gTrainerBattleOpponent_A') == CONST['TRAINER_SUPER_NERD_HUGH'], emu.r16('gTrainerBattleOpponent_A'))
    run('win 6000')
    for _ in range(40):
        if emu.in_overworld() and not emu.r8('sLockFieldControls'):
            break
        run('press B 4 30')
    check('and is marked beaten', flagged('TRAINER_SUPER_NERD_HUGH'))
    run('clearflag FLAG_CHEAT_ONE_HIT_KO')
print(f'{bad} failed')
raise SystemExit(bool(bad))
