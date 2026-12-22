"""Executive Max names a stolen POKeMON by its species; the battle keeps its nickname (issue 87).

Run: tools/reclamation.py rebuild-all azaleatown --no-release, then
  tools/reclamation.py py tools/tests/check_max_names.py
The debug Stolen Party leads with a CHARIZARD nicknamed BLAZE. In the SLOWPOKE WELL, MAX (5,5) says
"Remember your CHARIZARD?"; the battle that follows sends out and names BLAZE.
The refusal lines of the Reclamation are checked in check_reclamation.py.
"""
from reclamation import debug_rom, decode_text, emu_run_line, in_battle, open_target

bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def text(symbol: str) -> str:
    return ' '.join(decode_text(emu.read(emu.addr(symbol), 300)).split())


emu, _ = open_target(debug_rom('azaleatown'))
with emu:
    for line in ('boot', 'setflag FLAG_CHEAT_REPEL', 'setvar VAR_MAP_SCENE_SLOWPOKE_WELL_B1F 1',     # GOLD's warning at the entrance is over
                 'warp SlowpokeWell_B1F 5 6', 'frames 60', 'press UP 2 30', 'press A 4 90'):
        emu_run_line(emu, line, 'max-names')
    said = text('gStringVar4')
    for _ in range(12):                       # his words come a page at a time
        if 'Remember your' in said:
            break
        emu_run_line(emu, 'press A 4 40', 'max-names')
        said = text('gStringVar4')
    check('MAX says the species: "Remember your CHARIZARD?"', 'Remember your CHARIZARD?' in said and 'BLAZE' not in said, said)
    shown = set()
    for _ in range(200):
        emu_run_line(emu, 'press B 4 20', 'max-names')
        if in_battle(emu):
            shown.add(text('gDisplayedStringBattle'))
            if any('BLAZE' in s for s in shown):
                break
    lead = emu.party('gEnemyParty', count=1)[0]
    check('his first POKeMON is still nicknamed BLAZE', lead['nickname'] == 'BLAZE', lead['nickname'])
    check('and the battle names it BLAZE, never CHARIZARD', any('BLAZE' in s for s in shown) and not any('CHARIZARD' in s for s in shown), sorted(shown))
print(f'{bad} failed')
raise SystemExit(bool(bad))
