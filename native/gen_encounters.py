#!/usr/bin/env python3
"""Wild Pokemon by time of day for the native game.

    native/gen_encounters.py           writes native/mod/data/encounters.lua and prints the coverage

The ROM hack has one table per map (FireRed has no clock) that mixes Crystal's daytime and
night-time species. This splits it by Crystal's three times of day (morning from 4, day from 10,
night from 18) for every Johto map of the hack that has a Crystal counterpart:

- The hack's table keeps its slots, levels and rate (pokeTBD/src/data/wild_encounters.json).
- Grass and cave floors: a slot whose species Crystal has on that map, but not at this time of
  day, takes the species at the same place of Crystal's list for this time. A species Crystal
  never has on that map is the hack's own choice and stays at every time of day.
- Surfing: Crystal has one list for all day, so the hack's table stays.
- Fishing: Crystal changes one species with the time of day (its TimeFishGroups: CORSOLA by day,
  STARYU at night, on maps of the Shore fish group). The same swap is applied to the hack's table.

Only the maps the hack added are split. Kanto's own maps keep FireRed's tables: Crystal's Kanto
lists would put Johto species on Kanto's routes before the story sends the player to Johto. Plain Python, no packages.
"""
import json
import os
import re
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'pokeTBD')
CRYSTAL = os.path.join(ROOT, 'pokecrystal')
OUT = os.path.join(ROOT, 'native', 'mod', 'data', 'encounters.lua')
PERIODS = ('morn', 'day', 'nite')
# The hack's map constant (without MAP_) -> Crystal's, where the names differ by more than underscores.
ALIASES = {'VIOLET_CITY_SPROUT_TOWER_2F': 'SPROUT_TOWER_2F', 'VIOLET_CITY_SPROUT_TOWER_3F': 'SPROUT_TOWER_3F',
           'WHIRL_ISLANDS_NW': 'WHIRL_ISLAND_NW', 'WHIRL_ISLANDS_NE': 'WHIRL_ISLAND_NE',
           'WHIRL_ISLANDS_SW': 'WHIRL_ISLAND_SW', 'WHIRL_ISLANDS_SE': 'WHIRL_ISLAND_SE',
           'WHIRL_ISLANDS_CAVE': 'WHIRL_ISLAND_CAVE', 'WHIRL_ISLANDS_B1F': 'WHIRL_ISLAND_B1F',
           'WHIRL_ISLANDS_B2F': 'WHIRL_ISLAND_B2F', 'WHIRL_ISLANDS_LUGIA_CHAMBER': 'WHIRL_ISLAND_LUGIA_CHAMBER',
           'VICTORY_ROAD_JOHTO': 'VICTORY_ROAD'}


def read(*path: str) -> str:
    with open(os.path.join(*path), encoding='utf-8') as f:
        return f.read()


def squash(name: str) -> str:
    return name.replace('_', '').upper()


def crystal_grass() -> dict[str, dict[str, list[str]]]:
    """Crystal map (underscores removed) -> its seven species for each time of day."""
    out = {}
    # Both files: Crystal files Routes 26 and 27, Tohjo Falls and Victory Road under Kanto.
    text = read(CRYSTAL, 'data/wild/johto_grass.asm') + read(CRYSTAL, 'data/wild/kanto_grass.asm')
    for name, block in re.findall(r'def_grass_wildmons (\w+)\n(.*?)end_grass_wildmons', text, re.S):
        species = re.findall(r'db \d+, (\w+)', block)
        assert len(species) == 21, name  # 7 slots for each of the three times
        out[squash(name)] = {period: species[i * 7:i * 7 + 7] for i, period in enumerate(PERIODS)}
    return out


def crystal_fish_swaps() -> dict[str, dict[str, str]]:
    """Crystal map (underscores removed) -> {day species: night species} of its fish group."""
    fish = read(CRYSTAL, 'data/wild/fish.asm')
    pairs = re.findall(r'db (\w+),\s+\d+,\s+(\w+),\s+\d+ ; (\d+)', fish)
    times = {int(n): (day, nite) for day, nite, n in pairs}
    groups = re.findall(r'fishgroup [^,]+,\s*\.(\w+)_Old', fish)  # in FISHGROUP_* order
    constants = re.findall(r'const (FISHGROUP_\w+)', read(CRYSTAL, 'constants/map_data_constants.asm'))
    assert constants[0] == 'FISHGROUP_NONE' and len(groups) == len(constants) - 1, (groups, constants)
    constants = constants[1:]
    swaps = {'FISHGROUP_NONE': {}}
    for label, constant in zip(groups, constants):
        used = set()
        for rod in ('Good', 'Super'):
            block = re.search(rf'\.{label}_{rod}:\n(.*?)\n\n', fish, re.S)[1]
            used |= {int(n) for n in re.findall(r'time_group (\d+)', block)}
        swaps[constant] = {times[n][0]: times[n][1] for n in used if times[n][0] != times[n][1]}
    out = {}
    for name, group in re.findall(r'^\tmap (\w+),.*?(FISHGROUP_\w+)', read(CRYSTAL, 'data/maps/maps.asm'), re.M):
        if swaps[group]:
            out[squash(name)] = swaps[group]
    return out


def slots(table: dict, species: list[str]) -> dict:
    return {'rate': table['encounter_rate'], 'slots': [
        {'species': name, 'minLevel': mon['min_level'], 'maxLevel': mon['max_level']}
        for name, mon in zip(species, table['mons'])]}


def main() -> None:
    started = time.time()
    names = {}
    for folder in sorted(os.listdir(os.path.join(GAME, 'data/maps'))):
        path = os.path.join(GAME, 'data/maps', folder, 'map.json')
        if os.path.exists(path):
            info = json.loads(read(path))
            names[info['id']] = info['name']
    grass, fish = crystal_grass(), crystal_fish_swaps()
    groups = json.loads(read(GAME, 'src/data/wild_encounters.json'))['wild_encounter_groups']
    tables = [e for g in groups if g['label'] == 'gWildMonHeaders' for e in g['encounters']
              if e['base_label'].endswith('_FireRed')]
    # The hack's Johto tables are the ones after FireRed's own (the last of which is Altering Cave).
    last_vanilla = max(i for i, e in enumerate(tables) if e['map'] == 'MAP_SIX_ISLAND_ALTERING_CAVE')
    out, rows = {}, []
    for entry in tables[last_vanilla + 1:]:
        short = entry['map'].removeprefix('MAP_')
        crystal = squash(ALIASES.get(short, short))
        record, notes = {}, []
        if 'land_mons' in entry and crystal in grass:
            authored = [mon['species'].removeprefix('SPECIES_') for mon in entry['land_mons']['mons']]
            anywhere = {s for period in PERIODS for s in grass[crystal][period]}
            land = {}
            for period in PERIODS:
                allowed = grass[crystal][period]
                land[period] = [s if s in allowed or s not in anywhere else allowed[i % len(allowed)]
                                for i, s in enumerate(authored)]
            if any(land[period] != authored for period in PERIODS):
                record['land'] = {period: slots(entry['land_mons'], land[period]) for period in PERIODS}
                day, nite = set(land['day']) - set(land['nite']), set(land['nite']) - set(land['day'])
                notes.append(f'grass: day only {" ".join(sorted(day)) or "-"}; night only {" ".join(sorted(nite)) or "-"}')
                kept = sorted(set(authored) - anywhere)
                if kept:
                    notes.append(f'the hack\'s own, at all times: {" ".join(kept)}')
            else:
                notes.append('grass: Crystal has the same species at every time of day')
        elif 'land_mons' in entry:
            notes.append('grass: no Crystal list for this map, stays as authored')
        if 'fishing_mons' in entry and crystal in fish:
            authored = [mon['species'].removeprefix('SPECIES_') for mon in entry['fishing_mons']['mons']]
            to_nite = fish[crystal]
            to_day = {nite: day for day, nite in to_nite.items()}
            by_day, by_nite = [to_day.get(s, s) for s in authored], [to_nite.get(s, s) for s in authored]
            if by_day != by_nite:
                record['fishing'] = {'morn': slots(entry['fishing_mons'], by_day), 'day': slots(entry['fishing_mons'], by_day),
                                     'nite': slots(entry['fishing_mons'], by_nite)}
                notes.append('fishing: ' + ', '.join(f'{d} by day, {n} at night' for d, n in to_nite.items()))
        if 'water_mons' in entry:
            notes.append('surfing: as authored (Crystal has one list)')
        if record:
            out[names[entry['map']]] = record
        rows.append((names[entry['map']], 'split' if record else 'as authored', '; '.join(notes)))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('-- Written by native/gen_encounters.py from pokeTBD/ and pokecrystal/. Do not edit.\n')
        f.write('-- The ROM hack\'s map name -> terrain -> time of day -> the table (species by name).\nreturn {\n')
        for name, record in out.items():
            f.write(f'  {name} = {{\n')
            for terrain, periods in record.items():
                f.write(f'    {terrain} = {{\n')
                for period, table in periods.items():
                    body = ', '.join(f'{{ "{s["species"]}", {s["minLevel"]}, {s["maxLevel"]} }}' for s in table['slots'])
                    f.write(f'      {period} = {{ rate = {table["rate"]}, slots = {{ {body} }} }},\n')
                f.write('    },\n')
            f.write('  },\n')
        f.write('}\n')
    for name, state, notes in rows:
        print(f'{name:<32} {state:<12} {notes}')
    print(f'{len(out)} of {len(rows)} tables of the maps the hack added are split by time of day; '
          f'{last_vanilla + 1} FireRed tables stay as they are; {time.time() - started:.2f} s')


if __name__ == '__main__':
    main()
