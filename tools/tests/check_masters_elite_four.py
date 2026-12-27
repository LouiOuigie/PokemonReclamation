"""The Masters League's ELITE FOUR, GOLD as Champion, and what follows, played through from the lobby twice.

Run (the MASTERS ELITE4 scenario): tools/reclamation.py build-playtest masterselite, then
  tools/reclamation.py py tools/tests/check_masters_elite_four.py
KANTO's door stays shut until all eight Leaders are beaten. The five have the plan's teams; LANCE's RAYQUAZA is shiny.
No credits follow: the player is back in the lobby, and the League can be played again.
"""
import re, sys
from reclamation import ROOT, decode_text, map_name, defines, emu_run_line, flag_address, open_target, read

CONST = defines('include/constants/flags.h', 'include/constants/species.h', 'include/constants/opponents.h', 'include/constants/vars.h')
MOVES = defines('include/constants/moves.h')
NAME = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
PLAN = read(f'{ROOT}/docs/masters-league-plan.md')
bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'masters-e4')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def plan(who: str) -> list[tuple[str, int]]:
    rows = re.search(r'\n\| ' + '(.*?)\n\n', PLAN[PLAN.index(f'\n**{who}**\n'):], re.S)[1].split('\n')[2:]
    cells = [[c.strip() for c in r.strip('|').split('|')] for r in rows]
    return [(c[0].replace(' (shiny)', '').replace('-', '_').upper(), int(c[1])) for c in cells]


def foes() -> list[tuple[str, int]]:
    return [(NAME[m['species']], m['level']) for m in emu.party('gEnemyParty', 6)]


def where() -> str:
    return map_name(*emu.player()[:2])


def beaten(trainer: str) -> bool:
    addr, bit = flag_address(emu, CONST, 'TRAINER_' + trainer)
    return bool(emu.r8(addr) >> bit & 1)


def fight(who: str, move: int) -> None:
    run('mash A 24 70', 'wait battle-menu 6000', 'shot')
    check(f"{who}'s team", foes() == plan(who), foes())
    if who == 'Lance':
        mon = emu.read(emu.addr('gEnemyParty') + 500, 8)
        half = [int.from_bytes(mon[i:i + 2], 'little') for i in range(0, 8, 2)]
        check("LANCE's RAYQUAZA is shiny", half[0] ^ half[1] ^ half[2] ^ half[3] < 8, half)
        mine = [MOVES['MOVE_' + m] for m in ('FLAMETHROWER', 'EXTREME_SPEED', 'EARTHQUAKE', 'DRAGON_CLAW')]
        check("LANCE's RAYQUAZA has FLAMETHROWER, not DRAGON DANCE", emu.party('gEnemyParty', 6)[5]['moves'] == mine, emu.party('gEnemyParty', 6)[5])
    if who == 'Gold':
        mine = [MOVES['MOVE_' + m] for m in ('SACRED_FIRE', 'CALM_MIND', 'RECOVER', 'THUNDERBOLT')]
        check("GOLD's HO-OH has THUNDERBOLT, not EARTHQUAKE", emu.party('gEnemyParty', 6)[5]['moves'] == mine, emu.party('gEnemyParty', 6)[5])
    print('     ', who, 'as the game stores the last:', emu.party('gEnemyParty', 6)[5])
    run(f'win 60000 move {move}')


def league() -> None:
    """From the lobby's question, answered KANTO, through the five rooms and back to the lobby."""
    run('walk up 1', 'frames 600')
    for who, move in (('Lorelei', 1), ('Bruno', 2), ('Agatha', 1), ('Lance', 3)):
        check(f"in {who}'s room", where() == f'PokemonLeague_{who}sRoom', where())
        if who == 'Lance':
            run('frames 700')                           # the corridor walks by itself
        run('walk up 4', 'press UP', 'press A 4 60')
        fight(who, move)
        run('mash B 30 60', 'shot')
        check(f'{who} is beaten', beaten(f'ELITE_FOUR_{who.upper()}_MASTERS') and emu.in_overworld())
        run('walk left 1', 'walk up 3', 'walk right 1', 'walk up 1', 'frames 300')
    check("in the Champion's room", where() == 'PokemonLeague_ChampionsRoom', where())
    run('frames 300', 'shot')
    fight('Gold', 3)
    for i in range(40):                                 # LANCE comes in, the Hall of Fame, and back
        run('mash A 8 60')
        if i in (1, 3, 5):
            run('shot')
        if where() == 'IndigoPlateau_PokemonCenter_1F':
            break
    run('frames 300', 'mash B 45 60', 'shot')               # after the first win LANCE says where BLUE is
    check('back in the lobby, without credits', where() == 'IndigoPlateau_PokemonCenter_1F' and emu.in_overworld(), where())
    check('VAR_MASTERS_LEAGUE says so', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 4)


def news_once() -> None:
    """She tells that all eight Leaders are beaten once, not at every visit (the owner, 2026-12-24)."""
    for visit, news in ((1, True), (2, False)):
        run('warp IndigoPlateau_PokemonCenter_1F 4 5', 'frames 60', 'walk up 3', 'frames 200', 'shot')
        heard = 'beaten all eight' in decode_text(emu.read(emu.addr('gStringVar4'), 200)).replace('?', ' ')
        check(f'visit {visit}: the news is {"told" if news else "not told again"}', heard == news)
        run('mash B 16 60', 'press A 4 60', 'mash B 8 60')
        check('she remembers telling it', emu.flag(CONST['FLAG_HEARD_KANTO_LEAGUE_OPENS']))


def kanto() -> None:
    """The attendant's question: B turns the pages but answers nothing. KANTO is the second answer."""
    run('mash B 16 60', 'frames 60', 'shot', 'press DOWN', 'press A 4 60', 'mash B 4 60')


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    run('clearflag TRAINER_LEADER_GIOVANNI_MASTERS', 'warp IndigoPlateau_PokemonCenter_1F 4 5', 'frames 60', 'walk up 3', 'mash B 14 60', 'walk up 1', 'frames 400')
    check('with one Leader left the door leads to JOHTO', where() == 'JohtoLeague_WillsRoom', where())
    run('setflag TRAINER_LEADER_GIOVANNI_MASTERS', 'setvar VAR_MAP_SCENE_POKEMON_LEAGUE 0')
    news_once()
    run('warp IndigoPlateau_PokemonCenter_1F 4 5', 'frames 60', 'walk up 3', 'frames 60')
    kanto()
    league()
    run('warp CeruleanCity_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')
    run('warp IndigoPlateau_PokemonCenter_1F 4 5', 'frames 60', 'walk up 3', 'frames 60')
    kanto()
    league()
sys.exit(1 if bad else 0)
