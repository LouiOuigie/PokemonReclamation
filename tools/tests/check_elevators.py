"""A department store's elevator knows the floor you walked in from (Goldenrod's and Celadon's).

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_elevators.py [ROM]
Goldenrod's said "Now on: 1F" from every floor (a blind playtest, 2026-12-23): it was copied from Celadon's, but the
game's list of elevator floors had not been told about it. Each elevator is entered from all five floors, then ridden once.
"""
import sys
from reclamation import defines, emu_run_line, find_map, open_target

FLOOR_VAR = defines('include/constants/vars.h')['VAR_ELEVATOR_FLOOR']
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'elevators')

    def check(ok: bool, what: str) -> None:
        global bad
        bad += not ok
        print('ok    ' if ok else 'FAILED', what)

    run('frames 300')
    for city in ('GoldenrodCity', 'CeladonCity'):
        for floor in range(1, 6):
            # In by the door, then up to the buttons on the left-hand wall.
            run(f'warp {city}_DepartmentStore_{floor}F 6 2', 'frames 40', 'press UP 30 120',
                'press UP 60 20', 'press LEFT 40 20', 'press UP 30 20', 'press A 4 180')
            label, cursor = emu.var(FLOOR_VAR) - 3, 5 - emu.r8('sElevatorCursorPos')
            check((label, cursor) == (floor, floor), f'{city}, in from {floor}F: sign {label}F, cursor on {cursor}F')
            if floor == 3:
                run(f'shot .reclamation/elevator-{city}.png')
            if floor == 5:      # ride down to 2F and step out
                run('mash DOWN 3 12', 'press A 4 400')
            while emu.r8('sLockFieldControls'):
                run('press B 4 30')
        run('press DOWN 4 20', 'press RIGHT 30 20', 'press DOWN 90 120')
        sb1 = emu.r32('gSaveBlock1Ptr')
        there = find_map(f'{city}_DepartmentStore_2F')
        check((emu.r8(sb1 + 4), emu.r8(sb1 + 5)) == (there.group, there.num), f'{city}, ridden from 5F to 2F')
sys.exit(bool(bad))
