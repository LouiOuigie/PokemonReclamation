"""Beating Executive Max in the SLOWPOKE WELL, where the player is meant to lose (issue 48), and the
research note in the hideout (issue 67).

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_early_win.py
Lost: no flag, and KURT says nothing of it. Won: the flag, five LUXURY BALLs from KURT, once. In the
RADIO TOWER MAX remembers it, only after a win. The note on the bench in TeamRocketBase_B3F can be read from below. Pictures: .reclamation/shots/early-win/.
"""
import os
import subprocess
import sys
from reclamation import ROOT, decode_text, defines, emu_run_line, flag_address, in_battle, open_target

CONST = defines('include/constants/flags.h')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'early-win')
os.makedirs(SHOTS, exist_ok=True)
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'early-win')


def flagged(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, name)
    return bool(emu.r8(addr) >> bit & 1)


def talk_out() -> str:
    """B until no script holds the player; all that was said."""
    said: list[str] = []
    for _ in range(200):
        text = ' '.join(decode_text(emu.read(emu.addr('gStringVar4'), 500)).split())
        if text not in said:
            said.append(text)
        if emu.in_overworld() and not emu.r8('sLockFieldControls'):
            break
        run('press B 4 30')
    return ' / '.join(said)


def well(win: bool) -> None:
    name = 'won' if win else 'lost'
    run('setvar VAR_MAP_SCENE_SLOWPOKE_WELL_B1F 1', 'clearflag FLAG_HIDE_SLOWPOKE_WELL_ROCKETS', 'clearflag FLAG_BEAT_MAX_IN_SLOWPOKE_WELL',
        'clearflag FLAG_GOT_LUXURY_BALLS_FROM_KURT', 'setflag FLAG_GOT_BALL_FROM_KURT', 'setvar VAR_CELEBI_SCENE 0')
    if win:
        run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    else:                                   # one POKeMON, 1 HP: Max knocks it out
        run('clearflag FLAG_CHEAT_ONE_HIT_KO', 'clearflag FLAG_CHEAT_NO_DAMAGE', 'w8 gPlayerPartyCount 1', f"w16 {emu.addr('gPlayerParty') + 86:#x} 1")
        for i in range(125):
            emu.raw(f"w32 {emu.addr('gPlayerParty') + 100 + 4 * i:#x} 0")
    run('warp SlowpokeWell_B1F 5 6', 'frames 60', 'press UP 2 30')
    for _ in range(30):
        if in_battle(emu):
            break
        run('press A 4 40')
    assert in_battle(emu), 'no battle'
    if win:
        run('win 40000')
    else:
        for _ in range(200):
            if not in_battle(emu):
                break
            run('press A 4 60')
    talk_out()
    check(f'{name}: the flag for the win is {win}', flagged('FLAG_BEAT_MAX_IN_SLOWPOKE_WELL') == win)
    run('setvar VAR_MAP_SCENE_AZALEA_TOWN 3', 'clearflag FLAG_HIDE_KURTS_HOUSE_KURT', 'warp AzaleaTown_KurtsHouse 3 4', 'frames 60', 'press UP 2 30', 'press A 4 90')
    if win:
        run(f'shot {SHOTS}/kurt.png')
    said = talk_out()
    check(f'{name}: KURT {"gives his BALLS" if win else "says nothing of it"}', ('saw it all' in said, flagged('FLAG_GOT_LUXURY_BALLS_FROM_KURT')) == (win, win), said)
    if win:
        run('press A 4 60')
        again = talk_out()
        check('won: and only once', 'saw it all' not in again and 'works best' in again, again)


def tower() -> None:
    for won in (False, True):
        run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'setflag FLAG_RADIO_TOWER_TAKEOVER', 'clearflag FLAG_CLEARED_RADIO_TOWER',
            'setvar VAR_MAP_SCENE_RADIO_TOWER_5F 1', f"{'set' if won else 'clear'}flag FLAG_BEAT_MAX_IN_SLOWPOKE_WELL", 'warp RadioTower_5F 17 6', 'frames 60', 'walk down 1')
        for _ in range(60):
            if in_battle(emu):
                break
            run('press A 4 40')
        assert in_battle(emu), 'no battle with the boss'
        run('win 40000')
        said = talk_out()
        check(f'RADIO TOWER, {"after a win" if won else "without one"}: MAX {"remembers" if won else "does not mention"} the WELL', ('WELL was luck' in said.replace('?', ' '), "won't cut it" in said) == (won, True), said)


def note() -> None:
    run('setflag FLAG_CLEARED_ROCKET_HIDEOUT', 'warp TeamRocketBase_B3F 21 11', 'frames 60', 'press UP 2 30', f'shot {SHOTS}/note-place.png', 'press A 4 90', f'shot {SHOTS}/note.png')
    said = talk_out()
    check('the research note can be read', 'Abnormal behavior' in said and 'it is nothing' in said, said)


if len(sys.argv) > 1:                       # one part, in its own process
    emu, _ = open_target('playtest')
    with emu:
        run('frames 300', 'setflag FLAG_CHEAT_REPEL')
        {'won': lambda: well(True), 'lost': lambda: well(False), 'tower': tower, 'note': note}[sys.argv[1]]()
    raise SystemExit(bool(bad))
parts = [subprocess.Popen(['uv', 'run', '--quiet', 'tools/reclamation.py', 'py', 'tools/tests/check_early_win.py', part], cwd=ROOT) for part in ('won', 'lost', 'tower', 'note')]
raise SystemExit(any([p.wait() for p in parts]))
