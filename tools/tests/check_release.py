"""The release game as a new player meets it (issue 99): nothing left over for testers.

Run: tools/reclamation.py build, then
  tools/reclamation.py py tools/tests/check_release.py [ROM]        (a ROM needs its .sym beside it)
No cheat or scenario code in the ROM; the FireRed header; the title; NEW GAME to the player's room; a START menu
without CHEATS; SAVE, and CONTINUE in a new emulator, whose menu shows the version; R opens HELP, no more.
Pictures: .reclamation/shots/release/.
"""
import os
import re
import sys
from reclamation import GAME, ROOT, STATE_DIR, Emu, emu_run_line, map_name

ROM = sys.argv[1] if len(sys.argv) > 1 else os.path.join(GAME, 'pokefirered.gba')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'release')
os.makedirs(SHOTS, exist_ok=True)
SAV = os.path.join(STATE_DIR, 'check-release.sav')
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'release')


symbols = open(ROM[:-4] + '.sym').read()
left = sorted(set(re.findall(r'\b\w*(?:OpenCheatsMenu|DebugFinish|DebugGiveMon|DebugStart)\w*', symbols)))
check('no cheat, scenario or debug-start code', not left, left)
data = open(ROM, 'rb').read()
check('the header is FireRed (USA) 1.0\'s', data[0xA0:0xB0] == b'POKEMON FIREBPRE' and data[0xBC] == 0, data[0xA0:0xBD])

emu = Emu(ROM)
run('frames 1700', f'shot {SHOTS}/1-title.png')
run('boot')
check('NEW GAME reaches the player\'s room', map_name(*emu.player()[:2]) == 'PalletTown_PlayersHouse_2F', emu.player())
run('press START 4 60', f'shot {SHOTS}/2-menu.png')
order = list(emu.read('sStartMenuOrder', emu.r8('sNumStartMenuItems')))
check('the START menu has only FireRed\'s entries', order and max(order) <= 6, order)
counter = emu.r32('gSaveCounter')
for _ in range(12):
    if emu.r8(emu.addr('sStartMenuOrder') + emu.r8('sStartMenuCursorPos')) == 4:
        break
    run('press DOWN 4 10')
for _ in range(40):
    run('press A 4 40')
    if emu.r32('gSaveCounter') != counter and not emu.r8('sLockFieldControls'):
        break
check('the game saves', emu.r32('gSaveCounter') != counter and not emu.r8('sLockFieldControls'))
where = emu.player()
emu.raw(f'savedata {SAV}')
emu.close()
emu = Emu(ROM, SAV)
run('frames 1700', 'press START 4 90', 'frames 60', 'press START 4 170', f'shot {SHOTS}/3-continue.png', 'boot')
check('SAVE, and CONTINUE to the same place', emu.player() == where, (where, emu.player()))
for _ in range(100):                       # "Previously on your quest..."
    if emu.in_overworld() and not emu.r8('gQuestLogState') and not emu.r8('sLockFieldControls'):
        break
    run('press B 4 20')
flags = emu.read(emu.r32('gSaveBlock1Ptr') + 0xEE0, 0x120)
run('press R 4 60')                        # the testers' ROMs toggle REPEL here; FireRed opens HELP (its flag: 0x83C)
now = emu.read(emu.r32('gSaveBlock1Ptr') + 0xEE0, 0x120)
changed = [hex(i) for i in range(0x900) if (flags[i // 8] ^ now[i // 8]) >> i % 8 & 1]
check('R opens HELP and toggles nothing else', set(changed) <= {'0x83c'}, changed)
emu.close()
raise SystemExit(bool(bad))
