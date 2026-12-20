"""Every Johto trainer with a VS Seeker rematch fields their own team in it, stronger than before.

    tools/tbd.py build-playtest route40
    tools/tbd.py py tools/tests/check_rematches.py [ROM]

Talks to every indoor and cave trainer of JOHTO, to the two Sailors of Routes 38 and 39 and to one trainer on either side of the table's 256th
row (the row number once did not fit its variable, and the last 64 trainers gave a KANTO trainer's
battle), with the VS Seeker's answer and the first battle's flag set in memory. Reads who the battle
is against and their team, and compares with trainer_parties.h. Exits 1 on a failure."""
import json, re, sys

import tbd

ROM = sys.argv[1] if len(sys.argv) > 1 else 'playtest'
REMATCHES = 0x63A                               # SaveBlock1.trainerRematches, by the person's local id
DIRS = {'UP': (0, 1), 'DOWN': (0, -1), 'LEFT': (1, 0), 'RIGHT': (-1, 0)}   # facing it from that side
CASES = [  # map, trainer's script, JOHTO badges, the player's starter where it matters
    ('Route30', 'Joey', 4), ('Route38', 'Harry', 4), ('Route39', 'Eugene', 4), ('Route39', 'Eugene', 8),
    ('Route40', 'Youngster', 5),
    # the indoor and cave trainers, whose scripts once never started the rematch (2026-12-16)
    *(('VioletCity_SproutTower_' + f, who, 8) for f, people in (('1F', ['Chow']), ('2F', ['Nico', 'Edmond']), ('3F', ['Jin', 'Troy', 'Neal'])) for who in people),
    *(('UnionCave_' + f, who, 8) for f, people in (('1F', ['Russell', 'Daniel', 'Larry', 'Bill', 'Ray']), ('B1F', ['Phillip', 'Leonard', 'Andrew', 'Calvin']),
                                                  ('B2F', ['Nick', 'Gwen', 'Emma'])) for who in people),
    *(('GoldenrodUnderground', who, 8) for who in ('Donald', 'Teru', 'Issac', 'Eric')),
    *(('EcruteakCity_DanceTheater', who, 8) for who in ('Naoko', 'Sayo', 'Zuki', 'Kuni', 'Miki')),
    *(('DragonsDen_B1F', who, 8) for who in ('Darin', 'Cara', 'Lea', 'Pia')),
    *(('VictoryRoad_Johto', who, 8) for who in ('Vince', 'Tessa', 'Rowan', 'Oswin', 'Marcus', 'Nadia', 'Oscar')),
    ('Route28', 'Corwin', 8), ('Route28', 'Sabine', 8), ('MtSilver_Exterior', 'Torin', 8),
    *(('MtSilver_1F', who, 8) for who in ('Bram', 'Ansel', 'Gideon')),
    *(('MtSilver_2F', who, 8) for who in ('Odette', 'Ysolde', 'Dorian')),
    # their team follows the player's first starter (VAR_STARTER_MON)
    *((m, who, 8, starter) for m, who in (('MtSilver_1F', 'Ansel'), ('MtSilver_2F', 'Dorian')) for starter in (1, 2)),
]


def constants(header, prefix):
    return {m[1]: int(m[2]) for m in re.finditer(rf'#define ({prefix}\w+)\s+(\d+)', tbd.read(tbd.game('include', 'constants', header)))}


def main():
    trainers, species = constants('opponents.h', 'TRAINER_'), constants('species.h', 'SPECIES_')
    trainer_name = {v: k for k, v in trainers.items()}
    species_name = {v: k[8:] for k, v in species.items()}
    parties, entries = tbd.read(tbd.game('src/data/trainer_parties.h')), tbd.read(tbd.game('src/data/trainers.h'))
    failed = 0
    for map_name, who, badges, *starter in CASES:
        people = json.loads(tbd.read(tbd.game('data/maps', map_name, 'map.json')))['object_events']
        local_id, person = [(i, o) for i, o in enumerate(people, 1) if (o.get('script') or '').endswith('_' + who)][0]
        scripts = tbd.read(tbd.game('data/maps', map_name, 'scripts.inc'))
        trainer = re.search(rf'_EventScript_{who}::\s+trainerbattle\w* (TRAINER_\w+)', scripts)[1]
        party = re.search(rf'\[{trainer}{"_" + ("", "SQUIRTLE", "CHARMANDER")[starter[0]] if starter else ""}\] = .*?\((sParty_\w+)\)', entries, re.S)[1]
        first = [(int(l), s) for l, s in re.findall(r'\.lvl = (\d+),\s*\.species = SPECIES_(\w+)',
                                                   re.search(rf'{party}\[\] = \{{(.*?)\n\}};', parties, re.S)[1])]
        emu = tbd.Emu(ROM if ROM.endswith('.gba') else tbd.debug_rom('playtest'))
        run = lambda line: tbd.emu_run_line(emu, line)
        run('frames 300')
        run(f'setvar VAR_STARTER_MON {starter[0] if starter else 0}')
        for b in range(1, 9):
            run(f"{'setflag' if b <= badges else 'clearflag'} FLAG_JOHTO_BADGE0{b}_GET")
        for line in ('setflag FLAG_CHEAT_REPEL', 'setflag FLAG_GOT_VS_SEEKER', f'setflag {trainer}'):
            run(line)
        grid = tbd.Grid.of(tbd.find_map(map_name))
        taken = {(o['x'], o['y']) for o in people}
        for key, (dx, dy) in DIRS.items():
            at = person['x'] + dx, person['y'] + dy
            if grid.free.get(at) and at not in taken and grid.elev[at] == grid.elev[person['x'], person['y']]:
                break
        run(f'warp {map_name} {at[0]} {at[1]}')
        run('frames 40')
        run(f"w8 {emu.r32('gSaveBlock1Ptr') + REMATCHES + local_id:#x} 1")
        run(f'press {key} 2 20')
        run('press A 4 60')
        run('mash B 12 90')
        run('frames 400')
        opponent = trainer_name.get(emu.r16('gTrainerBattleOpponent_A'), '?')
        team = [(m['level'], species_name[m['species']]) for m in emu.party('gEnemyParty', 6) if m['species']]
        emu.close()
        ok = opponent.startswith(trainer) and team and max(team)[0] > max(first)[0] and (not starter or [x for _, x in team] == [x for _, x in first])
        failed += not ok
        print(f"{'ok    ' if ok else 'FAILED'} {trainer} with {badges} badges: {opponent}; first {first}, rematch {team}")
    return 1 if failed else 0


sys.exit(main())
