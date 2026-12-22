"""Five things that had been left out of Johto and were added on 2026-12-22.

Run: tools/reclamation.py build-playtest route27, then
  tools/reclamation.py py tools/tests/check_johto_left_out.py
1. Nineteen of Crystal's hidden items (tools/gen/hiddenitems.py): each is picked up by facing its cell and
   pressing A, and sets its own flag.
2. PROF. ELM's MASTER BALL: once, with CLAIR's badge; not before; nothing lost when the BAG has no room.
3. TM31 BRICK BREAK on the GOLDENROD DEPT. STORE's 5F.
4. The trainer card's POKeMON MASTER line: only once BLUE is beaten on MT. SILVER (VAR_MASTERS_LEAGUE 6).
5. Fishing tables on the thirteen early maps with water.
"""
import os
import struct
import sys
import reclamation
from reclamation import ROOT, defines, emu_run_line, flag_address, in_battle, open_target
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gen.hiddenitems import HIDDEN, entries

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/opponents.h')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'left-out')
FISHING = ['NewBarkTown', 'CherrygroveCity', 'VioletCity', 'EcruteakCity', 'Route30', 'Route31', 'Route32',
           'UnionCave_1F', 'UnionCave_B1F', 'UnionCave_B2F', 'IlexForest', 'Route34', 'Route35']
STEP = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'left-out')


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


os.makedirs(SHOTS, exist_ok=True)
emu, _ = open_target('playtest')
with emu:
    run('frames 300')

    # 1. The hidden items: stand on a free cell beside each, turn to it, press A
    for name, x, y, item, flag in entries():
        rec = reclamation.find_map(name)
        free = reclamation.Grid.of(rec).free
        people = {(o['x'], o['y']) for o in rec.json['object_events']}
        eyes = [(o['x'], o['y'], int(o['trainer_sight_or_berry_tree_id'])) for o in rec.json['object_events']
                if o.get('trainer_type', 'TRAINER_TYPE_NONE') not in ('TRAINER_TYPE_NONE', '0')]
        seen = lambda p: any((p[0] == ex and abs(p[1] - ey) <= r) or (p[1] == ey and abs(p[0] - ex) <= r) for ex, ey, r in eyes)
        spots = [(d, p) for d, (dx, dy) in STEP.items() if (p := (x - dx, y - dy)) in free and p not in people and not seen(p)]
        assert spots, (name, x, y)          # the generator's cells were looked at on the map: each has floor beside it
        had, got = bag('ITEM_' + item), False
        for facing, (sx, sy) in spots:      # a tap that became a step spoils one side: try the next
            run(f'warp {name} {sx} {sy}', 'frames 40', f'press {facing} 2 30')
            assert not in_battle(emu), (name, sx, sy)       # the spots are out of every trainer's sight
            if emu.player()[2:] != (sx, sy):
                continue
            run('press A 4 90', 'mash B 14 50')
            got = flagged(flag) and bag('ITEM_' + item) == had + 1
            if got:
                break
        check(f'hidden {item} in {name} at ({x},{y})', got, (flagged(flag), had, bag('ITEM_' + item)))

    # 2. ELM's MASTER BALL
    def talk_to_elm() -> None:
        run('warp NewBarkTown_ElmsLab 6 4', 'frames 60', 'press UP 2 30', 'press A 4 60')
        for _ in range(200):                # B to the end of his words, however many boxes
            if not emu.r8('sLockFieldControls'):
                break
            run('press B 4 30')
    run('setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB 5', 'clearflag FLAG_GOT_MASTER_BALL_FROM_ELM', 'clearflag FLAG_JOHTO_BADGE08_GET')
    had = bag('ITEM_MASTER_BALL')
    talk_to_elm()
    check('no MASTER BALL before the eighth badge', bag('ITEM_MASTER_BALL') == had and not flagged('FLAG_GOT_MASTER_BALL_FROM_ELM'))
    run('setflag FLAG_JOHTO_BADGE08_GET')
    talk_to_elm()
    check('ELM gives one MASTER BALL with the eighth badge', bag('ITEM_MASTER_BALL') == had + 1 and flagged('FLAG_GOT_MASTER_BALL_FROM_ELM'), bag('ITEM_MASTER_BALL'))
    talk_to_elm()
    check('and only one', bag('ITEM_MASTER_BALL') == had + 1, bag('ITEM_MASTER_BALL'))

    # 3. The store's list, read from the ROM
    at, stock = emu.addr('GoldenrodCity_DepartmentStore_5F_EventScript_Clerk_Items'), []
    while (held := emu.r16(at + 2 * len(stock))):
        stock.append(held)
    check('5F sells TM31 BRICK BREAK', CONST['ITEM_TM31'] in stock, stock)

    # 4. The card
    def card(value: int, shot: str) -> bytes:
        run(f'setvar VAR_MASTERS_LEAGUE {value}', 'warp NewBarkTown 10 10', 'frames 60', 'w8 sStartMenuCursorPos 0', 'press START 4 40')
        run(*['press DOWN 4 20'] * 3, 'press A 4 200', f'shot {SHOTS}/{shot}.png')
        data = open(f'{SHOTS}/{shot}.png', 'rb').read()
        run('press B 4 120', 'press B 4 60')
        return data
    before, after = card(5, 'card-5'), card(6, 'card-6')
    check('the card changes when the player becomes POKeMON MASTER', before != after)

    # 5. Fishing: every map's wild header has a fishing table (struct WildPokemonHeader: 20 bytes, fishing at 16)
    heads, at = {}, emu.addr('gWildMonHeaders')
    while emu.r8(at) != 0xFF:
        heads[(emu.r8(at), emu.r8(at + 1))] = emu.r32(at + 16)
        at += 20
    for name in FISHING:
        rec = reclamation.find_map(name)
        check(f'{name} has a fishing table', bool(heads.get((rec.group, rec.num))), heads.get((rec.group, rec.num)))
print(f'{bad} failed')
raise SystemExit(bool(bad))
