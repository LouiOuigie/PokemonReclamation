"""OAK's Summons at 79 and at 80 species owned (issues 100 and 115).

Run: tools/reclamation.py rebuild-all summons --no-release, then
  tools/reclamation.py py tools/tests/check_summons_count.py
The start: outside the player's house after the rematch's credits, 80 species owned, OAK about to walk up.
1. With 79: OAK says how many and asks for 80, leaves, and gives no Summons; nor does he in his LAB.
   With the 80th caught afterwards, speaking to him in the LAB gives the Summons.
2. With 80 at the house: he leads the player to the LAB and gives the Summons there.
"""
from reclamation import debug_rom, decode_text, defines, emu_run_line, flag_address, map_name, open_target

CONST = defines('include/constants/flags.h', 'include/constants/vars.h')
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'summons-count')


def owned_at() -> int:
    return emu.r32('gSaveBlock2Ptr') + 0x28          # pokedex.owned: one bit a species, in National order


def owned() -> int:
    return sum(bin(b).count('1') for b in emu.read(owned_at(), 52))


def summoned() -> bool:
    addr, bit = flag_address(emu, CONST, 'FLAG_RECEIVED_JOHTO_SUMMONS')
    return bool(emu.r8(addr) >> bit & 1)


def here() -> str:
    return map_name(*emu.player()[:2])


def talk_out(limit: int = 300) -> list[str]:
    """B until no script holds the player; every text that was on screen."""
    texts = []
    for _ in range(limit):
        text = ' '.join(decode_text(emu.read(emu.addr('gStringVar4'), 600)).split())
        if text not in texts:
            texts.append(text)
        if emu.in_overworld() and not emu.r8('sLockFieldControls'):
            break
        run('press B 4 30')
    return texts


def speak_in_lab() -> list[str]:
    run('warp PalletTown_ProfessorOaksLab 6 5', 'frames 60', 'press UP 2 30', 'press UP 2 30', 'press A 4 60')
    return talk_out()


# 1. 79 owned
emu, _ = open_target(debug_rom('summons'))
with emu:
    run('boot')
    assert owned() == 80, owned()
    run(f'w8 {owned_at() + 9:#x} {emu.r8(owned_at() + 9) & 0x7F}')         # un-catch the 80th
    assert owned() == 79, owned()
    run('frames 330')
    texts = talk_out()
    check('79: OAK says "caught 79" and asks for 80 kinds', any('caught 79' in t and '80 kinds' in t for t in texts), texts)
    check('79: no Summons, and the player is left in PALLET TOWN', not summoned() and here() == 'PalletTown', here())
    texts = speak_in_lab()
    check('79: OAK in his LAB gives no Summons either', not summoned() and not any('JOHTO' in t for t in texts[1:]), texts)
    run(f'w8 {owned_at() + 9:#x} {emu.r8(owned_at() + 9) | 0x80}')         # catch the 80th
    texts = speak_in_lab()
    check('79, then the 80th: speaking to OAK in his LAB gives the Summons', summoned() and any('JOHTO' in t for t in texts), texts)

# 2. 80 owned at the house
emu, _ = open_target(debug_rom('summons'))
with emu:
    run('boot', 'frames 330')
    for _ in range(12):                    # his words, the walk to the LAB, his words there
        texts = talk_out()
        if summoned():
            break
        run('frames 200')
    check('80: OAK leads the player to his LAB and gives the Summons', summoned() and here() == 'PalletTown_ProfessorOaksLab', (summoned(), here()))
print(f'{bad} failed')
raise SystemExit(bool(bad))
