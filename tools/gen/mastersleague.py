"""The Masters League: the level of every ordinary Kanto trainer (docs/masters-league-plan.md)."""
import glob, json, os, re
from collections.abc import Sequence
from reclamation import GAME, ToolError, read, write

LOW, HIGH = 50, 66      # the first trainers' strongest Pokemon, and Victory Road's
KEEP_ABOVE = 60         # a trainer whose own team is already this strong keeps it
PLACES = ['VIRIDIAN_CITY', 'PEWTER_CITY', 'CERULEAN_CITY', 'VERMILION_CITY', 'CELADON_CITY', 'FUCHSIA_CITY',
          'CINNABAR_ISLAND', 'SAFFRON_CITY', 'VIRIDIAN_FOREST', 'MT_MOON', 'KANTO_VICTORY_ROAD', 'POKEMON_MANSION',
          'ROCK_TUNNEL', 'POKEMON_TOWER'] + [f'ROUTE_{n}' for n in range(1, 26)]


def kanto_trainers() -> set[str]:
    """The trainers standing in Kanto, read from the people on its maps and the scripts they run."""
    scripts: dict[str, list[str]] = {}
    for path in glob.glob(os.path.join(GAME, 'data', '**', '*.inc'), recursive=True):
        label = ''
        for line in read(path).splitlines():
            if m := re.match(r'(\w+)::?', line):
                label = m[1]
            if m := re.search(r'trainerbattle_\w+ (TRAINER_\w+)', line):
                scripts.setdefault(label, []).append(m[1])
    found = set()
    for path in glob.glob(os.path.join(GAME, 'data/maps/*/map.json')):
        m = json.loads(read(path))
        if m['region_map_section'].removeprefix('MAPSEC_') in PLACES:
            for person in m.get('object_events') or []:
                found.update(scripts.get(person.get('script'), []))
    return {t for t in found if not re.search('LEADER_|ROCKET|RIVAL', t)}


def gen_masters_trainers(argv: Sequence[str] = ()) -> None:
    """Write src/data/masters_league_levels.h: each Kanto trainer's level once the Masters League is open."""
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
    write(f'{GAME}/src/data/masters_league_levels.h',
          '// Written by tools/reclamation.py gen masters_trainers: the level of the strongest POKeMON of every ordinary\n'
          '// Kanto trainer once the Masters League is open, in the order the player first met them.\n'
          'static const u8 sKantoTrainerLevels[MAX_TRAINERS_COUNT] = {\n'
          + ''.join(f'    [{t}] = {level[t]},\n' for t in sorted(level, key=lambda t: (level[t], t))) + '};\n')
    print(f'{len(trainers)} trainers, {len(level)} teams with their rematches, levels {LOW}-{HIGH}')
