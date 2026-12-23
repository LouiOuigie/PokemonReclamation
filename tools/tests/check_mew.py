"""MEW in the CINNABAR mansion (#109): nothing before BLAINE falls in the Masters League; then his word, the last diary
page and MEW, level 70, which only being caught ends.

Run: tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_mew.py [ROM]
Knocked out, run from, or lost to: it is gone for that visit and back on the next. Caught: the page stays, MEW does not.
"""
import sys
from reclamation import decode_text, defines, emu_run_line, open_target

CONST = defines('include/constants/flags.h', 'include/constants/items.h', 'include/constants/species.h', 'include/constants/vars.h')
MANSION, STATE = 'PokemonMansion_B1F', '.reclamation/mew.state'
BALLS = 0x430       # SaveBlock1's bagPocket_PokeBalls
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'mew')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def said(presses: int, key: str = 'A') -> str:
    """What the boxes say from here until the script ends."""
    out = []
    for _ in range(presses):
        if not emu.r8('sLockFieldControls'):
            break
        text = ' '.join(decode_text(emu.read('gStringVar4', 300)).split())
        if text not in out:
            out.append(text)
        run(f'press {key} 4 60')
    return ' / '.join(out)


def page() -> str:
    run(f'warp {MANSION} 6 6', 'frames 60', 'press DOWN 4 20', 'press A 4 60')
    return said(40)


def here() -> bool:
    """Whether MEW stands among the plants: walk into the place from below."""
    run(f'warp {MANSION} 6 20', 'frames 60')
    run('press UP 4 20', 'press A 4 60')
    return bool(emu.r8('sLockFieldControls'))


def meet() -> tuple[int, int]:
    assert here(), 'no MEW to meet'
    run('mash A 3 90', 'wait battle-menu 3000')
    mon = emu.party('gEnemyParty', 1)[0]
    return mon['species'], mon['level']


def still_there() -> bool:
    """On this visit, after the battle."""
    run('press A 4 60')
    return bool(emu.r8('sLockFieldControls'))


with emu:
    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE',
        'setvar VAR_MASTERS_LEAGUE 3', 'setflag TRAINER_LEADER_FLANNERY_MASTERS')
    check('before BLAINE falls there is no page', page() == '')
    run('shot .reclamation/mew-page-before.png')
    check('and no MEW', not here())
    emu_map = emu.r16(emu.r32('gSaveBlock1Ptr') + 4)
    run('shot .reclamation/mew-before.png')

    run('warp CinnabarIsland_Gym 5 5', 'frames 60', 'press UP', 'press A 4 60', 'mash A 14 60', 'wait battle-menu 3000', 'win 60000')
    words = said(60)
    check('BLAINE, beaten, tells of it', 'and pink' in words and 'basement' in words, words)
    run('warp CinnabarIsland_Gym 5 5', 'frames 60', 'press UP', 'press A 4 60')
    words = said(20, 'B')
    check('and asks later whether the player found it', 'Found that small pink thing' in words, words)
    words = page()
    check('the page lies on the table', 'Sept. 2' in words and 'among the plants' in words, words)
    run('shot .reclamation/mew-page.png', f'savestate {STATE}')
    run('clearflag FLAG_POKEMON_MANSION_SWITCH_STATE', f'warp {MANSION} 27 6', 'frames 60', 'press UP 4 20', 'press A 4 60', 'mash A 6 60', 'mash B 6 40',
        'walk right 3', 'walk down 5', 'walk left 23', 'walk down 7', 'walk left 1')
    at = emu.r32('gSaveBlock1Ptr')
    check("the statue's switch opens the way from the stairs to MEW", (emu.r16(at), emu.r16(at + 2)) == (6, 18), (emu.r16(at), emu.r16(at + 2)))

    for ending in ('knocked out', 'run from', 'lost to', 'caught'):
        run(f'loadstate {STATE}')
        met = meet()
        check(f'MEW, level 70, to be {ending}', met == (CONST['SPECIES_MEW'], 70), met)
        if ending == 'knocked out':
            run('win')
        elif ending == 'run from':
            for _ in range(20):
                if emu.in_overworld():
                    break
                run('press DOWN', 'press RIGHT', 'press A 4 200', 'mash B 4 60')
        elif ending == 'lost to':
            run('clearflag FLAG_CHEAT_ONE_HIT_KO', 'clearflag FLAG_CHEAT_NO_DAMAGE')
            menus = {x & ~1 for x in emu.addrs('HandleInputChooseAction')}
            for i in range(1, 6):                   # only the first POKéMON can fight, with 1 HP and no strength
                run(f'w16 gPlayerParty+{100 * i + 86} 0')
            for _ in range(20):
                if emu.in_overworld():
                    break
                mine = emu.addr('gBattleMons')
                if emu.r32('gBattlerControllerFuncs') & ~1 in menus:     # not in mid-turn: HP written back while it faints stops the battle
                    run(f'w16 {mine + 2:#x} 1', f'w16 {mine + 6:#x} 1', f'w16 {mine + 8:#x} 1', f'w16 {mine + 40:#x} 1')
                run('press A 4 60', 'press A 4 300', 'mash B 10 60')
        else:
            run(f'w16 {emu.r32("gSaveBlock1Ptr") + BALLS:#x} {CONST["ITEM_MASTER_BALL"]}',
                'press RIGHT', 'press A 4 120', 'press RIGHT 4 60', 'press RIGHT 4 60', 'press A 4 40', 'press A 4 60', 'mash B 40 60')
        run('frames 200', 'mash B 40 60', f'shot .reclamation/mew-{ending.replace(" ", "-")}.png')
        check(f'  {ending}: over, and the player can walk', emu.in_overworld() and not emu.r8('sLockFieldControls'))
        in_mansion = emu.r16(emu.r32('gSaveBlock1Ptr') + 4) == emu_map
        check(f'  {ending}: {"the player wakes elsewhere" if ending == "lost to" else "MEW is gone for now"}',
              not in_mansion if ending == 'lost to' else in_mansion and not still_there())
        check(f'  {ending}: {"never" if ending == "caught" else "back"} on the next visit', here() == (ending != 'caught'))
        if ending == 'caught':
            check('  caught: the flag is set and the page stays', bool(emu.flag(CONST['FLAG_CAUGHT_MEW'])) and 'Sept. 2' in page())
            run('warp CinnabarIsland_Gym 5 5', 'frames 60', 'press UP', 'press A 4 60')
            words = said(20, 'B')
            check('  caught: BLAINE stops asking', 'Found that' not in words and 'embers' in words, words)
sys.exit(bool(bad))
