"""Ruins of Alph: solve all four puzzles with button presses, fall into the Inner Chamber, meet the Unown there, then
open each wall and walk chamber -> item room -> word room -> Inner Chamber. Adapted from check_ruins (Kabuto only).
Run from the checkout: tools/reclamation.py py THIS ROM OUTDIR"""
import os, sys; sys.path[:0] = ['tools']
import reclamation as r
from reclamation import *
rom, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
F = r.defines('include/constants/flags.h'); SP = r.defines('include/constants/species.h')
P = [('Kabuto', 'KABUTO', 0, 4), ('Omanyte', 'OMANYTE', 1, 6), ('Aerodactyl', 'AERODACTYL', 2, 8), ('HoOh', 'HO_OH', 3, 2)]
def ok(name, good, why=''): print(('ok   ' if good else 'FAIL ') + name + ('' if good else f': {why}'), flush=True)
def where(e): g, n, x, y = e.player(); return map_name(g, n), x, y
def solve(e, name, pid_want):
    room = f'RuinsOfAlph_{name}Chamber'
    for l in (f'warp {room} 5 5', 'walk up 1', 'walk up 1'): emu_run_line(e, l)
    if where(e) != (room, 5, 4): return f'at {where(e)}'
    e.raw('press A 4 10'); ptr = 0
    for _ in range(120):
        ptr = e.r32('sPuzzle')
        if ptr and e.r8(ptr + r.PUZZLE_STATE) == r.PUZZLE_STATE_INPUT: break
        e.raw('frames 5')
    else: return 'the panel did not open'
    board = list(e.read(ptr + r.PUZZLE_BOARD, 36)); centre = [a * 6 + c for a in range(1, 5) for c in range(1, 5)]
    if e.r8(ptr + r.PUZZLE_ID) != pid_want: return f'puzzle {e.r8(ptr + r.PUZZLE_ID)}'
    e.raw(f'shot {out}/{name}-1-open.png')
    def to(t):
        for k in r.puzzle_path(e.r8(ptr + r.PUZZLE_CURSOR), t): e.raw(f'press {k} 2 6')
    for piece in range(1, 17):
        to(board.index(piece)); e.raw('press A 2 6')
        if piece == 16: e.raw(f'shot {out}/{name}-2-last.png')
        to(centre[piece - 1]); e.raw('press A 2 6'); board = list(e.read(ptr + r.PUZZLE_BOARD, 36))
        if board[centre[piece - 1]] != piece: return f'piece {piece} not placed'
    if e.r8(ptr + r.PUZZLE_SOLVED) != 1: return 'not solved with every piece in place'
    for i in range(300):
        m = where(e)[0]
        if m == 'RuinsOfAlph_InnerChamber' and e.in_overworld() and not e.r8('sLockFieldControls'): return None
        if m == 'RuinsOfAlph_InnerChamber' and i > 60: return None   # a wild Unown can meet you as you land
        e.raw('press A 4 16' if e.in_overworld() else 'frames 20')
    return f'no fall into the Inner Chamber; at {where(e)}'
with r.Emu(rom) as e:
    emu_run_line(e, 'boot'); base = os.path.abspath(f'{out}/base.state'); e.raw(f'savestate {base}')
    inner = r.find_map('RuinsOfAlph_InnerChamber').json['warp_events']
    for name, F_, pid, w in P:                                   # each puzzle alone, from a fresh game
        e.raw(f'loadstate {base}')
        try: why = solve(e, name, pid)
        except (r.EmuError, r.ToolError, SystemExit) as x: why = f'stopped: {x}'
        ok(f'{name}: solved by hand, fell into the Inner Chamber', not why, why)
        if why: e.raw(f'shot {out}/{name}-fail.png'); continue
        ok(f'{name}: flag set', e.flag(F[f'FLAG_SOLVED_{F_}_PUZZLE'])); ok(f'{name}: lands by its own stairs', where(e)[1:] == (inner[w]['x'], inner[w]['y'] + 1), where(e))
        e.raw('frames 30'); e.raw(f'shot {out}/{name}-3-inner.png'); st = os.path.abspath(f'{out}/{name}.state'); e.raw(f'savestate {st}'); got = []
        for seed in range(8):
            e.raw(f'loadstate {st}'); e.raw(f"w32 {e.addr('gRngValue')} {(seed + 1) * 0x9E3779B1 & 0xFFFFFFFF}")
            mon = r.wild_battle_mon(e, 'warp RuinsOfAlph_InnerChamber 16 5')
            got.append('-' if not mon else r.UNOWN_LETTERS[r.unown_letter(mon['personality'])] if mon['species'] == SP['SPECIES_UNOWN'] else f"species {mon['species']}")
        print(f'     {name}: wild Unown met: {" ".join(got)}', flush=True)
        e.raw(f'loadstate {st}'); emu_run_line(e, f'warp RuinsOfAlph_{name}Chamber 5 8'); e.raw('frames 30'); e.raw(f'shot {out}/{name}-4-holes.png')
        print('     back in the chamber, walk up into the hole:', emu_run_line(e, 'walk up 4'), flush=True)
    for name, F_, pid, w in P:                                   # the wall and the rooms behind it
        e.raw(f'loadstate {base}'); emu_run_line(e, f'setflag FLAG_WALL_OPENED_IN_{F_}_CHAMBER'); emu_run_line(e, f'warp RuinsOfAlph_{name}Chamber 7 6'); e.raw('frames 400')
        e.raw(f'shot {out}/{name}-5-wall.png'); steps = []
        for l in ('walk up 4', 'walk left 1', 'walk up 3', 'walk up 2'): steps.append(emu_run_line(e, l)); 
        ok(f'{name}: through the wall into the item room', where(e)[0] == f'RuinsOfAlph_{name}ItemRoom', steps); e.raw(f'shot {out}/{name}-6-items.png')
        steps = [emu_run_line(e, 'walk up 12')]
        ok(f'{name}: on into the word room', where(e)[0] == f'RuinsOfAlph_{name}WordRoom', steps + [where(e)]); e.raw(f'shot {out}/{name}-7-word.png')
