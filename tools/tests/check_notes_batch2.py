"""The second batch from the project owner's notes (2026-12-14), played in the emulator.

    tools/reclamation.py build-playtest route34
    tools/reclamation.py py tools/tests/check_notes_batch2.py

Kyle (Violet) takes a BELLSPROUT for a PHANPY, Mike (Goldenrod 5F) an ABRA for a MAKUHITA, Tim (Olivine)
a KRABBY for an ELEKID; the Goldenrod rater says Gen 3's seven lines; the Ruins of Alph scientist counts
the UNOWN letters caught and gives a BELDUM for all 26; the VS SEEKER works in Sprout Tower but not in a
Gym. Screenshots go to .reclamation/shots/batch2-*.png. Exits 1 on a failure."""
import struct, sys

import reclamation

ROM = 'roms/pokefirered-debug-playtest.gba'
SB1_REMATCH_STEPS = 0x638
failed = 0


def constant(header, name):
    for line in reclamation.read(reclamation.game('include', 'constants', header)).splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[:2] == ['#define', name]:
            return int(parts[2], 0)
    raise KeyError(name)


def growth(emu, at):
    """The decrypted growth words of the POKeMON at `at`, and what's needed to write them back."""
    box = emu.read(at, 80)
    pid, ot = struct.unpack('<II', box[:8])
    g = 0x20 + 12 * reclamation.SUBSTRUCT_ORDERS[pid % 24].index('G')
    words = [w ^ pid ^ ot for w in struct.unpack('<12I', box[0x20:0x50])]
    return pid, ot, g, words


def box_species(emu, at):
    _, _, g, words = growth(emu, at)
    return words[(g - 0x20) // 4] & 0xFFFF


def set_growth(emu, word, value, mask):
    """Writes `value` into growth word `word` (0 species/item, 2 pp bonuses/friendship) of the lead POKeMON."""
    pid, ot, g, words = growth(emu, 'gPlayerParty')
    i = (g - 0x20) // 4 + word
    words[i] = words[i] & ~mask | value
    checksum = sum(struct.unpack('<24H', struct.pack('<12I', *words))) & 0xFFFF
    base = emu.addr('gPlayerParty')
    emu.raw(f'w32 {base + 0x20 + 4 * i:#x} {words[i] ^ pid ^ ot:#x}')
    emu.raw(f'w16 {base + 0x1C:#x} {checksum:#x}')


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
        run(f'shot .reclamation/shots/batch2-{name}.png')

    def flag(name):
        return emu.flag(constant('flags.h', name))

    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'savestate .reclamation/shots/batch2-start.ss')

    # The three trades: the lead POKeMON becomes the one asked for, then talk and say yes
    for name, (where, x, y, face), give, get, done in (
            ('kyle', ('VioletCity_KylesHouse', 6, 5, 'RIGHT'), 'BELLSPROUT', 'PHANPY', 'FLAG_DID_TRUNKS_TRADE'),
            ('mike', ('GoldenrodCity_DepartmentStore_5F', 8, 6, 'UP'), 'ABRA', 'MAKUHITA', 'FLAG_DID_MUSCLE_TRADE'),
            ('tim', ('OlivineCity_TimsHouse', 3, 3, 'LEFT'), 'KRABBY', 'ELEKID', 'FLAG_DID_VOLTY_TRADE')):
        for seed in range(1, 9):   # Kyle wanders: try again with another seed (and one more A) if he walked off
            run('loadstate .reclamation/shots/batch2-start.ss')
            set_growth(emu, 0, species(give), 0xFFFF)
            run(f'warp {where} {x} {y}', f'w32 gRngValue {seed * 0x9E3779B1 & 0xFFFFFFFF:#x}', 'frames 20',
                f'press {face} 4 10', 'frames 40', 'press A 4 150', 'press A 4 150', *['press A 4 150'] * ((seed - 1) % 4))
            shot(f'{name}-ask')
            run('press A 4 150', 'press A 4 90', 'frames 3000')
            shot(f'{name}-trade')
            run('press A 4 400', 'press B 4 220')
            shot(f'{name}-thanks')
            run('mash B 12 60')
            if flag(done):
                break
        check(f'{name}: a {give} becomes a {get}', box_species(emu, 'gPlayerParty') == species(get) and flag(done))

    # The rater's seven lines, from friendship 0 to 255
    run('loadstate .reclamation/shots/batch2-start.ss')
    for i, value in enumerate((0, 1, 50, 100, 150, 200, 255)):
        set_growth(emu, 2, value << 8, 0xFF00)
        run('warp GoldenrodCity_HappinessRatersHouse 3 5', 'frames 30', 'press UP 4 10', 'frames 40', 'press A 4 120',
            'press A 4 120', 'press A 4 120', 'press A 4 150')
        run('press A 4 150', 'frames 200')
        shot(f'rater-{i}')
        run('mash B 10 40')

    # The Unown prize: 25 letters, then 26
    run('loadstate .reclamation/shots/batch2-start.ss', 'setvar VAR_UNOWN_CAUGHT_A_TO_P 0xFFFF',
        'setvar VAR_UNOWN_CAUGHT_Q_TO_Z 0x1FF', 'warp RuinsOfAlph_ResearchCenter 12 9', 'frames 30',
        'press UP 4 10', 'frames 40', 'press A 4 150', 'press A 4 150', 'press A 4 150')
    shot('unown-25')
    run('mash B 8 40', 'setvar VAR_UNOWN_CAUGHT_Q_TO_Z 0x3FF')
    size = emu.r8('gPlayerPartyCount')
    run('press A 4 150', 'press A 4 150', 'press A 4 150', 'press A 4 150', 'frames 200')
    shot('unown-26')
    run('mash B 12 60')
    last = emu.addr('gPlayerParty') + reclamation.MON_SIZE * size
    check('all 26 UNOWN give a BELDUM, level 20', emu.r8('gPlayerPartyCount') == size + 1
          and box_species(emu, last) == species('BELDUM') and emu.r8(last + reclamation.MON_LEVEL) == 20
          and flag('FLAG_GOT_UNOWN_PRIZE'))

    # The VS SEEKER (from the aide in Goldenrod), charged, in Sprout Tower and in Whitney's Gym
    run('loadstate .reclamation/shots/batch2-start.ss', 'warp GoldenrodCity 15 31', 'frames 60', 'walk up 1', 'frames 90',
        'walk up 3', 'walk left 1', 'press UP', 'press A 4 40', 'mash A 18 40', 'mash B 30 50')
    check('the aide gives the VS SEEKER', flag('FLAG_GOT_VS_SEEKER'))
    run('savestate .reclamation/shots/batch2-vs.ss')
    rematches = lambda: emu.read(emu.r32('gSaveBlock1Ptr') + SB1_REMATCH_STEPS + 2, 16)
    for name, where, beaten, want in (('sprout-tower', 'VioletCity_SproutTower_1F 3 8', 'TRAINER_SAGE_CHOW', True),
                                      ('gym', 'GoldenrodCity_Gym 9 10', 'TRAINER_LASS_BRIDGET', False)):
        for seed in range(1, 8):   # a trainer says yes 7 times in 10: try other seeds
            run('loadstate .reclamation/shots/batch2-vs.ss', f'setflag {beaten}', f'warp {where}', 'frames 60',
                f"w8 {emu.r32('gSaveBlock1Ptr') + SB1_REMATCH_STEPS:#x} 100",
                'press START 4 40', 'press DOWN 4 20', 'press DOWN 4 20', 'press A 4 120', 'press RIGHT 4 60')
            shot(f'vs-{name}-bag')
            run(f'w32 gRngValue {seed * 0x9E3779B1 & 0xFFFFFFFF:#x}', 'press A 4 40', 'press A 4 150',
                'frames 200')   # the VS SEEKER is the only key item
            shot(f'vs-{name}')
            if any(rematches()) or not want:
                break
        check(f"VS SEEKER {'finds a rematch' if want else 'is refused'} in {name}", any(rematches()) == want)
    emu.close()
    return 1 if failed else 0


sys.exit(main())
