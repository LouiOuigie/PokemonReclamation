"""Evening and night colors outdoors (src/field_tint.c, #56): what the screen gets against what the game means to show.

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_field_tint.py [ROM]
In towns and on routes of KANTO, JOHTO and the SEVII ISLANDS the map's and the people's colors change with the clock and
windows' do not; by day, indoors and in caves nothing does. Leaves pictures for each hour in .reclamation/tint-*.png.
"""
import struct
import sys
from reclamation import defines, emu_run_line, open_target

CONST = defines('include/constants/flags.h')
PLTT, WINDOWS = 0x05000000, range(13 * 16, 16 * 16)
NIGHT, DAY = (18, 20, 27), (32, 32, 32)
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'field-tint')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def clock(hour: int, minute: int = 0) -> None:
    """No play time is 10:00, and 5 seconds of it are a minute."""
    sb2 = emu.r32('gSaveBlock2Ptr')
    run(f'w16 {sb2 + 0xE:#x} 0', f'w8 {sb2 + 0x10:#x} {minute // 12}', f'w8 {sb2 + 0x11:#x} {minute % 12 * 5}',
        f'w8 {sb2 + 0x9A:#x} {(hour - 10) % 24}', 'frames 3')


def tint(color: int, by: tuple[int, int, int]) -> int:
    return sum(((color >> 5 * i & 31) * by[i] >> 5) << 5 * i for i in range(3))


def wrong(by: tuple[int, int, int]) -> int:
    """How many of the 512 colors on the screen are not the game's, tinted so."""
    meant = struct.unpack('<512H', emu.read('gPlttBufferFaded', 1024))
    shown = struct.unpack('<512H', emu.read(PLTT, 1024))
    return sum(shown[i] & 0x7FFF != tint(meant[i] & 0x7FFF, DAY if i in WINDOWS else by) for i in range(512))


with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL')
    for name in ('PalletTown 12 12', 'CeruleanCity 22 21', 'Route24 11 20', 'OneIsland 14 10', 'NewBarkTown 13 8', 'GoldenrodCity 14 25', 'Route42 20 10'):
        run(f'warp {name}', 'frames 120')
        clock(12)
        day = wrong(DAY)
        run(f'shot .reclamation/tint-{name.split()[0]}-day.png')
        clock(18, 30)
        evening = tuple(emu.read('sTint', 3))
        run(f'shot .reclamation/tint-{name.split()[0]}-evening.png')
        dusk = wrong(evening)
        clock(22)
        night = wrong(NIGHT)
        run(f'shot .reclamation/tint-{name.split()[0]}-night.png')
        check(f'{name.split()[0]}: day, evening and night', (day, dusk, night) == (0, 0, 0) and evening[0] > evening[1] > 20, (day, dusk, night, evening))
    clock(19, 30)
    between = tuple(emu.read('sTint', 3))
    check('halfway from evening to night the colors are halfway too', between == (24, 22, 24), between)
    clock(22)
    run('press START 4 40', 'shot .reclamation/tint-menu.png')
    check('the START menu keeps its colors at night', wrong(NIGHT) == 0, wrong(NIGHT))
    run('mash B 3 30')
    for name in ('PalletTown_PlayersHouse_1F 5 6', 'UnionCave_1F 17 20', 'GoldenrodCity_PokemonCenter_1F 7 5'):
        run(f'warp {name}', 'frames 120')
        check(f'{name.split()[0]}: no tint at night', wrong(DAY) == 0, wrong(DAY))
    # a battle at night starts from the night's picture and keeps its colors until the screen is dark
    run('clearflag TRAINER_BUG_CATCHER_CALE', 'warp Route24 11 32', 'frames 60')
    clock(22)
    run('walk up 1')
    before, seen, dark, going = (0,) * 512, [], False, 0
    for i in range(1500):
        run('press A 1 0' if i % 30 == 0 else 'frames 1')
        going += emu.r32(emu.addr('gMain') + 4) == emu.addr('CB2_OverworldBasic') | 1       # the transition
        meant = struct.unpack('<512H', emu.read('gPlttBufferFaded', 1024))
        shown = struct.unpack('<512H', emu.read(PLTT, 1024))
        if going and not any(shown):
            dark = True
            break
        # the screen gets each picture's colors at its start, so it may still have the frame's before
        seen.append(min(sum(shown[j] & 0x7FFF != tint(m[j] & 0x7FFF, DAY if j in WINDOWS else NIGHT) for j in range(512)) for m in (meant, before)))
        before = meant
        if going == 20:
            run('shot .reclamation/tint-battle-start.png')
        if going and emu.r32(emu.addr('gMain') + 4) != emu.addr('CB2_OverworldBasic') | 1:
            break
    check('a battle starts from the night colors and goes dark in them', going > 20 and dark and not any(seen), (going, dark, seen))
sys.exit(bool(bad))
