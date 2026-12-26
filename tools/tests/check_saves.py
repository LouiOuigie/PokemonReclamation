"""In-game saves on both sides of the Theft and of the Reclamation (issue 103).

Run: tools/reclamation.py rebuild-all sendoff reclamation --no-release and tools/reclamation.py build, then
  tools/reclamation.py py tools/tests/check_saves.py
Each story starts in its debug ROM, is saved there with START, SAVE, and goes on in the normal ROM the players
get. A reload is a new emulator given only the cartridge save: CONTINUE from the title. What is compared before
and after: party, all 420 boxed POKeMON, every pocket, the item PC, money, coins, POKeDEX, the stolen goods,
every flag and variable (but the temporary ones), and the place on the map.
  firered:      saves made by the original FireRed (USA) 1.0 (issue 101): one just after the intro, and one of a
                Champion with 80 species whose rematch was won there. Both go on in the normal ROM: OAK has no
                Summons for the second until the ELITE FOUR rematch's Champion is beaten again; then the credits,
                CONTINUE, and he gives it. Needs .reclamation/firered/pokefirered.gba and .sym: commit ce6406d8c built
                as .github/workflows/release.yml does, with `nm` of its .elf. Left out when they are missing.
  theft:        save before OAK's battle, reload, win, the Theft; save in GOLD's room, reload; GOLD is waiting downstairs.
  reclamation:  save before MAX's battle, reload, win, all is returned; save, reload; save and reload again.
Opponents' HP is held at 1 and the player's team is kept healthy, as the normal ROM has no cheats. The two run
side by side.
"""
import os
import struct
import subprocess
import sys
from reclamation import ROOT, STATE_DIR, Emu, debug_rom, defines, emu_run_line, in_battle, map_name

CONST = defines('include/constants/items.h', 'include/constants/flags.h', 'include/constants/vars.h')
ITEM = {v: k[5:] for k, v in CONST.items() if k.startswith('ITEM_') and v is not None}
FIRERED = os.path.join(STATE_DIR, 'firered', 'pokefirered.gba')
NORMAL = os.path.join(ROOT, 'game', 'pokefirered.gba')
START_MENU_SAVE = 4
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', f'{STORY}: {what}', '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, f'saves-{STORY}')


def free() -> bool:
    return emu.in_overworld() and not emu.r8('sLockFieldControls') and not emu.r8('gQuestLogState')


def pockets() -> list[dict[str, int]]:
    key, out = emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF, []
    for n in range(5):
        slots, size = emu.r32(emu.addr('gBagPockets') + 8 * n), emu.r8(emu.addr('gBagPockets') + 8 * n + 4)
        out.append({ITEM[i]: c ^ key for i, c in struct.iter_unpack('<HH', emu.read(slots, 4 * size)) if i})
    return out


def stored() -> int:
    b = emu.read(emu.r32('gPokemonStoragePtr') + 4, 80 * 420)
    return sum(b[80 * i + 19] >> 1 & 1 for i in range(420))


def snapshot() -> dict[str, object]:
    sb1, sb2 = emu.r32('gSaveBlock1Ptr'), emu.r32('gSaveBlock2Ptr')
    key = emu.r32(sb2 + 0xF20)
    count = emu.r8('gPlayerPartyCount')
    snap: dict[str, object] = {
        'party': (count, emu.read('gPlayerParty', 100 * count) if count else b''),
        'boxes': emu.read(emu.r32('gPokemonStoragePtr') + 4, 80 * 420 + 14 * 9),
        'bag': pockets(), 'item PC': emu.read(sb1 + 0x298, 4 * 30),
        'money': emu.r32(sb1 + 0x290) ^ key, 'coins': emu.r16(sb1 + 0x294) ^ key & 0xFFFF,
        'POKeDEX': emu.read(sb2 + 0x28, 104), 'stolen goods': emu.read(sb2 + 0xB20, 662), 'clock shift': emu.read(sb2 + 0x98, 8), 'stolen bag': emu.read(sb1 + 0x348C, 392),
        'trainer flags past 768': emu.read(sb1 + 0x3A94, 64), 'place': emu.player()}
    flags, values = emu.read(sb1 + 0xEE0, 0x120), struct.unpack('<256H', emu.read(sb1 + 0x1000, 512))
    snap['flags'] = {i for i in range(0x20, 0x900) if flags[i // 8] >> i % 8 & 1}      # the first 32 are temporary
    snap['variables'] = {0x4000 + i: v for i, v in enumerate(values) if i >= 0x10}     # and the first 16
    return snap


def differences(a: dict[str, object], b: dict[str, object]) -> list[str]:
    out = []
    for k in a:
        if a[k] == b[k]:
            continue
        if k == 'flags':
            out.append('flags ' + ' '.join(hex(i) for i in sorted(a[k] ^ b[k])))
        elif k == 'variables':
            out.append('variables ' + ' '.join(f'{i:#x}:{a[k][i]}->{b[k][i]}' for i in a[k] if a[k][i] != b[k][i]))
        else:
            out.append(k if isinstance(a[k], (bytes, tuple)) else f'{k}: {a[k]} -> {b[k]}')
    return out


def save_and_reload(what: str) -> None:
    """START, SAVE; then a new emulator with nothing but the cartridge save, and CONTINUE."""
    global emu
    emu.raw(f'w8 {emu.r32("gSaveBlock2Ptr") + 0x9A:#x} 13')      # OPTION's TIME, moved by 13 hours
    counter = emu.r32('gSaveCounter')
    run('press START 4 40')
    for _ in range(12):
        if emu.r8(emu.addr('sStartMenuOrder') + emu.r8('sStartMenuCursorPos')) == START_MENU_SAVE:
            break
        run('press DOWN 4 10')
    for _ in range(40):
        run('press A 4 40')
        if emu.r32('gSaveCounter') != counter and free():
            break
    check(f'{what}: the game saves', emu.r32('gSaveCounter') != counter and free())
    before = snapshot()
    sav = os.path.join(STATE_DIR, f'check-saves-{STORY}.sav')
    emu.raw(f'savedata {sav}')
    emu.close()
    emu = Emu(NORMAL, sav)
    run('boot')
    for _ in range(100):                                       # "Previously on your quest..."
        if free():
            break
        run('press B 4 20')
    run('frames 60')
    lost = differences(before, snapshot())
    check(f'{what}: everything is there after the reload', free() and not lost, lost)
    x = emu.player()
    for way in ('DOWN', 'LEFT', 'RIGHT', 'UP'):
        run(f'press {way} 20 20')
        if emu.player() != x:
            break
    check(f'{what}: and the player can walk on', emu.player() != x, emu.player())


def fight() -> None:
    """A through a battle that is about to start, to its end."""
    for _ in range(80):
        if in_battle(emu):
            break
        run('press A 4 40')
    assert in_battle(emu), 'no battle'
    mons = emu.addr('gBattleMons')
    for _ in range(900):
        if emu.in_overworld():
            return
        if not in_battle(emu):                                 # the party screen: "Will you switch?" was answered YES
            run('press B 4 30')
            continue
        if emu.r16(mons + 0x58 + 0x28) > 1:
            run(f'w16 {mons + 0x58 + 0x28:#x} 1')
        if emu.r16(mons + 0x28):
            run(f'w16 {mons + 0x28:#x} {emu.r16(mons + 0x2C)}', f'w32 {mons + 0x4C:#x} 0')
        run('press A 4 16')
    run(f'shot {STATE_DIR}/shots/check-saves-{STORY}.png')
    raise SystemExit('the battle did not end; picture in .reclamation/shots/')


def talk_out(until: str) -> None:
    for _ in range(500):
        if free() and map_name(*emu.player()[:2]) == until:
            run('frames 60')
            if free():
                return
        run('press B 4 30')
    run(f'shot {STATE_DIR}/shots/check-saves-{STORY}.png')
    raise SystemExit(f'still busy in {map_name(*emu.player()[:2])}; wanted control in {until}; picture in .reclamation/shots/')


def give(pocket: int, item: str, count: int) -> None:
    slots, key = emu.r32(emu.addr('gBagPockets') + 8 * pocket), emu.r32(emu.r32('gSaveBlock2Ptr') + 0xF20) & 0xFFFF
    slot = next(n for n in range(40) if not emu.r16(slots + 4 * n))
    run(f'w16 {slots + 4 * slot:#x} {CONST[item]}', f'w16 {slots + 4 * slot + 2:#x} {count ^ key}')


def flagged(name: str) -> bool:
    n = CONST[name]
    return bool(emu.r8(emu.r32('gSaveBlock1Ptr') + 0xEE0 + n // 8) >> n % 8 & 1)


def theft() -> None:
    for pocket, item, count in ((4, 'ITEM_ORAN_BERRY', 3), (3, 'ITEM_TM26', 1), (1, 'ITEM_SUPER_ROD', 1)):
        give(pocket, item, count)
    kept = pockets()[1]
    save_and_reload('before the Theft')
    run('warp VermilionCity 24 30', 'frames 40', 'press RIGHT 2 30')
    fight()
    talk_out('NewBarkTown_GoldsHouse_2F')
    save_and_reload('after the Theft')
    bag = pockets()
    seen = (emu.r8('gPlayerPartyCount'), bag[0], bag[2], bag[3], bag[4], bag[1] == kept, flagged('FLAG_LOCKOUT_ACTIVE'), emu.r8(emu.r32('gSaveBlock2Ptr') + 0xB20 + 661))
    check('after the Theft: still no team, Key Items only, the Lockout on and one BOX sealed', seen == (0, {}, {}, {}, {}, True, True, 1), seen)
    run('warp NewBarkTown_GoldsHouse_1F 10 2', 'frames 60')
    talk_out('NewBarkTown_GoldsHouse_1F')
    scene = emu.r16(emu.r32('gSaveBlock1Ptr') + 0x1000 + 2 * (CONST['VAR_CASTAWAY_SCENE'] - 0x4000))
    check('after the Theft: GOLD is met downstairs after the reload', scene == 4, scene)


def reclamation() -> None:
    team, boxed = emu.r8('gPlayerPartyCount'), stored()
    save_and_reload('before the Reclamation')
    run('warp TeamRocketBase_B3F 10 10', 'frames 60', 'walk up 2')
    fight()
    talk_out('TeamRocketBase_B3F')
    for what in ('after the Reclamation', 'saved a second time'):
        save_and_reload(what)
        bag = pockets()
        held = {i: sum(p.get(ITEM[CONST['ITEM_' + i]], 0) for p in bag) for i in ('POTION', 'ULTRA_BALL', 'ORAN_BERRY', 'TM26', 'BICYCLE')}   # TM26 has two names
        seen = (held, emu.r8('gPlayerPartyCount'), stored(), flagged('FLAG_LOCKOUT_ACTIVE'))
        check(f'{what}: each item and each of the six came back once, the Lockout over',
              seen == ({'POTION': 5, 'ULTRA_BALL': 10, 'ORAN_BERRY': 3, 'TM26': 1, 'BICYCLE': 1}, team, boxed + 6, False), seen)


def firered() -> None:
    global emu
    save_and_reload('a new FireRed game')
    emu.close()

    # The debug `summons` start is such a Champion: his team, boxes, POKeDEX, bag and story, as numbers, are put into
    # an original game, which then saves them itself. Only flags FireRed has are copied (0x2E5 and up are ours).
    donor = Emu(debug_rom('summons'))
    emu = donor
    run('boot')
    sb1, sb2 = emu.r32('gSaveBlock1Ptr'), emu.r32('gSaveBlock2Ptr')
    team, boxes, dex = emu.read('gPlayerParty', 600), emu.read(emu.r32('gPokemonStoragePtr') + 4, 80 * 420), emu.read(sb2 + 0x18, 0x78)
    seen = emu.read(sb1 + 0x5F8, 52), emu.read(sb1 + 0x3A18, 52)
    flags = emu.read(sb1 + 0xEE0, 0x120)
    values = emu.read(sb1 + 0x1000, 512)
    emu.close()
    emu = Emu(FIRERED)
    run('boot')
    sb1, sb2 = emu.r32('gSaveBlock1Ptr'), emu.r32('gSaveBlock2Ptr')

    def put(a: int, b: bytes) -> None:
        for i in range(0, len(b), 4):
            emu.raw(f'w32 {a + i:#x} {int.from_bytes(b[i:i + 4], "little"):#x}')
    put(emu.addr('gPlayerParty'), team)
    run('w8 gPlayerPartyCount 6')
    put(emu.r32('gPokemonStoragePtr') + 4, boxes)
    put(sb2 + 0x18, dex)
    put(sb1 + 0x5F8, seen[0])
    put(sb1 + 0x3A18, seen[1])
    for n in (*range(0x20, 0x2E5), *range(0x800, 0x900)):
        if flags[n // 8] >> n % 8 & 1:
            a = sb1 + 0xEE0 + n // 8
            emu.raw(f'w8 {a:#x} {emu.r8(a) | 1 << n % 8}')
    for i in range(0x10, 256):                                 # every variable FireRed names
        if values[2 * i:2 * i + 2] != bytes(2):
            run(f'w16 {sb1 + 0x1000 + 2 * i:#x} {int.from_bytes(values[2 * i:2 * i + 2], "little")}')
    run(f"w16 {sb1 + 0x1000 + 2 * (CONST['VAR_MAP_SCENE_PALLET_TOWN_OAK'] - 0x4000):#x} 3")
    run('warp PalletTown_ProfessorOaksLab 6 5', 'frames 60')
    save_and_reload('a FireRed Champion')
    check('a FireRed Champion: 80 species are owned', sum(bin(b).count('1') for b in emu.read(emu.r32('gSaveBlock2Ptr') + 0x28, 52)) == 80)
    run('warp PalletTown_ProfessorOaksLab 6 5', 'frames 60', 'press UP 2 30', 'press A 4 60')
    talk_out('PalletTown_ProfessorOaksLab')
    check('a FireRed Champion: OAK has no Summons yet', not flagged('FLAG_RECEIVED_JOHTO_SUMMONS'))
    run('warp PokemonLeague_ChampionsRoom 6 19', 'frames 60')
    fight()
    for i in range(6000):                                      # the Hall of Fame, the credits, the title, CONTINUE
        if i > 200 and emu.in_overworld() and map_name(*emu.player()[:2]) == 'PalletTown' and not emu.r8('gQuestLogState'):
            break
        run('press A 4 40' if i % 3 else 'press START 4 40')
    check('a FireRed Champion: the rematch won again, he stands outside his house', map_name(*emu.player()[:2]) == 'PalletTown', map_name(*emu.player()[:2]))
    talk_out('PalletTown_ProfessorOaksLab')
    check('a FireRed Champion: OAK gives the Summons', flagged('FLAG_RECEIVED_JOHTO_SUMMONS'))
    save_and_reload('a FireRed Champion, summoned')


if len(sys.argv) > 1:
    STORY = sys.argv[1]
    emu = Emu(FIRERED if STORY == 'firered' else debug_rom({'theft': 'sendoff', 'reclamation': 'reclamation'}[STORY]))
    try:
        run('boot')
        {'theft': theft, 'reclamation': reclamation, 'firered': firered}[STORY]()
    finally:
        emu.close()
    raise SystemExit(bool(bad))
stories = [subprocess.Popen(['uv', 'run', '--quiet', 'tools/reclamation.py', 'py', 'tools/tests/check_saves.py', s], cwd=ROOT)
           for s in ('theft', 'reclamation', 'firered') if s != 'firered' or os.path.exists(FIRERED)]
raise SystemExit(any([s.wait() for s in stories]))
