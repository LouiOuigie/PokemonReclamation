"""The additions from the project owner's notes (2026-12-14), played in the emulator.

    tools/reclamation.py build-playtest route40
    tools/reclamation.py py tools/tests/check_notes_additions.py

The Cianwood Seer gives TM29 once; the photographer takes a TENTACOOL for his CHINCHOU once and refuses
anything else; the Goldenrod Game Corner sells LARVITAR for 2,800 coins; the 4F and 5F clerks show their
new stock; HOUNDOUR, MURKROW and LARVITAR turn up where tools/reclamation.py's EXTRA_WILD puts them, and
BELDUM (level 19) in MT. SILVER's first two rooms, LARVITAR (29) in its item rooms. Screenshots
go to .reclamation/shots/notes-*.png. Exits 1 on a failure."""
import struct, sys

import reclamation

ROM = 'roms/pokefirered-debug-playtest.gba'
COINS = 0x294
failed = 0


def constant(header, name):
    for line in reclamation.read(reclamation.game('include', 'constants', header)).splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[:2] == ['#define', name]:
            return int(parts[2], 0)
    raise KeyError(name)


def box_species(emu, at):
    box = emu.read(at, 80)
    pid, ot = struct.unpack('<II', box[:8])
    g = 0x20 + 12 * reclamation.SUBSTRUCT_ORDERS[pid % 24].index('G')
    return (struct.unpack('<I', box[g:g + 4])[0] ^ pid ^ ot) & 0xFFFF


def set_species(emu, species, name):
    """The first party POKeMON becomes this species (and takes its name), holding nothing."""
    box = emu.read('gPlayerParty', 80)
    pid, ot = struct.unpack('<II', box[:8])
    g = 0x20 + 12 * reclamation.SUBSTRUCT_ORDERS[pid % 24].index('G')
    words = [w ^ pid ^ ot for w in struct.unpack('<12I', box[0x20:0x50])]
    words[(g - 0x20) // 4] = species
    checksum = sum(struct.unpack('<24H', struct.pack('<12I', *words))) & 0xFFFF
    base = emu.addr('gPlayerParty')
    emu.raw(f'w32 {base + g:#x} {species ^ pid ^ ot:#x}')
    emu.raw(f'w16 {base + 0x1C:#x} {checksum:#x}')
    for i, c in enumerate((name + '\0' * 10)[:10]):
        emu.raw(f"w8 {base + 8 + i:#x} {ord(c) - ord('A') + 0xBB if c != chr(0) else 0xFF}")


def check(what, ok):
    global failed
    failed += not ok
    print('ok    ' if ok else 'FAILED', what)


def main():
    emu = reclamation.Emu(ROM)
    species = lambda name: constant('species.h', 'SPECIES_' + name)

    def run(*lines):
        for line in lines:
            reclamation.emu_run_line(emu, line)

    def shot(name):
        run(f'shot .reclamation/shots/notes-{name}.png')

    def flag(name):
        return emu.flag(constant('flags.h', name))

    run('frames 300', 'setflag FLAG_CHEAT_REPEL')

    # The Seer
    run('warp CianwoodCity_PokeSeersHouse 2 4', 'frames 60', 'press UP 4 20', 'press A 4 120')
    run('press A 4 120', 'press A 4 120')
    shot('seer-1')
    run('press A 4 220')
    shot('seer-2')
    run('press A 4 220')
    shot('seer-3')
    run('mash B 25 60')
    check('the Seer gives TM29', flag('FLAG_GOT_TM29_FROM_POKE_SEER'))

    # The photographer: not a TENTACOOL, then one, then again
    run('warp CianwoodCity_PhotoStudio 2 4', 'frames 60', 'press UP 4 20')
    before = box_species(emu, 'gPlayerParty')
    talk = ['press A 4 220'] * 7  # up to the YES/NO box
    run(*talk)
    shot('photo-ask')
    run('press A 4 150')
    shot('photo-party')
    run('press A 4 250')
    shot('photo-wrong')
    run('mash B 8 40')
    check('he refuses another POKeMON', box_species(emu, 'gPlayerParty') == before and not flag('FLAG_DID_CHINCHOU_TRADE'))
    set_species(emu, species('TENTACOOL'), 'TENTACOOL')
    run('savestate .reclamation/shots/notes-tentacool.ss')
    run(*talk, 'press A 4 150', 'press A 4 90')
    run('frames 600')
    shot('photo-trade')
    run('frames 2400')
    shot('photo-after')
    run('press A 4 400', 'press B 4 220')
    shot('photo-thanks')
    run('mash B 12 60')
    check('a TENTACOOL becomes a CHINCHOU', box_species(emu, 'gPlayerParty') == species('CHINCHOU')
          and flag('FLAG_DID_CHINCHOU_TRADE'))
    run('press A 4 220')
    shot('photo-again')
    run('mash B 8 40')

    # The stores: the new stock
    run('warp GoldenrodCity_DepartmentStore_4F 3 11', 'frames 60', 'press DOWN 4 20', 'press A 4 120', 'press A 4 120')
    run(*['press DOWN 4 12'] * 10)
    shot('stones')
    run('mash B 8 60')
    run('warp GoldenrodCity_DepartmentStore_5F 3 7', 'frames 60', 'press LEFT 4 20', 'press A 4 120', 'press A 4 120')
    shot('tms-1')
    run(*['press DOWN 4 12'] * 13)
    shot('tms-2')
    run('mash B 8 60')

    # The Game Corner
    key = lambda: emu.r32(emu.r32('gSaveBlock2Ptr') + reclamation.SB2_ENCRYPTION_KEY) & 0xFFFF   # new after each warp
    coins = lambda: emu.r16(emu.r32('gSaveBlock1Ptr') + COINS) ^ key()
    run('setflag FLAG_GOT_COIN_CASE', f"w16 {emu.r32('gSaveBlock1Ptr') + COINS:#x} {3000 ^ key():#x}")
    size = emu.r8('gPlayerPartyCount')
    run('warp GoldenrodCity_GameCorner 8 4', 'frames 60', 'press UP 4 20', 'press A 4 200', 'press A 4 200',
        'press A 4 200', 'frames 60')
    shot('prizes')
    run(*['press DOWN 4 12'] * 3, 'press A 4 120')
    shot('larvitar')
    run('press A 4 60')
    run('mash B 10 60')
    last = emu.addr('gPlayerParty') + reclamation.MON_SIZE * size
    check('LARVITAR level 22 for 2,800 coins', emu.r8('gPlayerPartyCount') == size + 1
          and box_species(emu, last) == species('LARVITAR') and emu.r8(last + reclamation.MON_LEVEL) == 22 and coins() == 200)

    # Wild: step left and back on the same spot with a new random seed each time until one turns up
    run('clearflag FLAG_CHEAT_REPEL', 'savestate .reclamation/shots/notes-base.ss')
    for map_const, (_, want, low, high) in reclamation.EXTRA_WILD.items():
        wild(emu, run, map_const, species(want), want, low, high)
    for map_const in ('MAP_MT_SILVER_1F', 'MAP_MT_SILVER_2F'):
        wild(emu, run, map_const, species('BELDUM'), 'BELDUM', 19, 19)
    wild(emu, run, 'MAP_MT_SILVER_ITEM_ROOMS', species('LARVITAR'), 'LARVITAR', 29, 29)
    emu.close()
    return 1 if failed else 0


def wild_spot(rec):
    """Two neighbouring cells where wild POKeMON appear, as far as possible from anybody."""
    grid = reclamation.Grid.of(rec)
    pri, sec = (reclamation.tileset_attrs(rec.layout[k]) for k in ('primary_tileset', 'secondary_tileset'))
    land = {at for at in grid.free if grid.free[at] and grid.elev[at] == 3 and at not in grid.warps
            and ((pri + (0,) * (640 - len(pri)) + sec)[rec.own(*at) & 0x3FF] >> 24 & 7) == 1}
    people = [(o['x'], o['y']) for o in rec.json['object_events']]
    return max((at for at in land if (at[0] - 1, at[1]) in land),
               key=lambda at: min(abs(at[0] - x) + abs(at[1] - y) for x, y in people))


def wild(emu, run, map_const, want, name, low, high):
    rec = next(r for r in map(reclamation.find_map, ('Route37', 'Route38', 'Route39', 'Route45', 'BurnedTower_1F',
                                             'MtMortar_1F_Inside', 'MtSilver_1F', 'MtSilver_2F', 'MtSilver_ItemRooms')) if r.json['id'] == map_const)
    map_name, spot = rec.name, wild_spot(rec)
    run('loadstate .reclamation/shots/notes-base.ss', f'warp {map_name} {spot[0]} {spot[1]}', 'frames 90', 'savestate .reclamation/shots/notes-wild.ss')
    met = {}
    for seed in range(1, 600):
        run('loadstate .reclamation/shots/notes-wild.ss', f'w32 gRngValue {seed * 0x9E3779B1 & 0xFFFFFFFF:#x}')
        emu.raw(f"w32 {emu.addr('gEnemyParty')} 0")
        for key in ('LEFT', 'RIGHT') * 12:
            run(f'press {key} 8 10')
            if emu.r32('gEnemyParty'):
                break
        if not emu.r32('gEnemyParty'):
            continue
        got = box_species(emu, 'gEnemyParty')
        met[got] = met.get(got, 0) + 1
        if got == want:
            run('frames 400')
            run(f'shot .reclamation/shots/notes-wild-{map_name}.png')
            break
    level = emu.r8(emu.addr('gEnemyParty') + reclamation.MON_LEVEL)
    check(f"{name} on {map_name}, level {level}, after {sum(met.values())} "
          f'encounters', met.get(want, 0) > 0 and low <= level <= high)


sys.exit(main())
