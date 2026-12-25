"""The prizes of Hoenn's ELITE FOUR and STEVEN: a POKeMON each, once (2026-12-25).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_hoenn_prizes.py
SIDNEY's comes right after the battle. Everybody else here is beaten already, as in a save from before the prizes:
the prize comes when the player talks to them, and the next talk is about a rematch again. To the party (with a
nickname), to a box when the party is full, and not at all when the boxes are full too: then it waits.
Pictures: .reclamation/shots/prizes/.
"""
import os, struct
from reclamation import ROOT, SUBSTRUCT_ORDERS, decode_text, defines, emu_run_line, in_battle, open_target

CONST = defines('include/constants/flags.h', 'include/constants/opponents.h', 'include/constants/vars.h', 'include/constants/species.h')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'prizes')
MON, PARTY_MON, PLACES = 80, 100, 420
SPOT = {'SIDNEY': ('DarkCave_BlackthornEntrance', 20, 6), 'PHOEBE': ('PokemonTower_7F', 11, 4), 'GLACIA': ('IcePath_1F', 27, 4),
        'DRAKE': ('DragonsDen_B1F', 26, 5), 'STEVEN': ('MtMoon_B2F', 16, 10)}
FLAG = {'SIDNEY': 'FLAG_GOT_ABSOL_FROM_SIDNEY', 'PHOEBE': 'FLAG_GOT_DUSKULL_FROM_PHOEBE', 'GLACIA': 'FLAG_GOT_SPHEAL_FROM_GLACIA',
        'DRAKE': 'FLAG_GOT_TRAPINCH_FROM_DRAKE', 'STEVEN': 'FLAG_GOT_FOSSIL_MON_FROM_STEVEN'}
bad = shots = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'prizes')


def free() -> bool:
    return emu.in_overworld() and not emu.r8('sLockFieldControls')


def got(name: str) -> bool:
    return bool(emu.flag(CONST[FLAG[name]]))


def text() -> str:
    return ' '.join(decode_text(emu.read('gStringVar4', 400)).replace('?', ' ').split())


def put(address: int, data: bytes) -> None:
    for i in range(0, len(data), 4):
        emu.raw(f'w32 {address + i:#x} {int.from_bytes(data[i:i + 4], "little"):#x}')


def boxes() -> int:
    return emu.r32('gPokemonStoragePtr') + 4


def stored() -> list[int]:
    """The species in the boxes."""
    data, found = emu.read(boxes(), MON * PLACES), []
    for i in range(PLACES):
        b = data[MON * i:MON * (i + 1)]
        if b[19] >> 1 & 1:
            pid, otid = struct.unpack('<II', b[:8])
            at = 32 + 12 * SUBSTRUCT_ORDERS[pid % 24].index('G')
            found.append((struct.unpack('<I', b[at:at + 4])[0] ^ pid ^ otid) & 0xFFFF)
    return found


def drop_last() -> None:
    """Make room for one in the party."""
    put(emu.addr('gPlayerParty') + 5 * PARTY_MON, bytes(PARTY_MON))
    emu.raw(f"w8 {emu.addr('gPlayerPartyCount'):#x} 5")


def talk(name: str, answers: dict[str, tuple[str, ...]] = {}) -> str:
    """Talk until the player is free again: B, but for the ANSWERS (words in the text -> the keys, used once)."""
    global shots
    where, x, y = SPOT[name]
    run(f'warp {where} {x} {y}', 'frames 60', 'press UP 2 30', 'press A 4 60')
    return listen(name, dict(answers))


def listen(name: str, answers: dict[str, tuple[str, ...]] = {}) -> str:
    global shots
    said = []
    for _ in range(120):
        if free():
            break
        now = text()
        if now not in said:
            said.append(now)
            run('frames 170')
            shots += 1
            run(f'shot {SHOTS}/{shots:02}-{name.lower()}.png')
        keys = next((k for k in answers if k in now), None)
        run(*(answers.pop(keys) if keys else ('press B 4 40',)))
    return ' / '.join(said)


os.makedirs(SHOTS, exist_ok=True)
emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'setvar VAR_MASTERS_LEAGUE 3')
    party = emu.party()
    check('the player has six POKeMON', len(party) == 6, len(party))

    where, x, y = SPOT['SIDNEY']
    run(f'warp {where} {x} {y}', 'frames 60', 'press UP 2 30')
    for _ in range(60):
        run('press A 4 40')
        if in_battle(emu):
            break
    run('wait battle-menu 4000', 'win 60000')
    for _ in range(60):
        if emu.in_overworld():
            break
        run('press B 4 30')
    said = listen('SIDNEY')
    check('SIDNEY, just beaten: ABSOL to a box, the party being full', got('SIDNEY') and CONST['SPECIES_ABSOL'] in stored() and 'transferred' in said, said)
    check('and he still says who is next', 'TOWER' in said, said)
    count = len(stored())
    said = talk('SIDNEY')
    check('next time he offers a battle, and no second one', 'Another round' in said and len(stored()) == count, said)

    for name in ('PHOEBE', 'GLACIA', 'DRAKE'):
        run(f'setflag TRAINER_ELITE_FOUR_{name}_MASTERS')
    run('setflag TRAINER_CHAMPION_STEVEN_MASTERS')

    before = emu.read(boxes(), MON * PLACES)               # PHOEBE, with no room anywhere
    mon = next(before[MON * i:MON * (i + 1)] for i in range(PLACES) if before[MON * i + 19] >> 1 & 1)
    put(boxes(), mon * PLACES)
    said = talk('PHOEBE')
    check('PHOEBE, no room at all: it says so and nothing is given', 'no more room' in said and not got('PHOEBE') and CONST['SPECIES_DUSKULL'] not in stored() and free(), said)
    put(boxes() + MON * 100, bytes(MON))
    said = talk('PHOEBE')
    check('PHOEBE, one place free in a box: DUSKULL', got('PHOEBE') and stored().count(CONST['SPECIES_DUSKULL']) == 1, said)
    said = talk('PHOEBE')
    check('PHOEBE: then a rematch again', 'Another battle' in said and free(), said)
    put(boxes(), before)

    drop_last()                                            # GLACIA, with room in the party and a nickname
    said = talk('GLACIA', {'give a nickname': ('press A 4 200', 'press A 4 30', 'press START 4 30', 'press A 4 200')})
    last = emu.party()[-1]
    check('GLACIA: SPHEAL at level 30 joins the party', got('GLACIA') and (last['species'], last['level']) == (CONST['SPECIES_SPHEAL'], 30), last)
    check('with the nickname typed in', last['nickname'] == 'A' and free(), last)

    drop_last()
    said = talk('DRAKE')
    last = emu.party()[-1]
    check('DRAKE: TRAPINCH at level 30', got('DRAKE') and (last['species'], last['level'], last['nickname']) == (CONST['SPECIES_TRAPINCH'], 30, 'TRAPINCH') and free(), last)

    said = talk('STEVEN')
    check('STEVEN: B decides nothing', not got('STEVEN') and 'Take your time' in said and free(), said)
    drop_last()
    said = talk('STEVEN', {'Which will it be': ('press DOWN 4 20', 'press A 4 60'), "you'd like ANORITH": ('press A 4 60',)})
    last = emu.party()[-1]
    check('STEVEN: ANORITH at level 30', got('STEVEN') and (last['species'], last['level']) == (CONST['SPECIES_ANORITH'], 30) and free(), (last, said))
    said = talk('STEVEN')
    check('STEVEN: then a rematch again', 'rather battle' in said and free(), said)
    run('clearflag FLAG_GOT_FOSSIL_MON_FROM_STEVEN')
    drop_last()
    said = talk('STEVEN', {'Which will it be': ('press A 4 60',), "you'd like LILEEP": ('press B 4 200', 'press A 4 200', 'press A 4 60')})
    last = emu.party()[-1]
    check('STEVEN: NO asks again; LILEEP at level 30', got('STEVEN') and (last['species'], last['level']) == (CONST['SPECIES_LILEEP'], 30) and free(), (last, said))
    party = emu.party()
    check('nobody else in the party changed', len(party) == 6 and all(m['species'] for m in party), party)
print(f'{bad} failed')
raise SystemExit(bool(bad))
