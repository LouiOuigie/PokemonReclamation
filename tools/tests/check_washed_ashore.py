"""From the Theft to the first POKeMON of JOHTO (the project owner, 2026-12-25), as RED and as LEAF.

Run: tools/reclamation.py rebuild-all sendoff --no-release, then
  tools/reclamation.py py tools/tests/check_washed_ashore.py
From the ship's cabin, where the Theft starts by itself:
1. The player drifts to NEW BARK TOWN's shore, lying down; the FISHERMAN finds them.
2. They wake up in GOLD's bed and get up beside it, on their feet and in their usual clothes.
3. Down the stairs GOLD introduces himself and sends them to PROF. ELM.
4. ROUTE 29 is closed until there is a POKeMON; the FISHERMAN is glad they are up.
5. ELM greets them and offers the three; GOLD comes in, knows them, and battles.
6. None of the scenes comes twice, nor in a save made past them before they existed (VAR_CASTAWAY_SCENE 0).
"""
import subprocess
import sys
from reclamation import ROOT, debug_rom, decode_text, defines, emu_run_line, in_battle, map_name, open_target

CONST = defines('include/constants/vars.h', 'include/constants/event_objects.h')
ROOM, HOUSE, LAB = 'NewBarkTown_GoldsHouse_2F', 'NewBarkTown_GoldsHouse_1F', 'NewBarkTown_ElmsLab'
bad = 0

if len(sys.argv) == 1:
    runs = [subprocess.Popen(['uv', 'run', '--quiet', 'tools/reclamation.py', 'py', 'tools/tests/check_washed_ashore.py', who], cwd=ROOT)
            for who in ('RED', 'LEAF')]
    raise SystemExit(any([r.wait() for r in runs]))
WHO = sys.argv[1]
SPRITE = 'RED' if WHO == 'RED' else 'GREEN'
SELF, LYING = f'OBJ_EVENT_GFX_{SPRITE}_NORMAL', f'OBJ_EVENT_GFX_{SPRITE}_CASTAWAY'


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', f'{WHO}: {what}', '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, f'ashore-{WHO}')


def here() -> str:
    return map_name(*emu.player()[:2])


def var(name: str) -> int:
    return emu.r16(emu.r32('gSaveBlock1Ptr') + 0x1000 + 2 * (CONST[name] - 0x4000))


def busy() -> bool:
    return bool(emu.r8('sLockFieldControls'))


def said() -> str:
    """The message on screen; what decode_text shows as ? (line breaks, commas) becomes a space."""
    return ' '.join(decode_text(emu.read(emu.addr('gStringVar4'), 600)).replace('?', ' ').split())


def sprite_x2() -> int:
    x2 = emu.r16(emu.addr('gSprites') + 0x44 * emu.r8(emu.addr('gPlayerAvatar') + 4) + 0x24)
    return x2 - 0x10000 if x2 & 0x8000 else x2


def pictures() -> int:
    """The graphics the player's sprite shows: the address of its frames."""
    return emu.r32(emu.addr('gSprites') + 0x44 * emu.r8(emu.addr('gPlayerAvatar') + 4) + 0x0C)


def frames_of(gfx: str) -> int:
    return emu.r32(emu.r32(emu.addr('gObjectEventGraphicsInfoPointers') + 4 * CONST[gfx]) + 0x1C)


def talk(until: str = '') -> str:
    """B until control is back (or UNTIL is the map); every line that was said."""
    out: list[str] = []
    for _ in range(160):
        if not out or said() != out[-1]:
            out.append(said())
        if (until and here() == until) or (not until and not busy()):
            break
        run('press B 4 26')
    return ' | '.join(out)


emu, _ = open_target(debug_rom('sendoff'))
with emu:
    run('boot')
    run(f"w8 {emu.r32('gSaveBlock2Ptr') + 8:#x} {int(WHO == 'LEAF')}", 'warp TheftShip_Cabin 2 4', 'frames 60')
    talk('NewBarkTown')

    # 1. The shore
    for _ in range(60):                                        # the map's first frames
        if emu.in_overworld() and sprite_x2() > 16:
            break
        run('frames 2')
    start, lying = sprite_x2(), pictures()
    check('adrift east of the shore, lying down', start > 60 and lying == frames_of(LYING), (start, hex(lying)))
    run('frames 120')
    check('and drifting towards it', 16 < sprite_x2() < start, sprite_x2())
    run('frames 260')
    check('washed ashore at (19,9)', sprite_x2() == 0 and emu.player()[2:4] == (19, 9), (sprite_x2(), emu.player()))
    check('without music', emu.r16('sCurrentMapMusic') in (0, 0xFFFF), emu.r16('sCurrentMapMusic'))
    words = talk(ROOM)
    check('the FISHERMAN finds them and calls GOLD', 'washed up on the shore' in words and 'GOLD! GOLD!' in words, words)

    # 2. GOLD's bed
    run('frames 60')
    check("asleep in GOLD's bed", emu.player()[2:4] == (2, 6) and pictures() == frames_of(LYING), emu.player())
    words = talk()
    check('wakes up in an unfamiliar bed', 'unfamiliar bed' in words, words)
    check('and stands beside it, as usual', emu.player()[2:4] == (3, 6) and pictures() == frames_of(SELF), emu.player())
    check("with NEW BARK TOWN's music", emu.r16('sCurrentMapMusic') not in (0, 0xFFFF))

    # 3. GOLD, by the stairs
    for way, steps in (('DOWN', 2), ('RIGHT', 7), ('UP', 6), ('LEFT', 1)):
        for _ in range(steps):
            if here() == ROOM:
                run(f'press {way} 16 6')
    run('frames 90')
    check('down the stairs', here() == HOUSE and busy(), (emu.player(), busy()))
    words = talk()
    check('GOLD introduces himself and names PROF. ELM', "I'm GOLD!" in words and 'PROF. ELM is expecting you' in words, words)
    before = emu.player()
    run('press DOWN 16 10')
    check('the player is free to go', emu.player() != before and not busy(), emu.player())
    run('warp NewBarkTown_GoldsHouse_1F 10 2', 'frames 90')
    check('he says it once', not busy())

    # 4. The town
    run('warp NewBarkTown 2 9', 'frames 60')
    check('no second shore', not busy() and pictures() == frames_of(SELF))
    run('press LEFT 20 30')
    words = talk()
    check('ROUTE 29 is closed without a POKeMON', 'PROF. ELM at his LAB first' in words and emu.player()[2:4] == (2, 9), (words, emu.player()))

    # 5. The lab
    run('warp NewBarkTown 6 8', 'frames 40', 'press UP 20 90')
    check("into ELM's lab", here() == LAB and busy(), emu.player())
    words = talk()
    check('ELM greets them and offers the three', "You're on your feet" in words and 'Choose one' in words and var('VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB') == 1, words)
    run('warp NewBarkTown_ElmsLab 8 5', 'frames 60')
    check('he says it once', not busy())
    run('press UP 2 20', 'press A 4 60')
    words = ''
    for _ in range(120):                                       # YES to the first question, no nickname
        words += said() + ' | '
        if in_battle(emu):
            break
        run('press A 4 30' if not emu.r8('gPlayerPartyCount') else 'press B 4 30')
    check('GOLD comes for his, and knows the player', 'You found the place!' in words and in_battle(emu), words[-300:])

    # 6. A save made past all this when the player still woke up in the lab
    run('win 60000')
    talk()
    run('setvar VAR_CASTAWAY_SCENE 0')
    for place in ('NewBarkTown 14 8', f'{HOUSE} 9 6', f'{ROOM} 9 6', f'{LAB} 6 12'):
        run(f'warp {place}', 'frames 90')
        check(f'an older save: nothing starts in {here()}', not busy() and pictures() == frames_of(SELF))
print(f'{WHO}: {bad} failed')
raise SystemExit(bool(bad))
