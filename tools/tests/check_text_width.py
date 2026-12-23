"""No line of our dialogue is cut off at the right of its text box.

Run: tools/reclamation.py py tools/tests/check_text_width.py
Measures every line that is not FireRed's own with the game's font (sFontNormalLatinGlyphWidths). A line of 212 pixels
still shows whole; ROUTE 39's TRAINER TIPS (250), KYLE (216) and CLAIR's statue (215) did not (2026-12-23). A line with
a name or number in it ({PLAYER}, {STR_VAR_1}) is measured with the longest name; those are listed, not failed, as most
hold something shorter.
"""
import os
import re
import subprocess
from reclamation import GAME, ROOT, read

FIRERED, FITS = 'ce6406d8c', 212
source = re.search(r'sFontNormalLatinGlyphWidths\[\]\s*=\s*\{(.*?)\};', read(os.path.join(GAME, 'src/text.c')), re.S)[1]
WIDTHS = [int(n) for n in re.findall(r'\b\d+\b', source)]
CODES = {m[1][-1]: int(m[2], 16) for m in re.finditer(r"^'(\\?.)'\s*=\s*([0-9A-F]{2})\s*(?:@.*)?$", read(os.path.join(GAME, 'charmap.txt')), re.M)}
FILLED = {'PLAYER': 7 * 6, 'RIVAL': 7 * 6, 'STR_VAR_1': 10 * 6, 'STR_VAR_2': 10 * 6, 'STR_VAR_3': 10 * 6}


def width(line: str) -> int:
    total = 0
    for part in re.findall(r'\{[^}]*\}|.', line):
        if part[0] == '{':
            total += FILLED.get(part[1:-1], 0)
        else:
            total += WIDTHS[CODES[part]] if part in CODES else 6
    return total


def firered(path: str) -> str:
    return subprocess.run(['git', 'show', f'{FIRERED}:{path}'], cwd=ROOT, capture_output=True, text=True).stdout


measured, bad = 0, 0
for folder, _, files in os.walk(os.path.join(GAME, 'data/maps')):
    if 'text.inc' not in files:
        continue
    path = os.path.join(folder, 'text.inc')
    old = firered(os.path.relpath(path, GAME))
    for number, row in enumerate(read(path).splitlines(), 1):
        string = re.search(r'\.string "(.*)"', row)
        if not string or row.strip() in old:
            continue
        for line in re.split(r'\\[nlp]|\$', string[1]):
            measured += 1
            wide = width(line)
            if wide > FITS:
                bad += '{' not in line
                print('note  ' if '{' in line else 'FAILED', f'{os.path.relpath(path, GAME)}:{number} {wide} pixels: {line}')
print('FAILED' if bad else 'ok    ', f'{measured} lines measured, {bad} too wide')
raise SystemExit(bool(bad))
