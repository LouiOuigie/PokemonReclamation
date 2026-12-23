"""CLAIR says where HM07 WATERFALL is, only to a player who walked past it.

Run: tools/reclamation.py build-playtest blackthorn, then
  tools/reclamation.py py tools/tests/check_waterfall_hint.py [ROM]
The way to the League needs HM07, an item ball on the ICE PATH's first floor, and nobody else says where it is. The
RISINGBADGE scene is played with the answers of tools/scenarios/dragon-shrine.txt, without HM07 and with it.
"""
import sys
from reclamation import ROOT, decode_text, defines, emu_run_line, open_target, read

CONST = defines('include/constants/items.h', 'include/constants/flags.h')
ROM = sys.argv[1] if len(sys.argv) > 1 else 'playtest'
KEYS = [line for line in read(f'{ROOT}/tools/scenarios/dragon-shrine.txt').splitlines() if line and line[0] != '#']
KEYS = [k for k in KEYS[KEYS.index('warp DragonShrine 0') + 1:] if not k.startswith(('clip', 'shot'))]
bad = 0
for has in (False, True):
    emu, _ = open_target(ROM)
    with emu:
        def run(line: str) -> None:
            emu_run_line(emu, line, 'waterfall')

        def badge() -> bool:
            n = CONST['FLAG_JOHTO_BADGE08_GET']
            return bool(emu.r8(emu.r32('gSaveBlock1Ptr') + 0xEE0 + n // 8) >> n % 8 & 1)

        for line in ('boot', 'setflag TRAINER_LEADER_CLAIR'):
            run(line)
        slots, size = emu.r32(emu.addr('gBagPockets') + 24), emu.r8(emu.addr('gBagPockets') + 28)      # the TM CASE
        key = emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF
        at = next(slots + 4 * i for i in range(size) if emu.r16(slots + 4 * i) in (0, CONST['ITEM_HM07']))
        run(f"w16 {at:#x} {CONST['ITEM_HM07'] if has else 0}")
        run(f'w16 {at + 2:#x} {(1 if has else 0) ^ key}')
        run('warp DragonShrine 0')
        said = ''
        words = [k.split() for k in KEYS]
        for one in [p for w in words for p in ([f'press {w[1]} 4 {w[3]}'] * int(w[2]) if w[0] == 'mash' else [' '.join(w)])]:
            if badge():                                  # what she says comes after it
                break
            run(one)
        for _ in range(400):
            said += ' '.join(decode_text(emu.read('gStringVar4', 400)).split())
            if emu.in_overworld() and not emu.r8('sLockFieldControls'):
                break
            run('press B 4 26')
        ok = badge() and ('You don' in said and 'HM07' in said) != has
        bad += not ok
        print('ok    ' if ok else 'FAILED', f'{"with" if has else "without"} HM07: CLAIR {"says nothing of it" if has else "says where it is"}')
raise SystemExit(bool(bad))
