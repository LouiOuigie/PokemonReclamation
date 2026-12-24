"""The Masters League: who fights with what before and after the summit, and BROCK's rematch.

Run (the MASTERS scenario): tools/reclamation.py build-playtest masters, then
  tools/reclamation.py py tools/tests/check_masters.py
Before the summit a Kanto trainer has his old team. After it: beaten trainers want another battle, the first
one explains, every team is grown up at the table's level; the Sevii Islands' and Team Rocket's do not change.
ROXANNE stands before BROCK (who waits for her to be beaten). BROCK has the project owner's team with IV 17 and EV 85, gives the
MT. MOON fossil the player did not take once (check_other_fossil.py takes it from there), and battles again when asked.
"""
import re, sys
from reclamation import GAME, decode_text, defines, emu_run_line, flag_address, open_target, read

CONST = defines('include/constants/flags.h', 'include/constants/items.h', 'include/constants/species.h',
                'include/constants/moves.h', 'include/constants/opponents.h', 'include/constants/vars.h')
NAME = {v: k[8:] for k, v in CONST.items() if k.startswith('SPECIES_')}
LEVEL = {m[1]: int(m[2]) for m in re.finditer(r'\[TRAINER_(\w+)\] = (\d+)', read(f'{GAME}/src/data/masters_league_levels.h'))}
bad = 0


def run(*lines: str) -> None:
    for line in lines:
        emu_run_line(emu, line, 'masters')


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen)


def beaten(trainer: str) -> bool:
    addr, bit = flag_address(emu, CONST, 'TRAINER_' + trainer)
    return bool(emu.r8(addr) >> bit & 1)


def foes(n: int) -> list[tuple[str, int]]:
    return [(NAME[m['species']], m['level']) for m in emu.party('gEnemyParty', n)]


def song(leader: str, name: str) -> None:
    check(f"{leader}'s battle plays {name}", emu.r32(emu.addr('gMPlayInfo_BGM')) == emu.addr(name))


def talk(where: str, face: str, presses: int) -> None:
    run(f'warp {where}', 'frames 60', f'press {face}', 'press A 4 60', f'mash A {presses} 60', 'wait battle-menu 3000')


emu, _ = open_target('playtest')
with emu:
    run('frames 300', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
    talk('PewterCity_Gym 3 9', 'UP', 3)
    check('before the summit LIAM has his old team', foes(2) == [('GEODUDE', 10), ('SANDSHREW', 11)], foes(2))
    run('win', 'mash B 10 40')
    check('LIAM is beaten', beaten('CAMPER_LIAM'))
    run('setflag TRAINER_PICNICKER_CLAIRE', 'warp IndigoPlateau_Exterior 11 7', 'frames 200', 'mash B 330 20', 'frames 200')
    check('the summit ends when the player lands by the door', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 2)
    check('LIAM wants another battle', not beaten('CAMPER_LIAM'))
    run('warp IndigoPlateau_PokemonCenter_1F 4 8', 'frames 60', 'press UP')
    said, hidden = '', False
    for _ in range(16):
        if 'seven have fallen' in said:
            break
        run('press A 4 100', 'shot')
        text = emu.read('gStringVar4', 200).split(b'\xff')[0]
        said += ' '.join(decode_text(text).split()) + ' '
        # The box holds two lines: a second line break (0xFE) needs a scroll (0xFA) or a new page (0xFB) before it.
        hidden |= any(part.count(0xFE) > 1 for part in text.replace(b'\xfb', b'\xfa').split(b'\xfa'))
    check('no line of his is drawn below the box', not hidden)
    check('LANCE names all eight Leaders', all(name in said for name in ('BROCK', 'MISTY', 'SURGE', 'ERIKA', 'KOGA', 'SABRINA', 'BLAINE', 'GIOVANNI is the eighth')), said)
    run('mash B 20 20')
    check('LANCE lets the player go', emu.in_overworld())
    talk('PewterCity_Gym 3 9', 'UP', 14)
    want = LEVEL['CAMPER_LIAM']
    check('LIAM has grown up', foes(2) == [('GOLEM', want - 1), ('SANDSLASH', want)], foes(2))
    check('he explained first', emu.var(CONST['VAR_MASTERS_LEAGUE']) == 3)
    run('win', 'mash B 10 40')
    check('LIAM is beaten again', beaten('CAMPER_LIAM'))
    run('warp PewterCity_Gym 5 5', 'frames 60', 'press RIGHT', 'press A 4 60', 'mash B 12 40')
    check('BROCK sends the player to ROXANNE first', emu.in_overworld() and not beaten('LEADER_BROCK_MASTERS'))
    run('warp PewterCity_Gym 5 6', 'frames 60', 'walk right 1', 'frames 200', 'mash A 14 60', 'wait battle-menu 3000')
    team = foes(6)
    check("ROXANNE spots the player and has her team", team == [('RELICANTH', 58), ('RHYDON', 59), ('ARMALDO', 60), ('KABUTOPS', 61), ('AGGRON', 62), ('NOSEPASS', 63)], team)
    song('ROXANNE', 'mus_vs_gym_leader')
    run('shot', 'win 60000 move 2', 'mash B 30 40')  # EARTHQUAKE: FLAMETHROWER's PP is for BROCK
    check('ROXANNE is beaten', beaten('LEADER_ROXANNE_MASTERS'))
    run('setflag FLAG_GOT_HELIX_FOSSIL')
    talk('PewterCity_Gym 6 6', 'UP', 14)
    team = foes(6)
    check("BROCK's team", team == [('TYRANITAR', 69), ('GOLEM', 65), ('CRADILY', 66), ('AERODACTYL', 67), ('OMASTAR', 68), ('REGIROCK', 70)], team)
    song('BROCK', 'mus_vs_kanto_gym_leader')
    run('shot')
    print('      BROCK, as the game stores him:', emu.party('gEnemyParty', 6)[0])
    run('win 60000', 'mash B 60 40', 'shot')
    check('BROCK gave the fossil', bool(emu.flag(CONST['FLAG_GOT_FOSSIL_FROM_BROCK'])))
    heal = ('warp CeruleanCity_PokemonCenter_1F 7 4', 'frames 60', 'press UP', 'press A 4 60', 'mash A 20 40', 'mash B 12 40')
    run(*heal)
    talk('PewterCity_Gym 6 6', 'UP', 8)
    check('BROCK battles again', foes(1) == [('TYRANITAR', 69)], foes(1))

    run('win 60000', 'mash B 30 40')
    # Part 2, the first batch: GYM by GYM. MISTY is the second to fall, so GOLD is at her door.
    def gym(hoenn: str, leader: str, hoenn_team: list, team: list, spot: tuple, talk_at: tuple, tm: str, side: tuple = (), win: int = 1) -> None:
        run(*heal)
        at, face = side or talk_at
        run(f'warp {at}', 'frames 60', f'press {face}', 'press A 4 60', 'mash B 12 40')
        check(f'{leader} sends the player to {hoenn} first', emu.in_overworld() and not beaten(f'LEADER_{leader}_MASTERS'))
        run(f'warp {spot[0]}', 'frames 60', f'walk {spot[1]} 1', 'frames 200', 'mash A 16 60', 'wait battle-menu 3000', 'shot')
        check(f'{hoenn} spots the player and has the team', foes(6) == hoenn_team, foes(6))
        run(f'win 60000 move {win}', 'mash B 30 40')
        check(f'{hoenn} is beaten', beaten(f'LEADER_{hoenn}_MASTERS'))
        run(*heal)
        talk(*talk_at, 16)
        check(f"{leader}'s team", foes(6) == team, foes(6))
        song(leader, 'mus_vs_kanto_gym_leader')
        first = emu.party('gEnemyParty', 6)[0]
        print('     ', leader, 'as the game stores the first:', first)
        run('shot', f'win 60000 move {win}', 'mash B 60 40')
        check(f'{leader} is beaten and gave the TM', beaten(f'LEADER_{leader}_MASTERS') and bool(emu.flag(CONST[tm])))

    check('nobody waits after the first Leader', emu.var(CONST['VAR_MASTERS_RIVAL_PLACE']) == 0)
    gym('WALLACE', 'MISTY',
        [('WHISCASH', 59), ('TENTACRUEL', 60), ('LUDICOLO', 61), ('KINGDRA', 62), ('WAILORD', 63), ('MILOTIC', 64)],
        [('GYARADOS', 66), ('POLIWRATH', 67), ('VAPOREON', 68), ('LAPRAS', 69), ('STARMIE', 70), ('KYOGRE', 71)],
        ('CeruleanCity_Gym 9 7', 'left'), ('CeruleanCity_Gym 8 7', 'UP'), 'FLAG_GOT_TM13_FROM_MISTY',
        side=('CeruleanCity_Gym 9 6', 'LEFT'))  # before her, WALLACE would see the player
    check('GOLD waits in CERULEAN', emu.var(CONST['VAR_MASTERS_RIVAL_PLACE']) == 2)
    # GOLD has his VICTORY ROAD team, whose last is the starter he took; seen with each, then beaten.
    for i, last in ((1, 'MEGANIUM'), (2, 'TYPHLOSION'), (0, 'FERALIGATR')):
        starter = ('TOTODILE', 'CHIKORITA', 'CYNDAQUIL')[i]
        run(*heal, f'setvar VAR_JOHTO_STARTER {i}', 'setvar VAR_MASTERS_RIVAL_PLACE 2')
        run('warp CeruleanCity_Gym 8 17', 'frames 60', 'walk down 2', 'frames 400', 'mash A 30 60', 'wait battle-menu 4000', 'shot')
        team = [('UMBREON', 67), ('PIDGEOT', 68), ('SUDOWOODO', 69), ('HERACROSS', 70), ('POLITOED', 71), (last, 72)]
        check(f"GOLD's team at the GYM's door, {starter}", foes(6) == team, foes(6))
        run('win 60000', 'mash B 60 40')
        check('GOLD is beaten and gone', beaten(f'GOLD_MASTERS_{starter}') and emu.var(CONST['VAR_MASTERS_RIVAL_PLACE']) == 0)
    run('setflag FLAG_FOUND_BOTH_VERMILION_GYM_SWITCHES')
    gym('WATTSON', 'LT_SURGE',
        [('PLUSLE', 60), ('MINUN', 61), ('ELECTRODE', 62), ('MAGNETON', 63), ('RAICHU', 64), ('MANECTRIC', 65)],
        [('MAGNETON', 67), ('AMPHAROS', 68), ('LANTURN', 69), ('ELECTABUZZ', 70), ('JOLTEON', 71), ('ZAPDOS', 72)],
        ('VermilionCity_Gym 5 9', 'up'), ('VermilionCity_Gym 5 3', 'UP'), 'FLAG_GOT_TM24_FROM_SURGE')
    check('GOLD does not come back for the third', emu.var(CONST['VAR_MASTERS_RIVAL_PLACE']) == 0)

    # ERIKA and KOGA, who have nobody before them; BRENDAN follows the player into CELADON GYM.
    for i, (starter, hoenn) in enumerate((('BULBASAUR', 'SCEPTILE'), ('SQUIRTLE', 'SWAMPERT'), ('CHARMANDER', 'BLAZIKEN'))):
        run(*heal, f'setvar VAR_STARTER_MON {i}', 'warp CeladonCity 11 31', 'frames 60', 'walk up 2', 'frames 400', 'mash A 30 60', 'wait battle-menu 4000', 'shot')
        team = [('MANECTRIC', 69), ('ABSOL', 70), ('GARDEVOIR', 71), ('CROBAT', 72), (hoenn, 73), ('SLAKING', 74)]
        check(f"BRENDAN follows the player in, {starter}", foes(6) == team, foes(6))
        run('win 60000', 'mash B 60 40', 'shot')
        check('BRENDAN is beaten, and the player can go on', beaten(f'BRENDAN_MASTERS_{starter}') and emu.in_overworld())
        if i < 2:
            run(f'clearflag TRAINER_BRENDAN_MASTERS_{starter}')
    run('warp CeladonCity 11 31', 'frames 60', 'walk up 2', 'frames 300', 'walk up 3')
    check('he does not come back', emu.in_overworld())
    for leader, spot, flag, team in (
            ('ERIKA', 'CeladonCity_Gym 6 5', 'FLAG_GOT_MASTERS_TM19_FROM_ERIKA',
             [('VILEPLUME', 68), ('TROPIUS', 69), ('BRELOOM', 70), ('LUDICOLO', 71), ('MEGANIUM', 72), ('CELEBI', 73)]),
            ('KOGA', 'FuchsiaCity_Gym 7 14', 'FLAG_GOT_TM36_FROM_KOGA',
             [('MUK', 69), ('TENTACRUEL', 70), ('NIDOKING', 71), ('VENOMOTH', 72), ('GENGAR', 73), ('CROBAT', 74)])):
        run(*heal)
        talk(spot, 'UP', 16)
        check(f"{leader}'s team", foes(6) == team, foes(6))
        song(leader, 'mus_vs_kanto_gym_leader')
        print('     ', leader, 'as the game stores the first:', emu.party('gEnemyParty', 6)[0])
        run('shot', 'win 60000', 'mash B 60 40')
        check(f'{leader} is beaten and gave the TM', beaten(f'LEADER_{leader}_MASTERS') and bool(emu.flag(CONST[flag])))

    # The last batch. MAY comes out of SAFFRON GYM, from each side she can be met.
    for i, (starter, hoenn, walk) in enumerate((('BULBASAUR', 'SWAMPERT', ('SaffronCity 45 16', 'up')), ('SQUIRTLE', 'BLAZIKEN', ('SaffronCity 43 13', 'right')),
                                               ('CHARMANDER', 'SCEPTILE', ('SaffronCity 47 16', 'up')))):
        run(*heal, f'setvar VAR_STARTER_MON {i}', f'warp {walk[0]}', 'frames 60', f'walk {walk[1]} 1', 'frames 200', 'mash A 30 60', 'shot', 'wait battle-menu 4000')
        team = [('BRELOOM', 71), ('MAGNETON', 72), ('MILOTIC', 73), ('SALAMENCE', 74), (hoenn, 75), ('METAGROSS', 76)]
        check(f'MAY comes out of the GYM, {starter}', foes(6) == team, foes(6))
        run('win 60000', 'mash B 60 40')
        check('MAY is beaten, and the player can go on', beaten(f'MAY_MASTERS_{starter}') and emu.in_overworld())
        if i < 2:
            run(f'clearflag TRAINER_MAY_MASTERS_{starter}')
    run('warp SaffronCity 46 16', 'frames 60', 'walk up 2')
    check('she does not come back', emu.in_overworld())
    gym('TATE_LIZA', 'SABRINA',
        [('HYPNO', 63), ('SLOWKING', 64), ('XATU', 65), ('CLAYDOL', 66), ('LUNATONE', 67), ('SOLROCK', 68)],
        [('JYNX', 70), ('SLOWBRO', 71), ('GARDEVOIR', 72), ('ALAKAZAM', 73), ('METAGROSS', 74), ('LUGIA', 75)],
        ('SaffronCity_Gym 16 14', 'left'), ('SaffronCity_Gym 14 12', 'UP'), 'FLAG_GOT_TM29_FROM_SABRINA')
    run('warp ViridianCity_Gym 2 4', 'frames 60', 'walk up 1', 'press A 4 60')
    check('GIOVANNI is not back with one Leader left', emu.in_overworld())
    run('setvar VAR_MASTERS_RIVAL_PLACE 6', 'clearflag TRAINER_GOLD_MASTERS_TOTODILE', 'warp SaffronCity_Gym 14 22', 'frames 60', 'walk down 2', 'frames 400', 'mash A 30 60', 'wait battle-menu 4000', 'shot')
    check('GOLD can wait in SAFFRON', foes(1) == [('UMBREON', 67)], foes(1))
    run('win 60000', 'mash B 60 40')
    gym('FLANNERY', 'BLAINE',
        [('FLAREON', 64), ('NINETALES', 65), ('RAPIDASH', 66), ('MAGCARGO', 67), ('CAMERUPT', 68), ('TORKOAL', 69)],
        [('MAGMAR', 71), ('TYPHLOSION', 72), ('HOUNDOOM', 73), ('BLAZIKEN', 74), ('ARCANINE', 75), ('MOLTRES', 76)],
        ('CinnabarIsland_Gym 5 7', 'up'), ('CinnabarIsland_Gym 5 5', 'UP'), 'FLAG_GOT_TM35_FROM_BLAINE', win=3)
    run('setvar VAR_MASTERS_RIVAL_PLACE 7', 'clearflag TRAINER_GOLD_MASTERS_TOTODILE', *heal, 'warp CinnabarIsland_Gym 25 22', 'frames 60', 'walk down 2', 'frames 400', 'mash A 30 60', 'wait battle-menu 4000', 'shot')
    check('GOLD can wait on CINNABAR', foes(1) == [('UMBREON', 67)], foes(1))
    run('win 60000', 'mash B 60 40', *heal)
    talk('ViridianCity_Gym 2 3', 'UP', 18)
    check("GIOVANNI is back, with his team", foes(6) == [('DONPHAN', 72), ('NIDOQUEEN', 73), ('NIDOKING', 74), ('FLYGON', 75), ('SWAMPERT', 76), ('GROUDON', 77)], foes(6))
    song('GIOVANNI', 'mus_vs_kanto_gym_leader')
    print('      GIOVANNI as the game stores the first:', emu.party('gEnemyParty', 6)[0])
    run('shot', 'win 60000 move 3', 'mash B 60 40')
    check('GIOVANNI is beaten and gave the TM', beaten('LEADER_GIOVANNI_MASTERS') and bool(emu.flag(CONST['FLAG_GOT_MASTERS_TM26_FROM_GIOVANNI'])))
    run('warp ViridianCity_Gym 2 3', 'frames 60', *heal)
    talk('ViridianCity_Gym 2 3', 'UP', 8)
    check('GIOVANNI stays, and battles again', foes(1) == [('DONPHAN', 72)], foes(1))
    run('win 60000 move 3', 'mash B 30 40')
sys.exit(1 if bad else 0)
