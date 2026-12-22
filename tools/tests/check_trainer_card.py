"""The trainer card shows KANTO's eight badges and, once PROF. ELM has given the JOHTO starter, JOHTO's under them.

Run (any playtest scenario): tools/reclamation.py build-playtest mtsilver, then
  tools/reclamation.py py tools/tests/check_trainer_card.py
Sets badges in memory, opens the card from the Start menu and looks in each of the sixteen boxes
for a badge's black outline (the band behind has no black).
"""
import os
from PIL import Image
from reclamation import ROOT, emu_run_line, open_target

bad = 0
KANTO = [f'FLAG_BADGE0{n}_GET' for n in range(1, 9)]
JOHTO = [f'FLAG_JOHTO_BADGE0{n}_GET' for n in range(1, 9)]
shot = os.path.join(ROOT, '.reclamation/shots/trainer-card.png')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def card(have: set[str], starter: bool = True) -> list[bool]:
    """Which of the sixteen places hold a badge, the upper row first."""
    emu, _ = open_target('playtest')
    with emu:
        for line in ['frames 300', f'setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB {5 if starter else 0}'] + [f"{'setflag' if f in have else 'clearflag'} {f}" for f in KANTO + JOHTO] \
                + ['press START 4 40', 'press DOWN 4 20', 'press DOWN 4 20', 'press DOWN 4 20', 'press A 4 200', f'shot {shot}']:
            emu_run_line(emu, line, 'trainer-card')
    screen = Image.open(shot).convert('RGB')
    return [any(screen.getpixel((32 + 24 * n + x, y0 + y)) == (0, 0, 0) for x in range(16) for y in range(16))
            for y0 in (112, 128) for n in range(8)]


for what, have in (('all sixteen badges', set(KANTO + JOHTO)), ("KANTO's eight only", set(KANTO)),
                   ('the PLAINBADGE and the EARTHBADGE missing', set(KANTO + JOHTO) - {JOHTO[2], KANTO[7]}), ('no badge', set())):
    want = [f in have for f in KANTO + JOHTO]
    seen = card(have)
    check(f'{what}: each box shows its badge or stays empty', seen == want, seen)
# before the JOHTO starter: FireRed's card, one row (the lower one), with the word BADGES where the upper row would be
seen = card(set(KANTO), starter=False)
check("before the JOHTO starter: KANTO's badges in the one row", seen == [False] * 8 + [True] * 8, seen)
word = Image.open(shot).convert('RGB').crop((16, 120, 48, 128))
colours = {c for _, c in word.getcolors()}
check('and the word BADGES is on the card', (255, 255, 255) in colours, sorted(colours)[:6])
raise SystemExit(bool(bad))
