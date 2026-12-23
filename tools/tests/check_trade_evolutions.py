"""The evolutions that need a trade in other games, and EEVEE's by day and by night, played in the emulator through the real menus.

    tools/reclamation.py build-playtest route37
    tools/reclamation.py py tools/tests/check_trade_evolutions.py

For each one, the party's first POKeMON is made that species in memory and the item put in the bag;
then the item is used on it from the bag and the party read back. KADABRA, MACHOKE, GRAVELER and
HAUNTER are at level 41 and get a RARE CANDY (they evolve at 42); one at 40 must stay as it is. The
item must be used up, and a POKeMON it does nothing for must not take it.
EEVEE gets a RARE CANDY with its friendship and the clock set (src/clock.c). Exits 1 on a failure."""
import json, os, shutil, struct, subprocess, sys

import reclamation

ROM = 'roms/pokefirered-debug-playtest.gba'
SESSION = 'trade-evolutions'
CASES = [  # item, species, level, expected species afterwards
    ('RARE_CANDY', 'KADABRA', 41, 'ALAKAZAM'), ('RARE_CANDY', 'MACHOKE', 41, 'MACHAMP'),
    ('RARE_CANDY', 'GRAVELER', 41, 'GOLEM'), ('RARE_CANDY', 'HAUNTER', 41, 'GENGAR'),
    ('RARE_CANDY', 'KADABRA', 40, 'KADABRA'),
    ('METAL_COAT', 'ONIX', 30, 'STEELIX'), ('METAL_COAT', 'SCYTHER', 30, 'SCIZOR'),
    ('KINGS_ROCK', 'POLIWHIRL', 30, 'POLITOED'), ('KINGS_ROCK', 'SLOWPOKE', 30, 'SLOWKING'),
    ('DRAGON_SCALE', 'SEADRA', 40, 'KINGDRA'), ('UP_GRADE', 'PORYGON', 30, 'PORYGON2'),
    ('DEEP_SEA_TOOTH', 'CLAMPERL', 30, 'HUNTAIL'), ('DEEP_SEA_SCALE', 'CLAMPERL', 30, 'GOREBYSS'),
    ('METAL_COAT', 'PIDGEOTTO', 30, 'PIDGEOTTO'),
    # EEVEE: friendship, hour. The day is 4:00 to 20:00.
    ('RARE_CANDY', 'EEVEE', 30, 'ESPEON', 230, 4), ('RARE_CANDY', 'EEVEE', 30, 'ESPEON', 230, 19),
    ('RARE_CANDY', 'EEVEE', 30, 'UMBREON', 230, 20), ('RARE_CANDY', 'EEVEE', 30, 'UMBREON', 230, 3),
    ('RARE_CANDY', 'EEVEE', 30, 'EEVEE', 200, 12), ('RARE_CANDY', 'EEVEE', 30, 'EEVEE', 200, 23),
]
QUANTITY = 5


def constant(header, name):
    for line in reclamation.read(reclamation.game('include', 'constants', header)).splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[:2] == ['#define', name]:
            return int(parts[2], 0)
    raise KeyError(name)


def growth(box):
    """(the personality/OT key, the offset of the growth data in a 80-byte BoxPokemon)"""
    pid, ot = struct.unpack('<II', box[:8])
    return pid ^ ot, 0x20 + 12 * reclamation.SUBSTRUCT_ORDERS[pid % 24].index('G')


def first_species(emu):
    box = emu.read('gPlayerParty', 80)
    key, at = growth(box)
    return (struct.unpack('<I', box[at:at + 4])[0] ^ key) & 0xFFFF


def bag_slot(emu):
    key = emu.r32(emu.r32('gSaveBlock2Ptr') + reclamation.SB2_ENCRYPTION_KEY) & 0xFFFF
    return emu.r32('gBagPockets'), key


def set_clock(emu, hour):
    """No play time yet is 10:00; the rest is the shift OPTION's TIME keeps."""
    sb2 = emu.r32('gSaveBlock2Ptr')
    emu.raw(f'w32 {sb2 + 0xE:#x} 0')
    emu.raw(f'w8 {sb2 + 0x9A:#x} {(hour - 10) % 24}')


def set_up(emu, item, species, level, friendship=None):
    box = emu.read('gPlayerParty', 80)
    key, at = growth(box)
    data = list(struct.unpack('<12I', box[0x20:0x50]))
    word = data[(at - 0x20) // 4] ^ key
    data[(at - 0x20) // 4] = species ^ key          # no held item
    if friendship is not None:
        i = (at - 0x20) // 4 + 2
        data[i] = (data[i] ^ key) & ~0xFF00 | friendship << 8
        data[i] ^= key
        emu.raw(f"w32 {emu.addr('gPlayerParty') + at + 8:#x} {data[i]:#x}")
    plain = b''.join(struct.pack('<I', w ^ key) for w in data)
    checksum = sum(struct.unpack('<24H', plain)) & 0xFFFF
    base = emu.addr('gPlayerParty')
    emu.raw(f'w32 {base + at:#x} {species ^ key:#x}')
    emu.raw(f'w16 {base + 0x1C:#x} {checksum:#x}')
    emu.raw(f'w8 {base + 0x54:#x} {level}')
    slot, qkey = bag_slot(emu)
    emu.raw(f'w16 {slot:#x} {item}')
    emu.raw(f'w16 {slot + 2:#x} {QUANTITY ^ qkey:#x}')


def main():
    folder = reclamation.session_dir(SESSION)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    json.dump({'rom': ROM}, open(os.path.join(folder, 'session.json'), 'w'))
    state = os.path.join(folder, 'state.ss')
    failed = 0
    for item, species, level, expected, *clock in CASES:
        emu = reclamation.Emu(ROM)
        emu.raw('frames 300')
        set_up(emu, constant('items.h', 'ITEM_' + item), constant('species.h', 'SPECIES_' + species), level, *clock[:1])
        if clock:
            set_clock(emu, clock[1])
        emu.raw(f'savestate {state}')
        emu.close()
        out = subprocess.run([sys.executable, reclamation.__file__, 'py', 'tools/play.py', SESSION, f'use {item} 1',
                              'frames 60', 'shot'],
                             capture_output=True, text=True).stdout
        emu, _ = reclamation.open_target(SESSION)
        got = first_species(emu)
        slot, qkey = bag_slot(emu)
        left = emu.r16(slot + 2) ^ qkey
        emu.close()
        used = expected != species or item == 'RARE_CANDY'
        ok = got == constant('species.h', 'SPECIES_' + expected) and left == QUANTITY - used
        failed += not ok
        print(f"{'ok    ' if ok else 'FAILED'} {species} {level} + {item} {clock or ''}: species {got}, {left} of {QUANTITY} left")
        if not ok:
            print(out)
    shutil.rmtree(folder, ignore_errors=True)
    return 1 if failed else 0


sys.exit(main())
