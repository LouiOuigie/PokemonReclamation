"""Two pictures that were stand-ins: the SILVER WING's bag icon and the Route 34 gate's BUTTERFREE.

Run (any debug start; it is built for the Tin Tower's): tools/reclamation.py rebuild-all tintower --no-release, then
  tools/reclamation.py py tools/tests/check_stand_in_pictures.py
Reads the game's item icon table and the gate's people in memory. How they look: tools/scenarios/silver-wing-butterfree.txt.
"""
from reclamation import debug_rom, defines, emu_run_line, open_target

CONST = defines('include/constants/items.h', 'include/constants/event_objects.h')
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


emu, _ = open_target(debug_rom('tintower'))
with emu:
    for line in ('boot', 'warp Route34IlexForestGate 7 7', 'frames 60'):
        emu_run_line(emu, line, 'stand-ins')
    icon = [emu.r32(emu.addr('sItemIconTable') + 8 * CONST['ITEM_SILVER_WING'] + 4 * i) for i in (0, 1)]
    check('the SILVER WING has its own icon and colours', icon == [emu.addr('gItemIcon_SilverWing'), emu.addr('gItemIconPalette_SilverWing')], icon)
    # struct ObjectEvent is 0x24 bytes; graphicsId is its byte 5, the active bit is bit 0 of byte 0
    people = [emu.r8(emu.addr('gObjectEvents') + 0x24 * i + 5) for i in range(16) if emu.r8(emu.addr('gObjectEvents') + 0x24 * i) & 1]
    check('the gate has a BUTTERFREE and no CLEFAIRY', CONST['OBJ_EVENT_GFX_BUTTERFREE'] in people and CONST['OBJ_EVENT_GFX_CLEFAIRY'] not in people, people)
raise SystemExit(bool(bad))
