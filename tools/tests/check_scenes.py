"""Every scene of ours that starts by itself, begun from every way into its map; and every story battle, lost.

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_scenes.py [ROM]              (about ten minutes, six emulators at once)
A scene moves the player by fixed steps, so one that begins where its author did not expect can walk them into a
wall for good: a blackout after the Mystery Egg once did (e9fe15a8b, issue #77).
1. Each `ON_FRAME` scene from each warp and map edge, and each step trigger from each side. Control must come back, on
   a tile the player can stand on, with a way out.
2. Each of those with a battle, lost with one sleeping POKeMON at 1 HP. The player must wake up somewhere sound; where
   the story has not moved on, going back must give the battle again, and winning it must be sound too.
The story's variable is set by hand and the flags around it are not, so a way in that the story never offers can fail:
those are listed in EXPECTED with the reason.
"""
import os
import re
import subprocess
import sys
from reclamation import ROOT, STATE_DIR, Emu, Grid, OUTDOORS, defines, emu_run_line, find_map, game, in_battle, map_name, map_table, read

WORKERS = 6
ROM = sys.argv[1] if len(sys.argv) > 1 else 'playtest'
CONST = defines('include/constants/vars.h')
FIRERED = 'ce6406d8c'                              # the commit this game was started from
CHANGED = {'PalletTown', 'IndigoPlateau_Exterior', 'IndigoPlateau_PokemonCenter_1F', 'PalletTown_ProfessorOaksLab',
           'PalletTown_PlayersHouse_1F', 'CeladonCity_Gym'}      # FireRed's maps with scenes of ours
SIDES = {'DOWN': (0, -1), 'UP': (0, 1), 'RIGHT': (-1, 0), 'LEFT': (1, 0)}      # to step this way onto it, stand there
EXPECTED = [  # map, script, way in, what is seen: why it is right
    (r'DragonShrine', r'Test', r'', 'control never came back'),                    # the quiz asks again after a wrong answer
    (r'IndigoPlateau_Exterior', r'Credits', r'', 'control never came back'),       # the credits roll, then the game restarts
    (r'MahoganyTown|PalletTown', r'Homecoming', r'', 'control never came back'),   # so do the homecoming's
    (r'\w+_MagnetTrainStation', r'Arrive', r'warp', 'on a solid tile'),            # only the train sets this variable
    (r'JohtoLeague_\w+Room', r'EnterRoom', r'warp 1', 'on a solid tile'),          # the far door leads on, never back
    (r'JohtoLeague_\w+Room', r'EnterRoom', r'warp 0', 'no way out'),               # shut until the battle is won
    (r'TinTower_1F', r'Scene', r'warp 2', 'on a solid tile'),                      # nobody is upstairs before this scene
]


def scripts(rec) -> str:
    path = game('data/maps', rec.name, 'scripts.inc')
    return read(path) if os.path.exists(path) else ''


def body(text: str, script: str) -> str:
    """The script with all it goes to or calls in the same file."""
    out, todo, seen = '', [script], set()
    while todo:
        name = todo.pop()
        if name in seen or name + '::' not in text:
            continue
        seen.add(name)
        part = re.split(r'\n\w+::', text[text.index(name + '::') + len(name) + 2:])[0]
        out += part
        todo += re.findall(r'(?:goto|call)\w*(?: [\w, ]+?)? (\w+_EventScript_\w+)', part)
    return out


def cases() -> list[tuple]:
    old = set(subprocess.run(['git', 'ls-tree', '--name-only', FIRERED, 'data/maps/'], cwd=ROOT, capture_output=True, text=True).stdout.split())
    out = []
    for rec in map_table():
        text = scripts(rec) if rec.group is not None and (f'data/maps/{rec.name}' not in old or rec.name in CHANGED) else ''
        if not text:
            continue
        g, ways = Grid.of(rec), []
        for i, w in enumerate(rec.json.get('warp_events', [])):
            for dy in (0, 1, -1):                    # out of doors the player has stepped off the door
                cell = (w['x'], w['y'] + dy)
                if g.free.get(cell) and (dy or rec.json.get('map_type') not in OUTDOORS):
                    ways.append((f'warp {i}', cell))
                    break
        ways += [(n, cells[len(cells) // 2]) for n, cells in g.exits().items() if 'edge' in n]
        for table in re.findall(r'map_script MAP_SCRIPT_ON_FRAME_TABLE, (\w+)', text):
            if table + '::' in text:
                rows = text[text.index(table + '::'):]
                for var, value, script in re.findall(r'map_script_2 (\w+), (\d+), (\w+)', rows[:rows.index('.2byte 0')]):
                    out += [(rec.name, '', var, int(value), script, way, cell) for way, cell in ways]
        for c in rec.json.get('coord_events', []):
            if c.get('type') == 'trigger' and str(c['var_value']).isdigit():
                for step, (dx, dy) in SIDES.items():
                    cell = (c['x'] + dx, c['y'] + dy)
                    if g.free.get(cell) and g.free.get((c['x'], c['y'])):
                        out.append((rec.name, step, c['var'], int(c['var_value']), c['script'], f"step {step} to ({c['x']}, {c['y']})", cell))
    return out


def work(me: int) -> int:
    emu = Emu(ROM)

    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, f'scenes{me}')

    def begin(case: tuple, again: bool = False) -> None:
        name, step, var, value, _, _, cell = case
        temporary = var.startswith('VAR_TEMP')
        if not temporary and not again:
            run(f'setvar {var} {value}')
        run(f'warp {name} {cell[0]} {cell[1]}')
        if temporary and not again:
            run(f'setvar {var} {value}')
        if step:
            run(f'press {step} 4 14', f'press {step} 12 20')
        run('frames 20')

    def settle(win: bool) -> tuple[bool, str]:
        """Through all that is said and fought. (Was there a battle?, what is wrong with where it ends)"""
        fought = False
        for n in range(420):
            if in_battle(emu):
                fought = True
                run('win 40000' if win else 'press A 4 26')
                continue
            if emu.in_overworld() and not emu.r8('sLockFieldControls'):
                run('frames 40')
                if emu.in_overworld() and not emu.r8('sLockFieldControls') and not in_battle(emu):
                    break
            run('press B 4 26' if n % 9 else 'press A 4 26')
        else:
            return fought, 'control never came back'
        g, at = Grid(find_map(map_name(*emu.player()[:2]))), emu.player()[2:]
        if not g.free.get(at):
            return fought, 'on a solid tile'
        return fought, '' if any(set(v) & g.reach([at]) for v in g.exits().values()) else 'no way out'

    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setvar VAR_RECLAMATION_SCENE 0')
    state, mon = os.path.join(STATE_DIR, f'check-scenes{me}.state'), emu.addr('gPlayerParty')
    emu.raw(f'savestate {state}')
    tried, bad, battles = 0, 0, set()

    def report(case: tuple, what: str, seen: str) -> None:
        nonlocal bad
        name, _, _, _, script, way, _ = case
        if seen and not any(re.fullmatch(m, name) and re.search(s + '$', script) and w in way and e == seen for m, s, w, e in EXPECTED):
            bad += 1
            print(f'FAILED {name} {script.split("EventScript_")[-1]}, {way}: {what}: {seen}; at {map_name(*emu.player()[:2])} {emu.player()[2:]}', flush=True)

    for case in cases()[me::WORKERS]:
        emu.raw(f'loadstate {state}')
        run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
        begin(case)
        report(case, 'played through', settle(True)[1])
        tried += 1
        name, step, var, value, script, _, _ = case
        if 'trainerbattle' not in body(scripts(find_map(name)), script) or (name, step, script) in battles:
            continue
        battles.add((name, step, script))
        emu.raw(f'loadstate {state}')
        begin(case)
        run(f'w16 {mon + 86:#x} 1', f'w32 {mon + 80:#x} 7', *(f'w16 {mon + 100 * i + 86:#x} 0' for i in range(1, 6)))
        fought, seen = settle(False)
        report(case, 'lost', seen)
        if not fought or seen or var.startswith('VAR_TEMP') or emu.var(CONST[var]) != value:
            continue                               # no battle this way, or a loss after which the story goes on
        run('setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
        for i in range(6):
            run(f'w16 {mon + 100 * i + 86:#x} {emu.r16(mon + 100 * i + 88)}', f'w32 {mon + 100 * i + 80:#x} 0')
        begin(case, again=True)
        fought, seen = settle(True)
        report(case, 'lost, then won', seen or ('' if fought else 'the battle does not come again'))
    emu.close()
    print(f'{"FAILED" if bad else "ok    "} part {me + 1} of {WORKERS}: {tried} ways into scenes, {len(battles)} battles lost, {bad} unexpected', flush=True)
    return bad


if len(sys.argv) > 2:
    raise SystemExit(bool(work(int(sys.argv[2]))))
parts = [subprocess.Popen(['uv', 'run', '--quiet', 'tools/reclamation.py', 'py', 'tools/tests/check_scenes.py', ROM, str(i)], cwd=ROOT) for i in range(WORKERS)]
raise SystemExit(any([p.wait() for p in parts]))
