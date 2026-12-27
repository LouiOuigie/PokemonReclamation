"""The Theft, from the Send-off start: what is taken and what is kept (issue 86), and the sailor (issue 60).

Run: tools/reclamation.py rebuild-all sendoff --no-release, then
  tools/reclamation.py py tools/tests/check_theft.py
The start: VERMILION's pier, OAK waiting; six POKeMON; 5 POTIONs, 10 ULTRA BALLs, the BICYCLE and 50000 of
money (src/new_game.c). The check adds 3 ORAN BERRYs, TM26 and the GOOD and SUPER RODs.
1. The sailor says OAK holds the ticket, and not "The ship set sail."
2. OAK is beaten, the Theft plays, and the player wakes up in GOLD's room with: no POKeMON; the Items, POKe BALLS,
   BERRIES and TM/HM pockets empty; every Key Item kept, the rods among them; 3000 of money; the Lockout on.
   The Stolen Party is the six from before.
"""
import struct
from reclamation import debug_rom, decode_text, defines, emu_run_line, flag_address, in_battle, map_name, open_target

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/songs.h')
ITEM = {v: k[5:] for k, v in CONST.items() if k.startswith('ITEM_') and v is not None}
POCKETS = ['Items', 'Key Items', 'Poke Balls', 'TM/HM', 'Berries']
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'theft')


def key() -> int:
    return emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20)


def pockets() -> list[dict[str, int]]:
    """For each of the bag's five pockets: item name -> how many."""
    out = []
    for pocket in range(5):
        slots, size = emu.r32(emu.addr('gBagPockets') + 8 * pocket), emu.r8(emu.addr('gBagPockets') + 8 * pocket + 4)
        out.append({ITEM[i]: c ^ key() & 0xFFFF for i, c in struct.iter_unpack('<HH', emu.read(slots, 4 * size)) if i})
    return out


def give(pocket: int, item: str, count: int) -> None:
    """Put COUNT of ITEM in the pocket's first empty slot."""
    slots = emu.r32(emu.addr('gBagPockets') + 8 * pocket)
    slot = next(n for n in range(emu.r8(emu.addr('gBagPockets') + 8 * pocket + 4)) if not emu.r16(slots + 4 * n))
    run(f'w16 {slots + 4 * slot:#x} {CONST[item]}', f'w16 {slots + 4 * slot + 2:#x} {count ^ key() & 0xFFFF}')


def money() -> int:
    return emu.r32(emu.r32('gSaveBlock1Ptr') + 0x290) ^ key()


def flagged(name: str) -> bool:
    addr, bit = flag_address(emu, CONST, name)
    return bool(emu.r8(addr) >> bit & 1)


def said() -> str:
    """The text of the message box on screen (the game expands it into gStringVar4)."""
    return ' '.join(decode_text(emu.read(emu.addr('gStringVar4'), 400)).split())


def here() -> str:
    return map_name(*emu.player()[:2])


emu, _ = open_target(debug_rom('sendoff'))
with emu:
    run('boot', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    give(4, 'ITEM_ORAN_BERRY', 3)
    give(3, 'ITEM_TM26', 1)
    give(1, 'ITEM_GOOD_ROD', 1)
    give(1, 'ITEM_SUPER_ROD', 1)
    before, team = pockets(), [m['species'] for m in emu.party()]
    assert before[0] == {'POTION': 5} and before[2] == {'ULTRA_BALL': 10} and money() == 50000 and len(team) == 6, (before, money(), team)

    # 1. The sailor at (24,33)
    run('warp VermilionCity 24 32', 'frames 40', 'press DOWN 2 30', 'press A 4 90')
    text = said()
    check('the sailor says PROF. OAK is holding the ticket', 'PROF. OAK is holding your ticket' in text, text)
    for _ in range(40):
        if not emu.r8('sLockFieldControls'):
            break
        run('press B 4 30')
        assert 'set sail' not in said() and 'S.S. ANNE' not in said(), said()
    check('and nothing more: control is back, still on the pier', not emu.r8('sLockFieldControls') and here() == 'VermilionCity', here())

    # 2. OAK at (25,30), the battle, the Theft
    run('warp VermilionCity 24 30', 'frames 40', 'press RIGHT 2 30', 'press A 4 60')
    for _ in range(80):
        if in_battle(emu):
            break
        run('press A 4 30')
    assert in_battle(emu), 'no battle with OAK'
    run('win 60000')
    music = []                                                 # in the cabin
    for _ in range(400):
        if here() == 'NewBarkTown_GoldsHouse_2F':
            break
        if here() == 'TheftShip_Cabin' and emu.in_overworld():
            music.append(emu.r16('sCurrentMapMusic'))
        run('press B 4 30')
    check('the cabin is silent until TEAM ROCKET comes in', music[0] in (0, 0xFFFF) and CONST['MUS_ENCOUNTER_ROCKET'] in music, music)
    run('frames 120')
    check("the Theft is over and the player is in GOLD's room", here() == 'NewBarkTown_GoldsHouse_2F', here())
    after = pockets()
    check('no POKeMON are left in the party', emu.r8('gPlayerPartyCount') == 0 and not [m for m in emu.party(count=6) if m['species']], emu.r8('gPlayerPartyCount'))
    for n in (0, 2, 3, 4):
        check(f'the {POCKETS[n]} pocket is empty', not after[n], after[n])
    check('every Key Item is kept, the BICYCLE and both rods among them', after[1] == before[1] and {'BICYCLE', 'GOOD_ROD', 'SUPER_ROD'} <= set(after[1]), after[1])
    check('3000 of money is left', money() == 3000, money())
    check('the Lockout is on', flagged('FLAG_LOCKOUT_ACTIVE'))
    stolen = emu.r32('gSaveBlock2Ptr') + 0xB20
    # struct StolenGoods: six BoxPokemon (480 bytes), 58 TM/HM ids and counts, then money, partyCount, sealedBoxCount
    held = emu.r32(stolen + 656), emu.r8(stolen + 660), emu.r8(stolen + 661)
    # 50000 and OAK's prize of 7500, less the 3000 left. One sealed BOX of fourteen: the PC still has open ones.
    check('held for the Reclamation: 54500 of money, six POKeMON, and one sealed BOX for the three stored', held == (54500, 6, 1), held)
print(f'{bad} failed')
raise SystemExit(bool(bad))
