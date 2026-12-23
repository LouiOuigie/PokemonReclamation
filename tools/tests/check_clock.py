"""The in-game clock (src/clock.c, #56): OPTION's TIME moves and keeps it, and EEVEE evolves by it after a battle.

Run: tools/reclamation.py build-playtest route37, then
  tools/reclamation.py py tools/tests/check_clock.py [ROM]
check_trade_evolutions.py has the hours where day ends, by RARE CANDY; check_saves.py that a save keeps the shift.
"""
import struct
import sys
from reclamation import SUBSTRUCT_ORDERS, defines, emu_run_line, open_target

CONST = defines('include/constants/species.h', 'include/constants/flags.h', 'include/constants/moves.h')
START_MENU_OPTION, STATE = 5, '.reclamation/clock.state'
SHIFT, PLAY_TIME = 0x9A, 0xE        # SaveBlock2's localTimeOffset.hours, playTimeHours
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'clock')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def shift() -> int:
    return emu.r8(emu.r32('gSaveBlock2Ptr') + SHIFT)


def option_time(keys: str, times: int, shot: str) -> None:
    """START, OPTION, up to TIME, then KEYS, and out."""
    run('press START 4 40')
    for _ in range(12):
        if emu.r8(emu.addr('sStartMenuOrder') + emu.r8('sStartMenuCursorPos')) == START_MENU_OPTION:
            break
        run('press DOWN 4 10')
    run('press A 4 90', 'press UP 4 12', 'press UP 4 12', *[f'press {keys} 4 12'] * times, f'shot {shot}', 'press A 4 120', 'mash B 3 40')


def eevee(hour: int) -> int:
    """An EEVEE that loves the player, one point from level 42, wins a battle at that hour; what it is then."""
    run(f'loadstate {STATE}')
    mon, sb2 = emu.addr('gPlayerParty'), emu.r32('gSaveBlock2Ptr')
    box = emu.read(mon, 80)
    pid, ot = struct.unpack('<II', box[:8])
    key, at = pid ^ ot, 3 * SUBSTRUCT_ORDERS[pid % 24].index('G')
    data = [w ^ key for w in struct.unpack('<12I', box[32:])]
    data[at], data[at + 1], data[at + 2] = CONST['SPECIES_EEVEE'], 42 ** 3 - 1, data[at + 2] & ~0xFF00 | 255 << 8
    a = 3 * SUBSTRUCT_ORDERS[pid % 24].index('A')
    data[a], data[a + 1], data[a + 2] = CONST['MOVE_SWIFT'], 0, 20
    checksum = sum(struct.unpack('<24H', struct.pack('<12I', *data))) & 0xFFFF
    run(*(f'w32 {mon + 32 + 4 * i:#x} {w ^ key:#x}' for i, w in enumerate(data)), f'w16 {mon + 28:#x} {checksum:#x}', f'w8 {mon + 84:#x} 41', f'w8 {emu.addr("gPlayerPartyCount"):#x} 1',
        f'w32 {sb2 + PLAY_TIME:#x} 0', f'w8 {sb2 + SHIFT:#x} {(hour - 10) % 24}')
    run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'clearflag TRAINER_CAMPER_LIAM', 'warp PewterCity_Gym 3 9', 'frames 60',
        'press UP', 'press A 4 60', 'mash A 3 60')
    run('wait battle-menu 3000', 'win', 'frames 300')
    for _ in range(40):                 # through the evolution; B would stop it
        if emu.in_overworld():
            break
        run('press A 4 100')
    return emu.party()[0]['species']


with emu:
    run('frames 300', f'savestate {STATE}')
    check('an untouched clock is not shifted', shift() == 0, shift())
    option_time('RIGHT', 11, '.reclamation/clock-right.png')
    check('OPTION moves the clock on by 11 hours', shift() == 11, shift())
    check('and the game goes on', emu.in_overworld() and not emu.r8('sLockFieldControls'))
    option_time('LEFT', 13, '.reclamation/clock-left.png')
    check('and back by 13, past midnight', shift() == 22, shift())
    for hour, want in ((12, 'ESPEON'), (22, 'UMBREON')):
        got = eevee(hour)
        check(f'EEVEE wins a battle at {hour}:00 and is {want}', got == CONST['SPECIES_' + want], got)
sys.exit(bool(bad))
