"""The Ruins of Alph: all four puzzles, HO-OH's wall and the scientists' last lines.

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_ruins_all_four.py [ROM]
`tools/reclamation.py check ruins` plays Kabuto's puzzle from a fresh game; this covers the rest. The release notes
said only one puzzle worked; a playtest found that all four do (2026-12-23).
"""
import sys
from reclamation import (PUZZLE_BOARD, PUZZLE_CURSOR, PUZZLE_ID, PUZZLE_SOLVED, PUZZLE_STATE, PUZZLE_STATE_INPUT,
                         decode_text, defines, emu_run_line, find_map, open_target, puzzle_path, wild_battle_mon)

FLAGS = defines('include/constants/flags.h')
SPECIES = defines('include/constants/species.h')
CENTRE = [r * 6 + c for r in range(1, 5) for c in range(1, 5)]
ROOMS = ['Kabuto', 'Omanyte', 'Aerodactyl', 'HoOh']
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'ruins')

    def check(ok: bool, what: str) -> None:
        global bad
        bad += not ok
        print('ok    ' if ok else 'FAILED', what)

    def at(name: str) -> bool:
        rec = find_map(name)
        return emu.player()[:2] == (rec.group, rec.num)

    def flag(name: str) -> bool:
        return bool(emu.flag(FLAGS[name]))

    def settle() -> None:
        for _ in range(300):
            if emu.in_overworld() and not emu.r8('sLockFieldControls'):
                return
            run('press A 4 16')

    def solve() -> int:
        """Place all 16 pieces with the d-pad and A; the puzzle's number."""
        run('press A 4 200')
        ptr = emu.r32('sPuzzle')
        assert ptr and emu.r8(ptr + PUZZLE_STATE) == PUZZLE_STATE_INPUT, 'the panel did not open'
        number = emu.r8(ptr + PUZZLE_ID)
        for piece in range(1, 17):
            for square in (list(emu.read(ptr + PUZZLE_BOARD, 36)).index(piece), CENTRE[piece - 1]):
                for key in puzzle_path(emu.r8(ptr + PUZZLE_CURSOR), square):
                    run(f'press {key} 2 6')
                run('press A 2 6')
        assert emu.r8(ptr + PUZZLE_SOLVED) == 1, 'all pieces placed, but not solved'
        return number

    def lead_with_ho_oh() -> None:
        """Turn the first party POKéMON into a HO-OH in memory (its data is XORed and has a checksum)."""
        mon = emu.addr('gPlayerParty')
        personality = emu.r32(mon)
        key = personality ^ emu.r32(mon + 4)
        order = personality % 24            # where the block with the species is, of the four
        growth = mon + 32 + 12 * (0 if order < 6 else (1, 1, 2, 3, 2, 3)[order % 6])
        first = emu.r32(growth) ^ key
        changed = first & 0xFFFF0000 | SPECIES['SPECIES_HO_OH']
        checksum = (emu.r16(mon + 28) + changed - first) & 0xFFFF
        emu.raw(f'w32 {growth} {changed ^ key}')
        emu.raw(f'w32 {mon + 28} {emu.r32(mon + 28) & 0xFFFF0000 | checksum}')

    run('frames 300')
    for number, room in enumerate(ROOMS):
        name = 'HO_OH' if room == 'HoOh' else room.upper()
        run('setflag FLAG_CHEAT_REPEL', f'warp RuinsOfAlph_{room}Chamber 5 5', 'frames 30', 'walk up 1', 'press UP 4 10')
        opened = solve()
        settle()
        check(opened == number and flag(f'FLAG_SOLVED_{name}_PUZZLE') and at('RuinsOfAlph_InnerChamber'),
              f'{room}: solved with buttons, and down into the Inner Chamber')
        run('clearflag FLAG_CHEAT_REPEL', 'savestate .reclamation/ruins.state')
        mon = wild_battle_mon(emu, 'warp RuinsOfAlph_InnerChamber 16 5')
        check(bool(mon) and mon['species'] == SPECIES['SPECIES_UNOWN'], f'{room}: a wild UNOWN below')
        run('loadstate .reclamation/ruins.state', 'setflag FLAG_CHEAT_REPEL')

    for who in (1, 2):
        person = next(o for o in find_map('RuinsOfAlph_ResearchCenter').json['object_events']
                      if o['script'].endswith(f'Scientist{who}'))
        wanted = {1: 'Our investigation', 2: 'Why did those'}[who]
        said = ''
        for _ in range(4):          # one walks about
            run(f'warp RuinsOfAlph_ResearchCenter {person["x"]} {person["y"] + 1}', 'frames 40', 'press UP 4 12',
                'press A 4 40')
            said = ' '.join(decode_text(emu.read('gStringVar4', 200)).split())
            settle()
            if wanted in said:
                break
        check(wanted in said, f'scientist {who} with all four solved: {said[:50]}')

    run('warp RuinsOfAlph_HoOhChamber 5 6', 'frames 200')
    check(not flag('FLAG_WALL_OPENED_IN_HO_OH_CHAMBER'), "HoOh: the wall is shut without HO-OH")
    lead_with_ho_oh()
    assert emu.party()[0]['species'] == SPECIES['SPECIES_HO_OH'], 'the party change did not take'
    run('warp RuinsOfAlph_HoOhChamber 5 6', 'frames 400')
    settle()
    check(flag('FLAG_SAW_WALL_OPEN_IN_HO_OH_CHAMBER'), 'HoOh: the wall opens with HO-OH in front')
    run('shot .reclamation/ruins-ho-oh.png')
sys.exit(bool(bad))
