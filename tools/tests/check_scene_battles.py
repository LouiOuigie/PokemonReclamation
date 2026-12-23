"""A battle that starts from a step-on scene starts, whoever was talked to last (issue 77).

Run: tools/reclamation.py build-playtest route40, then
  tools/reclamation.py py tools/tests/check_scene_battles.py
Gold's battle at the Lighthouse in Olivine waited forever when the last person talked to had the number of a person
walking about on this map (the sailor, number 1) and the scene froze them in mid-step. The scene is entered at many
times; the battle is played for only at those that froze the sailor in mid-step.
"""
import os
from reclamation import ROOT, emu_run_line, in_battle, open_target

STATE = os.path.join(ROOT, '.reclamation', 'scene-battles.ss')
SAILOR = 1
OBJECT_EVENT_SIZE, LOCAL_ID, CURRENT_COORDS, PREVIOUS_COORDS = 0x24, 0x08, 0x10, 0x14
started = []
emu, _ = open_target('playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'scene battles')

    def sailor_in_mid_step() -> bool:
        for i in range(16):
            a = emu.addr('gObjectEvents') + i * OBJECT_EVENT_SIZE
            if emu.r8(a) & 1 and emu.r8(a + LOCAL_ID) == SAILOR:
                return emu.r32(a + CURRENT_COORDS) != emu.r32(a + PREVIOUS_COORDS)
        raise AssertionError('the sailor is not on the map')

    run('frames 300', 'setvar VAR_RECLAMATION_SCENE 0', 'setflag FLAG_CHEAT_REPEL',
        'setvar VAR_MAP_SCENE_OLIVINE_CITY 1', 'setvar VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD 0',
        'warp OlivineCity 29 29', 'frames 120', 'press UP 2 20', f'savestate {STATE}')
    for wait in range(1, 601, 5):
        run(f'loadstate {STATE}', f'frames {wait}')
        emu.raw(f'w16 {emu.addr("gSpecialVar_LastTalked")} {SAILOR}')
        run('press UP 16 20')
        assert emu.r8('sLockFieldControls'), 'the scene did not start'
        if not sailor_in_mid_step():
            continue
        for _ in range(60):
            if in_battle(emu):
                break
            run('press A 4 20')
        started.append(in_battle(emu))
        if len(started) == 6:
            break
os.remove(STATE)
ok = len(started) == 6 and all(started)
print('ok    ' if ok else 'FAILED', f'the sailor frozen in mid-step: the battle started {started.count(True)} of {len(started)} times')
raise SystemExit(not ok)
