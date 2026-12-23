"""The Reclamation, won: everything the Theft took is back (issue #59).

Run (the RECLAMATION debug start): tools/reclamation.py rebuild-all reclamation --no-release, then
  tools/reclamation.py py tools/tests/check_reclamation.py
Plays tools/scenarios/reclamation.txt (the battle against Executive Max with the Stolen Party, to the
end of the scene after it) and then reads the game's memory. The start's fixture (src/new_game.c): 50000
of money, of which the Theft left 3000; PIDGEY, RATTATA and ZUBAT in box 1; 5 POTIONs, 10 ULTRA BALLs,
3 ORAN BERRYs, TM26 and the BICYCLE in the bag. Exits 1 on a failure, as the scenario alone never does.
"""
import struct
from reclamation import decode_text, ROOT, SUBSTRUCT_ORDERS, debug_rom, defines, emu_run_line, flag_address, map_name, open_target, read

CONST = defines('include/constants/flags.h', 'include/constants/species.h', 'include/constants/vars.h', 'include/constants/items.h')
NAME = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
JOHTO_TEAM = ['TYPHLOSION', 'AMPHAROS', 'GYARADOS', 'PILOSWINE', 'SUDOWOODO', 'NOCTOWL']
STOLEN = {'LAPRAS', 'SNORLAX', 'JOLTEON', 'NIDOKING', 'DRAGONITE', 'CHARIZARD'}
PRIZE = 64 * 4 * 8        # FireRed's rule: the last POKeMON's level x 4 x the class's rate (TEAM ROCKET: 8)
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def flagged(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, name)
    return bool(emu.r8(addr) >> bit & 1)


def box_species(slot: int) -> str:
    """The species in PC slot `slot` (0-29: box 1), read through the POKeMON's own encryption."""
    mon = emu.read(emu.r32('gPokemonStoragePtr') + 4 + 80 * slot, 80)
    pid, ot = struct.unpack('<II', mon[:8])
    g = 12 * SUBSTRUCT_ORDERS[pid % 24].index('G')
    return NAME.get((struct.unpack('<I', mon[0x20 + g:0x24 + g])[0] ^ pid ^ ot) & 0xFFFF, '?')


def bag() -> dict[int, int]:
    """Item id -> how many, over the bag's five pockets."""
    key = emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF
    held = {}
    for pocket in range(5):
        slots, size = emu.r32(emu.addr('gBagPockets') + 8 * pocket), emu.r8(emu.addr('gBagPockets') + 8 * pocket + 4)
        for item, count in struct.iter_unpack('<HH', emu.read(slots, 4 * size)):
            if item:
                held[item] = count ^ key
    return held


def pc_items() -> dict[int, int]:
    """Item id -> how many, in the player's item PC (30 slots at SaveBlock1 + 0x298, quantities plain)."""
    return {item: count for item, count in struct.iter_unpack('<HH', emu.read(emu.r32('gSaveBlock1Ptr') + 0x298, 4 * 30)) if item}


def fill_items_pocket() -> None:
    """One each of 42 other kinds in the Items pocket (SaveBlock1 + 0x310), so that no POTION fits."""
    key = emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF
    base = emu.r32('gSaveBlock1Ptr') + 0x310
    for slot, item in enumerate([*range(14, 52), *range(63, 67)]):
        emu_run_line(emu, f'w16 {base + 4 * slot:#x} {item}', 'reclamation')
        emu_run_line(emu, f'w16 {base + 4 * slot + 2:#x} {1 ^ key}', 'reclamation')


def watch_battle_text() -> None:
    """Notes the battle text after every few frames that run, so that no line passes between two lines of the scenario."""
    raw = emu.raw

    def watched(command: str) -> str:
        out = raw(command)
        if command.startswith(('frames ', 'press ')):
            play.shown.add(' '.join(decode_text(emu.read(emu.addr('gDisplayedStringBattle'), 300)).split()))
        return out
    emu.raw = watched


def play(full_pocket: bool) -> None:
    """The scenario to its end; with FULL_POCKET the Items pocket is filled once the game has started."""
    for n, line in enumerate(read(f'{ROOT}/tools/scenarios/reclamation.txt').splitlines()):
        if line.strip() not in ('clip', 'clip end'):
            emu_run_line(emu, line, 'reclamation')
        if full_pocket and line.split()[:1] in (['boot'], ['frames']) and not play.filled:
            fill_items_pocket()
            play.filled = True


emu, _ = open_target(debug_rom('reclamation'))
with emu:
    play.filled, play.shown = True, set()
    watch_battle_text()
    play(False)
    refusals = sorted(t for t in play.shown if 'order' in t or 'remembers' in t or "won't attack" in t or 'looked over' in t)
    # BLAZE's own name in battle text is checked at the SLOWPOKE WELL (check_max_names.py).
    check('refusal lines were seen, and no battle text calls the nicknamed ace CHARIZARD',
          refusals and not any('CHARIZARD' in t for t in play.shown), refusals)
    group, num = emu.player()[:2]
    state = {k: flagged(k) for k in ('FLAG_LOCKOUT_ACTIVE', 'FLAG_HIDE_RECLAMATION_MAX')}
    check('the battle is won and control is back, in the hideout', emu.in_overworld() and map_name(group, num) == 'TeamRocketBase_B3F', map_name(group, num))
    check('the Lockout is over and MAX gone', state == {'FLAG_LOCKOUT_ACTIVE': False, 'FLAG_HIDE_RECLAMATION_MAX': True}, state)
    story = emu.var(CONST['VAR_RECLAMATION_SCENE']), emu.var(CONST['VAR_KANTO_OPEN'])
    check('the story stands after the Reclamation, with KANTO open', story == (3, 1), story)
    money = emu.r32(emu.r32('gSaveBlock1Ptr') + 0x290) ^ emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20)
    check(f"money: the 3000 left, the 47000 stolen and MAX's prize of {PRIZE}", money == 3000 + 47000 + PRIZE, money)
    team = [NAME[m['species']] for m in emu.party() if m['species']]
    check('the JOHTO team is still the party', team == JOHTO_TEAM, team)
    boxed = [box_species(s) for s in range(10)]
    check('box 1 keeps the three POKeMON from before the Theft', boxed[:3] == ['PIDGEY', 'RATTATA', 'ZUBAT'], boxed[:3])
    check('and the six of the Stolen Party follow them, then an empty slot', set(boxed[3:9]) == STOLEN and boxed[9] == 'NONE', boxed[3:])
    held = bag()
    want = {'ITEM_POTION': 5, 'ITEM_ULTRA_BALL': 10, 'ITEM_ORAN_BERRY': 3, 'ITEM_TM26': 1, 'ITEM_BICYCLE': 1}
    seen = {k: held.get(CONST[k], 0) for k in want}
    check('the bag has what was taken back, and one BICYCLE', seen == want, seen)
    check('nothing went to the item PC (a new game keeps one POTION there) and the scene says nothing of it',
          pc_items() == {CONST['ITEM_POTION']: 1} and emu.var(CONST['VAR_TEMP_5']) == 0, (pc_items(), emu.var(CONST['VAR_TEMP_5'])))

# Issue 112: with the Items pocket full, what does not fit goes to the item PC instead of being lost.
emu, _ = open_target(debug_rom('reclamation'))
with emu:
    play.filled = False
    play(True)
    held, stored = bag(), pc_items()
    check('full Items pocket: the scene still ends with control back', emu.in_overworld() and not emu.r8('sLockFieldControls'))
    check('full Items pocket: the 5 POTIONs join the one in the item PC, none in the bag',
          stored == {CONST['ITEM_POTION']: 6} and CONST['ITEM_POTION'] not in held, (stored, held.get(CONST['ITEM_POTION'])))
    check('full Items pocket: the scene tells the player (VAR_TEMP_5)', emu.var(CONST['VAR_TEMP_5']) == 1, emu.var(CONST['VAR_TEMP_5']))
    seen = {k: held.get(CONST[k], 0) for k in ('ITEM_ULTRA_BALL', 'ITEM_ORAN_BERRY', 'ITEM_TM26')}
    check('full Items pocket: the other pockets came back to the bag', seen == {'ITEM_ULTRA_BALL': 10, 'ITEM_ORAN_BERRY': 3, 'ITEM_TM26': 1}, seen)
raise SystemExit(bool(bad))
