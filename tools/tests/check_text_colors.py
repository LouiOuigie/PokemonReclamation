"""Every person and POKeMON sprite has its text colour (src/dynamic_placeholder_text_util.c, sTextColorTable).

Sprites past the table's end spoke in grey: every one added after WHITNEY, found with WALLACE (2026-12-18).
Run: tools/reclamation.py py tools/tests/check_text_colors.py
"""
import re, sys
from reclamation import GAME, defines, read

ids = {v: k for k, v in defines('include/constants/event_objects.h').items() if k.startswith('OBJ_EVENT_GFX_')}
src = read(f'{GAME}/src/dynamic_placeholder_text_util.c')
pairs = {v // 2 for v, k in ids.items() if f'[{k} / 2]' in src}
count = int(re.search(r'#define NUM_OBJ_EVENT_GFX\s+(\d+)', read(f'{GAME}/include/constants/event_objects.h'))[1])
missing = [ids[i] for i in sorted(ids) if i < count and i // 2 not in pairs]
print('FAILED no text colour:' if missing else 'ok     every sprite has its text colour', *missing)
sys.exit(1 if missing else 0)
