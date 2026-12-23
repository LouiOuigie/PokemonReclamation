"""The old man in MAHOGANY says the right thing for the story (issue 77).

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_mahogany_gramps.py
Before the hideout is cleared: the GYARADOS; after it: the MAGIKARP; from the RADIO TOWER to CLAIR's badge: the
road east; after her badge: the MAGIKARP again. He walks about, so he is met where he stands.
"""
import os
from reclamation import ROOT, decode_text, emu_run_line, open_target

SHOT = os.path.join(ROOT, '.reclamation', 'shots', 'mahogany-gramps.png')
bad = 0
emu, _ = open_target('playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'gramps')
    run('frames 300', 'setvar VAR_RECLAMATION_SCENE 0', 'setvar VAR_MAP_SCENE_MAHOGANY_TOWN 2')
    for hideout, tower, badge, want in ((0, 0, 0, 'GYARADOS rampage'), (1, 0, 0, 'MAGIKARP have returned'), (1, 1, 0, 'BLACKTHORN CITY'), (1, 1, 1, 'MAGIKARP have returned')):
        for on, flag in ((hideout, 'FLAG_CLEARED_ROCKET_HIDEOUT'), (tower, 'FLAG_CLEARED_RADIO_TOWER'), (badge, 'FLAG_JOHTO_BADGE08_GET')):
            run(f"{'set' if on else 'clear'}flag {flag}")
        said = ''
        for _ in range(12):                         # he paces: stand below his spot and speak until it is he who answers
            run('warp MahoganyTown 6 9', 'frames 40', 'press UP 2 20', 'press A 4 60')
            if emu.r8('sLockFieldControls'):
                said = ' '.join(decode_text(emu.read(emu.addr('gStringVar4'), 400)).split()).replace('?', ' ')
                if 'BLACKTHORN' in said:
                    run('press A 4 150', f'shot {SHOT}')
                for _ in range(40):
                    if not emu.r8('sLockFieldControls'):
                        break
                    run('press B 4 30')
                break
        ok = want in said
        bad += not ok
        print('ok    ' if ok else 'FAILED', f'hideout {hideout}, tower {tower}, badge {badge}: "{want}"', '' if ok else said)
raise SystemExit(bool(bad))
