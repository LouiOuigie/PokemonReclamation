"""PROF. ELM heals the player's POKeMON between the starter and the Mystery Egg, as he says he will.

Run: tools/reclamation.py rebuild-all violetcity --no-release, then
  tools/reclamation.py py tools/tests/check_elm_heals.py
Reported from the #77 playtests: he said "come back here and I will see to them" and did nothing. The first
POKeMON is left with 1 HP, poisoned; ELM is spoken to with the lab's scene at 2 and 3 (at 4 the Mystery Egg's scene starts at the door, and the errand is over).
"""
import os
from reclamation import ROOT, debug_rom, emu_run_line, open_target

SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'elm')
os.makedirs(SHOTS, exist_ok=True)
bad = 0
emu, _ = open_target(debug_rom('violetcity'))
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'elm-heals')
    run('boot')
    mon = emu.addr('gPlayerParty')
    for scene in (2, 3):
        run(f'setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB {scene}', 'warp NewBarkTown_ElmsLab 6 4', 'frames 60')
        for _ in range(200):                    # a scene of the lab's own, on arriving
            if not emu.r8('sLockFieldControls'):
                break
            run('press B 4 20')
        run(f'w16 {mon + 86:#x} 1', f'w32 {mon + 80:#x} 8', 'press UP 2 30', 'press A 4 90')
        if scene == 2:
            run(f'shot {SHOTS}/1.png', 'press A 4 30', 'frames 400', f'shot {SHOTS}/2.png')
        for _ in range(200):
            if not emu.r8('sLockFieldControls'):
                break
            run('press B 4 30')
        hp, most, status = emu.r16(mon + 86), emu.r16(mon + 88), emu.r32(mon + 80)
        ok = hp == most and not status
        bad += not ok
        print('ok    ' if ok else 'FAILED', f'scene {scene}: ELM heals HP and poison', '' if ok else (hp, most, status))
raise SystemExit(bool(bad))
