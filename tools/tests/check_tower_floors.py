"""The Tin Tower, Olivine Lighthouse and Radio Tower show the floor you arrive on (the project owner, 2026-12-23).

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_tower_floors.py [ROM]
Players kept losing their way in all three (blind playtests, #77). Each floor is entered from the one below (or above) by
its real stairs, and a picture of its sign goes to .reclamation/floors/ to look at. No scene may start over the sign.
So does the Goldenrod Department Store's, which said "GOLDENROD CITY 1F" until 2026-12-23; now "GOLDENROD DEPT. 1F".
"""
import os
import sys
from reclamation import Grid, emu_run_line, find_map, open_target

TOWERS = {'OlivineLighthouse': [f'{n}F' for n in range(1, 7)], 'RadioTower': [f'{n}F' for n in range(1, 6)],
          'TinTower': [f'{n}F' for n in range(1, 10)] + ['Roof']}
STEP = {'UP': (0, 1), 'DOWN': (0, -1), 'LEFT': (1, 0), 'RIGHT': (-1, 0)}
bad = 0
os.makedirs('.reclamation/floors', exist_ok=True)
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'tower-floors')

    def here() -> tuple[int, int]:
        sb1 = emu.r32('gSaveBlock1Ptr')
        return emu.r8(sb1 + 4), emu.r8(sb1 + 5)

    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setvar VAR_MAP_SCENE_TIN_TOWER_1F 1',
        'setflag FLAG_RECEIVED_RAINBOW_WING')       # with it, 1F's ladder up is there
    for tower, floors in TOWERS.items():
        for i, floor in enumerate(floors):
            rec = find_map(f'{tower}_{floor}')
            want = 127 if floor == 'Roof' else i + 1
            arrived = False
            for came in (find_map(f'{tower}_{f}') for f in floors[max(i - 1, 0):i + 2] if f != floor):
                free = Grid.of(came).free
                for w in (w for w in came.json['warp_events'] if w['dest_map'] == rec.id):
                    for key, (dx, dy) in STEP.items():
                        if arrived or not free.get((w['x'] + dx, w['y'] + dy)):
                            continue
                        run(f'warp {came.name} {w["x"] + dx} {w["y"] + dy}', 'frames 200', f'press {key} 20 120')
                        if here() == (came.group, came.num):    # a side staircase wants one more push
                            run(f'press {key} 20 120')
                        arrived = here() == (rec.group, rec.num)
            run(f'shot .reclamation/floors/{rec.name}.png')
            shown = rec.json['show_map_name'] and rec.json['floor_number'] == want
            for _ in range(60):     # some floors take longer to fade in
                if emu.r8('sLockFieldControls'):
                    run('frames 2')
            busy = emu.r8('sLockFieldControls')
            ok = arrived and shown and not busy
            bad += not ok
            print('ok    ' if ok else 'FAILED', f'{rec.name}: by the stairs {arrived}, floor shown {shown}, scene {busy}')
    city, store = find_map('GoldenrodCity'), find_map('GoldenrodCity_DepartmentStore_1F')
    door = next(w for w in city.json['warp_events'] if w['dest_map'] == store.id)
    run(f'warp GoldenrodCity {door["x"]} {door["y"] + 1}', 'frames 200', 'press UP 20 120', f'shot .reclamation/floors/{store.name}.png')
    ok = here() == (store.group, store.num)
    bad += not ok
    print('ok    ' if ok else 'FAILED', f'{store.name}: by the front door {ok}')
sys.exit(bool(bad))
