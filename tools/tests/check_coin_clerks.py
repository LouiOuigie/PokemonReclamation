"""Goldenrod's and Celadon's coin clerks each greet you for their own Game Corner, and sell coins.

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_coin_clerks.py [ROM]
Goldenrod's used Celadon's whole script, "Welcome to ROCKET GAME CORNER!" included (a blind playtest, 2026-12-23).
"""
import sys
from reclamation import decode_text, emu_run_line, find_map, open_target

CLERKS = {'GoldenrodCity_GameCorner': 'Welcome to the GAME CORNER', 'CeladonCity_GameCorner': 'Welcome to ROCKET GAME'}
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'coin-clerks')

    def text() -> str:
        return ' '.join(decode_text(emu.read('gStringVar4', 200)).split())

    run('frames 300', 'setflag FLAG_GOT_COIN_CASE')
    for name, greeting in CLERKS.items():
        clerk = next(o for o in find_map(name).json['object_events'] if o['script'] == f'{name}_EventScript_CoinsClerk')
        # Across the counter from the clerk; 1000 for 50 coins is the first choice.
        run(f'warp {name} {clerk["x"]} {clerk["y"] + 2}', 'frames 40', 'press UP 4 10', 'press A 4 200')
        said = text()
        run('press A 4 250', 'press A 4 60', 'frames 120')
        after = text()
        while emu.r8('sLockFieldControls'):
            run('press B 4 30')
        ok = greeting in said and 'Here are your COINS' in after
        bad += not ok
        print('ok    ' if ok else 'FAILED', f'{name}: {said[:45]} / {after[:40]}')
sys.exit(bool(bad))
