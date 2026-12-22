"""Seven teams a player could bring to PROF. OAK's last battle (docs/oak-battle-plan.md), for tools/oak_trials.py.

Every POKeMON has IVs of 20, 85 EVs in every stat and a neutral nature: well raised, not bred for it.
legal() checks every move against the game's own tables, before every run.
"""
import re

from reclamation import GAME, defines, read

TEAMS = {
    'offense': """
        ALAKAZAM   Twisted Spoon  Psychic, Fire Punch, Ice Punch, ThunderPunch
        GYARADOS   Mystic Water   Surf, Earthquake, Thunderbolt, Ice Beam
        TYRANITAR  Black Glasses  Crunch, Rock Slide, Earthquake, Flamethrower
        STARMIE    Lum Berry      Surf, Thunderbolt, Ice Beam, Psychic
        CHARIZARD  Charcoal       Flamethrower, Earthquake, Aerial Ace, Dragon Claw
        HERACROSS  Silver Powder  Megahorn, Brick Break, Earthquake, Facade""",
    'recovery': """
        BLISSEY    Leftovers      Softboiled, Ice Beam, Thunderbolt, Toxic
        MILTANK    Lum Berry      Milk Drink, Body Slam, Earthquake, Shadow Ball
        STARMIE    Mystic Water   Recover, Surf, Thunderbolt, Psychic
        UMBREON    Black Glasses  Moonlight, Faint Attack, Toxic, Shadow Ball
        PORYGON2   Silk Scarf     Recover, Tri Attack, Ice Beam, Thunderbolt
        SUICUNE    Chesto Berry   Rest, Surf, Ice Beam, Toxic""",
    'setup': """
        SNORLAX    Leftovers      Curse, Body Slam, Earthquake, Rest
        GYARADOS   Lum Berry      Dragon Dance, Earthquake, Body Slam, Surf
        SCIZOR     Silver Powder  Swords Dance, Steel Wing, Silver Wind, Aerial Ace
        ALAKAZAM   Twisted Spoon  Calm Mind, Psychic, Fire Punch, Recover
        SUICUNE    Mystic Water   Calm Mind, Surf, Ice Beam, Rest
        DRAGONITE  Dragon Fang    Dragon Dance, Earthquake, Aerial Ace, Fire Blast""",
    'status': """
        GENGAR     Spell Tag      Hypnosis, Thunderbolt, Will-O-Wisp, Psychic
        VENUSAUR   Miracle Seed   Sleep Powder, Giga Drain, Earthquake, Toxic
        STARMIE    Leftovers      Thunder Wave, Surf, Ice Beam, Recover
        PARASECT   Silver Powder  Spore, Giga Drain, Aerial Ace, Body Slam
        NINETALES  Charcoal       Will-O-Wisp, Flamethrower, Quick Attack, Toxic
        CROBAT     Sharp Beak     Toxic, Sludge Bomb, Aerial Ace, Shadow Ball""",
    'switching': """
        SKARMORY   Leftovers      Drill Peck, Steel Wing, Toxic, Rock Slide
        QUAGSIRE   Soft Sand      Earthquake, Surf, Ice Beam, Toxic
        LANTURN    Magnet         Thunderbolt, Surf, Ice Beam, Thunder Wave
        HOUNDOOM   Charcoal       Flamethrower, Crunch, Will-O-Wisp, Shadow Ball
        SNORLAX    Lum Berry      Body Slam, Earthquake, Shadow Ball, Rest
        DRAGONITE  Dragon Fang    Dragon Claw, Earthquake, Ice Beam, Thunder Wave""",
    'ground': """
        NIDOKING   Poison Barb    Earthquake, Ice Beam, Thunderbolt, Sludge Bomb
        RHYDON     Hard Stone     Earthquake, Rock Slide, Megahorn, Body Slam
        DONPHAN    Soft Sand      Earthquake, Rock Slide, Body Slam, Toxic
        PILOSWINE  NeverMeltIce   Earthquake, Ice Beam, Rock Slide, Body Slam
        QUAGSIRE   Leftovers      Earthquake, Surf, Ice Beam, Sludge Bomb
        DUGTRIO    Quick Claw     Earthquake, Rock Slide, Aerial Ace, Sludge Bomb""",
    'fighting': """
        MACHAMP    Black Belt     Cross Chop, Rock Slide, Earthquake, Body Slam
        HERACROSS  Silver Powder  Megahorn, Brick Break, Earthquake, Facade
        POLIWRATH  Mystic Water   Surf, Brick Break, Ice Beam, Hypnosis
        HITMONTOP  Leftovers      Brick Break, Earthquake, Toxic, Body Slam
        PRIMEAPE   Lum Berry      Cross Chop, Rock Slide, Earthquake, Aerial Ace
        HITMONCHAN Quick Claw     Sky Uppercut, Ice Punch, ThunderPunch, Fire Punch""",
}


def _key(name: str) -> str:
    return re.sub(r'[^A-Z0-9]', '', name.upper())


def _ids(header: str, prefix: str) -> dict[str, int]:
    return {_key(k[len(prefix):]): v for k, v in defines(f'include/constants/{header}.h').items() if k.startswith(prefix)}


SPECIES, MOVES, ITEMS = _ids('species', 'SPECIES_'), _ids('moves', 'MOVE_'), _ids('items', 'ITEM_')


def team(name: str) -> list[tuple[str, int, list[int]]]:
    """[(species name, item id, move ids)]"""
    out = []
    for line in TEAMS[name].strip().split('\n'):
        species, item, moves = re.fullmatch(r'\s*(\S+)\s+(.+?)\s{2,}(.+)', line).groups()
        out.append((species, ITEMS[_key(item)], [MOVES[_key(m)] for m in moves.split(', ')]))
    return out


def legal() -> list[str]:
    """What no POKeMON in this game could have: ['offense HERACROSS FACADE', ...]."""
    def data(name: str) -> str:
        return read(f'{GAME}/src/data/pokemon/{name}.h')

    learns: dict[str, set[str]] = {}
    for m in re.finditer(r's(\w+)LevelUpLearnset\[\] = \{(.*?)\};', data('level_up_learnsets'), re.S):
        learns.setdefault(_key(m[1]), set()).update(_key(x) for x in re.findall(r'MOVE_(\w+)', m[2]))
    for m in re.finditer(r'egg_moves\((\w+),(.*?)\)', data('egg_moves'), re.S):
        learns.setdefault(_key(m[1]), set()).update(_key(x) for x in re.findall(r'MOVE_(\w+)', m[2]))
    for name, move in (('tmhm_learnsets', r'TMHM\((?:TM|HM)\d+_(\w+)\)'), ('tutor_learnsets', r'(?:TUTOR\(|TUTOR_)?MOVE_(\w+)')):
        for part in re.split(r'\n\s*\[SPECIES_', data(name))[1:]:
            learns.setdefault(_key(part.split(']')[0]), set()).update(_key(x) for x in re.findall(move, part))
    before = {}
    for m in re.finditer(r'\[SPECIES_(\w+)\]\s*=\s*\{(.*?)\},?\n(?=\s*\[|\})', data('evolution'), re.S):
        before.update({_key(x): _key(m[1]) for x in re.findall(r'SPECIES_(\w+)', m[2])})
    names, wrong = {v: k for k, v in MOVES.items()}, []
    for t in TEAMS:
        for species, _, moves in team(t):
            family = [_key(species)]
            while family[-1] in before:
                family.append(before[family[-1]])
            wrong += [f'{t} {species} {names[m]}' for m in moves if not any(names[m] in learns.get(f, ()) for f in family)]
    return wrong


if __name__ == '__main__':
    print('\n'.join(legal()) or f'{len(TEAMS)} teams, every move legal')
