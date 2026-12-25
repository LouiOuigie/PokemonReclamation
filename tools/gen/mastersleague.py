"""The Masters League: the level of every ordinary Kanto and Johto trainer, and which of Johto's want another battle
(docs/masters-league-plan.md)."""
import glob, json, os, re
from collections.abc import Sequence
from reclamation import GAME, ToolError, read, write

LOW, HIGH = 50, 66      # the first trainers' strongest Pokemon, and Victory Road's
KEEP_ABOVE = 60         # a trainer whose own team is already this strong keeps it
PLACES = ['VIRIDIAN_CITY', 'PEWTER_CITY', 'CERULEAN_CITY', 'VERMILION_CITY', 'CELADON_CITY', 'FUCHSIA_CITY',
          'CINNABAR_ISLAND', 'SAFFRON_CITY', 'VIRIDIAN_FOREST', 'MT_MOON', 'KANTO_VICTORY_ROAD', 'POKEMON_MANSION',
          'ROCK_TUNNEL', 'POKEMON_TOWER'] + [f'ROUTE_{n}' for n in range(1, 26)]


JOHTO_NOT = 'MtSilver|Route28|TeamRocketBase|RadioTower|GoldenrodUnderground_'    # met only after the summit, or gone with TEAM ROCKET
JOHTO_STORY = '_(LEADER|ROCKET|EXECUTIVE|SILVER|GOLD|ELITE_FOUR|CHAMPION|EUSINE|BRENDAN|MAY|LEAF)_'


def battle_scripts() -> dict[str, list[str]]:
    """The trainers each script battles with."""
    scripts: dict[str, list[str]] = {}
    for path in glob.glob(os.path.join(GAME, 'data', '**', '*.inc'), recursive=True):
        label = ''
        for line in read(path).splitlines():
            if m := re.match(r'(\w+)::?', line):
                label = m[1]
            if m := re.search(r'trainerbattle_\w+ (TRAINER_\w+)', line):
                scripts.setdefault(label, []).append(m[1])
    return scripts


def johto_trainers() -> list[str]:
    """The ordinary trainers standing in Johto, in the order of its maps."""
    scripts, groups = battle_scripts(), json.loads(read(f'{GAME}/data/maps/map_groups.json'))
    found: dict[str, None] = {}
    for name in groups['gMapGroup_JohtoTowns'] + groups['gMapGroup_JohtoRoutes']:
        if not re.match(JOHTO_NOT, name):
            for person in json.loads(read(f'{GAME}/data/maps/{name}/map.json')).get('object_events') or []:
                found.update(dict.fromkeys(scripts.get(person.get('script'), [])))
    return [t for t in found if not re.search(JOHTO_STORY, t.replace('TRAINER_', '_', 1))]


def kanto_trainers() -> set[str]:
    """The trainers standing in Kanto, read from the people on its maps and the scripts they run."""
    scripts, found = battle_scripts(), set()
    for path in glob.glob(os.path.join(GAME, 'data/maps/*/map.json')):
        m = json.loads(read(path))
        if m['region_map_section'].removeprefix('MAPSEC_') in PLACES:
            for person in m.get('object_events') or []:
                found.update(scripts.get(person.get('script'), []))
    return {t for t in found if not re.search('LEADER_|ROCKET|RIVAL', t)}


def gen_masters_trainers(argv: Sequence[str] = ()) -> None:
    """Write src/data/masters_league_levels.h: each Kanto trainer's level once the Masters League is open, and Johto's trainers."""
    parties = {re.search(r'sParty_\w+', c)[0]: [int(n) for n in re.findall(r'\.lvl = (\d+)', c)]  # type: ignore[index]
               for c in read(f'{GAME}/src/data/trainer_parties.h').split('static const struct')[1:]}
    top = {m[1]: max(parties[m[2]], default=0) for m in re.finditer(
        r'\[(TRAINER_\w+)\] = \{(?:(?!\n    \}).)*?\((sParty_\w+)\)', read(f'{GAME}/src/data/trainers.h'), re.S)}
    trainers = {t for t in kanto_trainers() if top[t] < KEEP_ABOVE}
    first, last = min(top[t] for t in trainers), max(top[t] for t in trainers)
    level = {t: LOW + round((top[t] - first) * (HIGH - LOW) / (last - first)) for t in trainers}
    # a trainer's VS SEEKER teams fight at the same level
    table = read(f'{GAME}/src/vs_seeker.c').split('sRematches[] = {')[1].split('\n};')[0]
    for row in re.findall(r'\{\s*\{([^}]*)\}', table):
        ids = re.findall(r'TRAINER_\w+', row)
        if ids[0] in trainers:
            level.update(dict.fromkeys(ids, level[ids[0]]))
    if not 250 <= len(trainers) <= 280:
        raise ToolError(f'{len(trainers)} Kanto trainers found, about 262 expected: the maps or scripts changed shape')
    johto = johto_trainers()
    if not 200 <= len(johto) <= 215:
        raise ToolError(f'{len(johto)} Johto trainers found, 207 expected: the maps or scripts changed shape')
    first, last = min(top[t] for t in johto), max(top[t] for t in johto)      # Kanto's rule
    johto_level = {t: LOW + round((top[t] - first) * (HIGH - LOW) / (last - first)) for t in johto}
    for row in re.findall(r'\{\s*\{([^}]*)\}', table):
        ids = re.findall(r'TRAINER_\w+', row)
        if ids[0] in johto_level and max(top[t] for t in ids) >= johto_level[ids[0]]:
            raise ToolError(f"{ids[0]}'s later teams are above level {johto_level[ids[0]]}: raising them would not work")
    write(f'{GAME}/src/data/masters_league_levels.h',
          '// Written by tools/reclamation.py gen masters_trainers: the level of the strongest POKeMON of every ordinary\n'
          '// Kanto trainer once the Masters League is open, in the order the player first met them.\n'
          'static const u8 sKantoTrainerLevels[MAX_TRAINERS_COUNT] = {\n'
          + ''.join(f'    [{t}] = {level[t]},\n' for t in sorted(level, key=lambda t: (level[t], t))) + '};\n\n'
          '// Every ordinary Johto trainer: they all want another battle too, and this is the level of their strongest\n'
          '// POKeMON after the summit, by the same rule (GetJohtoRematchLevelBoost).\n'
          'static const struct { u16 trainerId; u8 level; } sJohtoTrainers[] = {\n' + ''.join(f'    {{{t}, {johto_level[t]}}},\n' for t in johto) + '};\n')
    print(f'{len(trainers)} trainers, {len(level)} teams with their rematches, levels {LOW}-{HIGH}; {len(johto)} Johto trainers')
