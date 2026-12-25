"""Who tells the player that Hoenn's ELITE FOUR are here (#130).

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_hoenn_hints.py
ROXANNE says it as soon as she is beaten, and again when asked while SIDNEY is still to beat. LANCE, at the Indigo
Plateau, says where each one still to beat is, after his other news; he stays until all four are beaten.
Pictures: .reclamation/shots/hints/.
"""
import os
from reclamation import ROOT, decode_text, defines, emu_run_line, flag_address, in_battle, open_target

CONST = defines('include/constants/flags.h', 'include/constants/opponents.h', 'include/constants/vars.h')
SHOTS = os.path.join(ROOT, '.reclamation', 'shots', 'hints')
PLACES = {'SIDNEY': 'DARK CAVE', 'PHOEBE': 'TOWER in LAVENDER', 'GLACIA': 'ICE PATH', 'DRAKE': "DRAGON'S DEN"}
bad = shots = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'hints')


def free() -> bool:
    return emu.in_overworld() and not emu.r8('sLockFieldControls')


def listen(picture: str = '') -> str:
    """Press B until the player is free again; return all that was said."""
    global shots
    said = []
    for _ in range(90):
        if free():
            break
        text = ' '.join(decode_text(emu.read('gStringVar4', 400)).replace('?', ' ').split())
        if text not in said:
            said.append(text)
        run('frames 60')
        if picture:
            shots += 1
            run(f'shot {SHOTS}/{picture}-{shots:02}.png')
        run('press B 4 30')
    return ' '.join(said)


def four(done: tuple[str, ...]) -> None:
    for name in PLACES:
        run(f"{'setflag' if name in done else 'clearflag'} TRAINER_ELITE_FOUR_{name}_MASTERS")


def lance(picture: str = '') -> str:
    run('warp IndigoPlateau_PokemonCenter_1F 4 8', 'frames 60', 'press UP', 'press A 4 60')
    return listen(picture)


os.makedirs(SHOTS, exist_ok=True)
emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'setvar VAR_MASTERS_LEAGUE 3')
    # ROXANNE
    run('warp PewterCity_Gym 5 6', 'frames 60', 'walk right 1', 'frames 200', 'mash A 14 60', 'wait battle-menu 3000', 'win 60000 move 2')
    for _ in range(40):                                 # her last words in the battle, the money, the way back
        if not in_battle(emu) and emu.in_overworld():
            break
        run('press B 4 30')
    said = listen('roxanne')
    check('ROXANNE says it right after her battle, unasked', "HOENN's ELITE FOUR" in said and 'DARK CAVE' in said, said)
    check('and lets the player go', free())
    run('press A 4 60')
    said = listen()
    check('beaten before, she still says it when a rematch is refused', "HOENN's ELITE FOUR" in said and 'DARK CAVE' in said, said)
    four(('SIDNEY',))
    run('press A 4 60')
    said = listen()
    check('but not once SIDNEY is beaten', 'BROCK is waiting' in said and 'DARK CAVE' not in said, said)
    # LANCE
    four(())
    said = lance('lance')
    check('LANCE: the Leaders first, then where all four are', 'LEADERS have fallen' in said and all(p in said for p in PLACES.values()) and free(), said)
    for name in ('BROCK', 'MISTY', 'LT_SURGE', 'ERIKA', 'KOGA', 'SABRINA', 'BLAINE'):
        run(f'setflag TRAINER_LEADER_{name}_MASTERS')
    said = lance()
    check('with seven Leaders beaten: GIOVANNI, then all four', 'VIRIDIAN GYM' in said and all(p in said for p in PLACES.values()) and free(), said)
    run('setflag TRAINER_LEADER_GIOVANNI_MASTERS')
    check('with all eight beaten he is in his own room', not lance() and free())
    run('setvar VAR_MASTERS_LEAGUE 4')
    said = lance()
    check('GOLD beaten: MT. SILVER, then all four', 'MT. SILVER' in said and all(p in said for p in PLACES.values()) and free(), said)
    four(('DRAKE',))
    said = lance()
    check('he stays, and leaves out the one who is beaten', 'GLACIA' in said and 'DRAKE' not in said and free(), said)
    run('setvar VAR_MASTERS_LEAGUE 5')
    said = lance()
    check('after MT. SILVER only the three', 'SIDNEY' in said and 'MT. SILVER' not in said and free(), said)
    four(tuple(PLACES))
    check('with all four beaten he is gone', not lance() and free())
print(f'{bad} failed')
raise SystemExit(bool(bad))
