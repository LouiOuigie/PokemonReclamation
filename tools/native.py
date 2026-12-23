#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0", "numpy==2.3.5"]
# ///
"""native: PokemonTBD on the native engine (Gen1Recomp), one program.

    tools/native.py play [--new] [--scenario NAME]
                                          build the ROM, import it if it changed, launch the game
                                          (NAME: a scenario start, e.g. summons, sendoff, reclamation)
    tools/native.py build                 the ROM and its symbol file, from game/ in this worktree
    tools/native.py import [--force]      import the built ROM into the engine (about 25 s)
    tools/native.py run DRIVER [PHASE..]  play a driver (native/drivers/DRIVER.lua) off-screen
    tools/native.py suite [DRIVER..]      every driver, six at a time, the slowest first; one line each
    tools/native.py scenes [NAME..]       the scene checklist; with names, replay those scenes
    tools/native.py sheet DIR [OUT.png]   a driver's numbered screenshots in one picture
    tools/native.py film OUT.mp4 ITEM..   clips (frames folders) and 'card:TEXT' cards, with sound
    tools/native.py status                what is built, imported and pinned

The game is the ROM hack itself: `build` compiles game/ (through tools/reclamation.py), `import` has
the engine fork (gen1recomp/, branch pokemontbd) read that ROM through its symbol file, and the
mod in native/mod/ supplies what the ROM hack does in C. Nothing here touches another checkout:
ROMs stay in game/, imported data and saves in LOVE identities named pokemontbd-native*,
screenshots and clips in .tbd/native/.

Every launch except `play` is off-screen and never takes the keyboard.
"""
import argparse
import fcntl
import glob
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from typing import IO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'game')
ENGINE = os.path.join(ROOT, 'gen1recomp')
ROM = os.path.join(GAME, 'pokefirered.gba')
SYM = os.path.join(GAME, 'pokefirered.sym')
VANILLA_SYM = os.path.join(ROOT, '.tbd', 'vanilla.sym')
OUT = os.path.join(ROOT, '.tbd', 'native')
LOVE_DATA = os.path.expanduser('~/Library/Application Support/LOVE')
BASE = 'pokemontbd-native'           # the identity that holds the imported game
PLAY = 'pokemontbd-native-play'      # the player's own save
LOVE_APP = next((p for p in (os.path.join(ROOT, '.tbd/love/love.app'), '/Applications/love.app') if os.path.isdir(p)), None)
MOD = os.path.join(ROOT, 'native', 'mod')
DRIVERS = os.path.join(ROOT, 'native', 'drivers')
SCENES = os.path.join(ROOT, 'native', 'scenes.py')


def die(message: str):
    sys.exit(f'native: {message}')


def sha1(path: str) -> str:
    with open(path, 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()


def engine_commit() -> str:
    return subprocess.run(['git', '-C', ENGINE, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()


# ------------------------------------------------------------------ build and import

def build(quiet: bool = True) -> None:
    """game/pokefirered.gba and .sym, when a source file is newer than the ROM."""
    newest = 0.0
    for folder in ('src', 'data', 'include', 'graphics', 'sound', 'asm'):
        for base, _, files in os.walk(os.path.join(GAME, folder)):
            for name in files:
                newest = max(newest, os.path.getmtime(os.path.join(base, name)))
    if not (os.path.exists(ROM) and os.path.exists(SYM) and os.path.getmtime(ROM) >= newest):
        started = time.time()
        code = subprocess.call([os.path.join(ROOT, 'tools', 'reclamation.py'), 'build', '--quiet'])
        if code != 0:
            die('the ROM did not build (see the lines above)')
        print(f'built the ROM in {time.time() - started:.0f} s')
    constants()  # after the build, which writes some of the headers it reads (map_groups.h)


def constants() -> None:
    """native/mod/constants.lua: the ROM hack's flags, variables, items, species, moves, trainers,
    songs and specials by name, read from game's headers, so the mod never repeats a number."""
    headers = {'flags': 'flags.h', 'vars': 'vars.h', 'items': 'items.h', 'species': 'species.h', 'moves': 'moves.h',
               'trainers': 'opponents.h', 'songs': 'songs.h', 'maps': 'map_groups.h', 'heal_locations': 'heal_locations.h',
               'layouts': 'layouts.h', 'event_objects': 'event_objects.h'}
    out = os.path.join(MOD, 'constants.lua')
    sources = [os.path.join(GAME, 'include/constants', h) for h in headers.values()] + [os.path.join(GAME, 'data/specials.inc')]
    sources = [s for s in sources if os.path.exists(s)] + [os.path.join(GAME, 'data/event_scripts.s')]
    if os.path.exists(out) and os.path.getmtime(out) >= max(map(os.path.getmtime, sources + [__file__])):
        return
    known: dict[str, int] = {}
    tables: dict[str, dict[str, int]] = {}
    # Twice: a header may use a name from a later one (flags.h: SYS_FLAGS needs opponents.h's
    # MAX_TRAINERS_COUNT, and every badge, FLY and FLAG_SYS_* flag hangs off SYS_FLAGS).
    for kind, header in list(headers.items()) * 2:
        path = os.path.join(GAME, 'include/constants', header)
        if not os.path.exists(path):
            continue
        table = tables.setdefault(kind, {})
        text = re.sub(r'/\*.*?\*/', '', open(path, encoding='utf-8').read(), flags=re.S)
        for name, expression in re.findall(r'^#define[ \t]+(\w+)[ \t]+([^\n]+?)[ \t]*(?://.*)?$', text, re.M):
            expression = re.sub(r'\b([A-Za-z_]\w*)\b', lambda m: str(known.get(m[1], m[1])), expression)
            if re.fullmatch(r'[0-9A-Fa-fxX()+\-*/<>|& \t]+', expression):
                try:
                    known[name] = table[name] = int(eval(expression.replace('/', '//')))
                except Exception:
                    pass
        # A plain `enum { A, B, ... }` counts from 0 (heal_locations.h is generated that way).
        for body in re.findall(r'^enum\s*\{(.*?)\}', text, re.M | re.S):
            names = [n.strip() for n in re.sub(r'//[^\n]*', '', body).split(',') if n.strip()]
            if all(re.fullmatch(r'\w+', n) for n in names):
                for value, name in enumerate(names):
                    known[name] = table[name] = value
    # At the start of a line: `.macro def_special ptr` is not a special (it shifted every number by one).
    specials = re.findall(r'^\s*def_special (\w+)', open(os.path.join(GAME, 'data/specials.inc'), encoding='utf-8').read(), re.M)
    reset = re.search(r'^EventScript_ResetAllMapFlags::\n(.*?)^\tend$', open(sources[-1], encoding='utf-8').read(), re.M | re.S)[1]
    with open(out, 'w', encoding='utf-8') as f:
        f.write('-- Written by tools/native.py from game/include/constants. Do not edit.\nreturn {\n')
        for kind, table in tables.items():
            f.write(f'  {kind} = {{\n' + ''.join(f'    {name} = {value},\n' for name, value in table.items()) + '  },\n')
        f.write('  specials = {\n' + ''.join(f'    {name} = {i},\n' for i, name in enumerate(specials)) + '  },\n')
        # The flags a new game sets (the people and things hidden until the story shows them).
        f.write('  new_game_flags = {\n' + ''.join(f'    "{name}",\n' for name in re.findall(r'setflag (\w+)', reset)) + '  },\n}\n')


def vanilla_symbols() -> None:
    """pret's symbol table of unmodified FireRed: what the engine's addresses are translated from."""
    if os.path.exists(VANILLA_SYM) and os.path.getsize(VANILLA_SYM) > 0:
        return
    os.makedirs(os.path.dirname(VANILLA_SYM), exist_ok=True)
    remotes = subprocess.run(['git', '-C', GAME, 'remote'], capture_output=True, text=True).stdout.split()
    if 'pret' not in remotes:
        subprocess.check_call(['git', '-C', GAME, 'remote', 'add', 'pret', 'https://github.com/pret/pokefirered'])
    subprocess.check_call(['git', '-C', GAME, 'fetch', '--quiet', '--depth', '1', 'pret', 'symbols'])
    table = subprocess.run(['git', '-C', GAME, 'show', 'FETCH_HEAD:pokefirered.sym'], capture_output=True, text=True, check=True)
    with open(VANILLA_SYM, 'w') as f:
        f.write(table.stdout)


def launch_env(identity: str) -> dict[str, str]:
    return {'TBD_ROM_SYMBOLS': SYM, 'TBD_ROM_VANILLA_SYMBOLS': VANILLA_SYM, 'TBD_ROM_FILE': ROM, 'TBD_ROOT': ROOT,
            'POKEPORT_IDENTITY': identity, 'POKEPORT_VERSION': 'firered'}


def offscreen(env: dict[str, str], log: str) -> None:
    """Run LOVE without a visible window and without taking the keyboard, and wait for it."""
    if not LOVE_APP:
        die('LOVE 11.5 not found: unpack love.app into .tbd/love/ (HANDOFF.md)')
    if os.path.exists(log):
        os.remove(log)  # `open` appends
    run_id = f'TBD_RUN={os.getpid()}-{time.time_ns()}'
    command = ['open', '-n', '-g', '-j', '-W', '-a', LOVE_APP, '--stdout', log, '--stderr', log, '--env', run_id]
    for key, value in ({'SDL_MAC_BACKGROUND_APP': '1', 'POKEPORT_BACKGROUND': '1'} | env).items():
        command += ['--env', f'{key}={value}']
    try:
        subprocess.call(command + ['--args', ENGINE], timeout=int(os.environ.get('TBD_TIMEOUT', '600')))
    except subprocess.TimeoutExpired:
        # `open` is not the game: find the game this call started by the id in its environment.
        for line in subprocess.run(['ps', '-axwwE', '-o', 'pid=,command='], capture_output=True, text=True).stdout.splitlines():
            if run_id in line and '/MacOS/love ' in line:
                os.kill(int(line.split()[0]), signal.SIGTERM)
        die(f'timed out, game stopped: {os.path.relpath(log, ROOT)}')


def stamp() -> str:
    # The engine's importer only (committed tree + uncommitted edits): a change elsewhere in the
    # engine does not need a new import.
    git = lambda *args: subprocess.run(['git', '-C', ENGINE, *args], capture_output=True, text=True).stdout
    importer = git('rev-parse', 'HEAD:src/import').strip() + hashlib.sha1(git('diff', 'HEAD', '--', 'src/import').encode()).hexdigest()[:8]
    return f'{sha1(ROM)} {sha1(SYM)} {importer}'


def import_rom(force: bool = False) -> IO[str]:
    """The engine's import of the built ROM, redone when the ROM, its symbols or the engine changed."""
    if not os.path.exists(ROM):
        die('no ROM yet: tools/native.py build')
    vanilla_symbols()
    folder = os.path.join(LOVE_DATA, BASE)
    mark = os.path.join(folder, 'tbd-import-stamp')
    # Several drivers may run at once on one imported cache. An import holds this lock alone; the
    # file returned shares it, and a caller keeps it for as long as its game runs, so that no import
    # rewrites the cache under a game.
    os.makedirs(OUT, exist_ok=True)
    lock = open(os.path.join(OUT, 'import.lock'), 'w')
    fcntl.flock(lock, fcntl.LOCK_SH)
    if not force and os.path.exists(mark) and open(mark).read() == stamp():
        return lock
    fcntl.flock(lock, fcntl.LOCK_EX)  # waits for running games; another import may have finished by then
    if not force and os.path.exists(mark) and open(mark).read() == stamp():
        fcntl.flock(lock, fcntl.LOCK_SH)
        return lock
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    log = os.path.join(OUT, 'import.log')
    started = time.time()
    offscreen(launch_env(BASE) | {'POKEPORT_IMPORT_ONLY': '1', 'POKEPORT_IMPORT_ROM': ROM}, log)
    text = open(log, encoding='utf-8', errors='replace').read() if os.path.exists(log) else ''
    failed = re.search(r'^\[error\] import failed.*$', text, re.M)
    if failed or not os.path.isdir(os.path.join(folder, 'firered', 'data')):
        die(f'the import failed: {failed[0] if failed else "no data written"}  ({os.path.relpath(log, ROOT)})')
    with open(mark, 'w') as f:
        f.write(stamp())
    print(f'imported the ROM in {time.time() - started:.0f} s')
    fcntl.flock(lock, fcntl.LOCK_SH)
    return lock


def identity(name: str, fresh: bool) -> str:
    """A LOVE identity that borrows the imported game by symlink and loads the mod."""
    folder = os.path.join(LOVE_DATA, name)
    if fresh:
        shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(os.path.join(folder, 'mods'), exist_ok=True)
    for link, target in ((os.path.join(folder, 'firered'), os.path.join(LOVE_DATA, BASE, 'firered')),
                         (os.path.join(folder, 'mods', 'pokemontbd'), MOD)):
        if os.path.islink(link):
            os.remove(link)
        os.symlink(target, link)
    return name


# ------------------------------------------------------------------ playing

def generate() -> None:
    """The mod's generated data: encounters by time of day, portraits, HeartGold songs (cached)."""
    for script in ('gen_encounters.py', 'gen_art.py', 'gen_music.py'):
        subprocess.check_call([os.path.join(ROOT, 'native', script)], stdout=subprocess.DEVNULL)


def play(new: bool, scenario: str = '') -> None:
    build()
    import_rom()
    generate()
    name = identity(PLAY, fresh=new or not os.path.isdir(os.path.join(LOVE_DATA, PLAY)))
    if scenario:  # the mod reads this once at launch and starts a new game in that scenario
        with open(os.path.join(LOVE_DATA, PLAY, 'scenario.txt'), 'w') as f:
            f.write(scenario)
    love = os.path.join(LOVE_APP, 'Contents/MacOS/love')
    os.execve(love, [love, ENGINE, '--game=firered'], os.environ | launch_env(name))


def run(driver: str, phases: list[str], speed: int = 20, variant: str = '') -> bool:
    """Play native/drivers/DRIVER.lua off-screen. A driver with phases (see its header: a line
    `-- phases: a b c`) is launched once per phase, each a new process on the same save."""
    script = os.path.join(DRIVERS, f'{driver}.lua')
    if not os.path.exists(script):
        die(f'no driver {script}')
    build()
    lock = import_rom()
    generate()
    declared = re.search(r'^-- phases: (.+)$', open(script, encoding='utf-8').read(), re.M)
    every = declared[1].split() if declared else ['only']
    tag = driver + (f'-{variant}' if variant else '')
    shots = os.path.join(OUT, tag)
    os.makedirs(shots, exist_ok=True)
    if not phases:  # a whole run: no pictures left from the last one
        for old in glob.glob(os.path.join(shots, '*.png')):
            os.remove(old)
    ok = True
    for phase in phases or every:
        name = identity(f'pokemontbd-native-test-{tag}', fresh=phase == every[0])
        log = os.path.join(shots, f'{phase}.log')
        started = time.time()
        offscreen(launch_env(name) | {'TBD_PHASE': phase, 'TBD_VARIANT': variant, 'POKEPORT_SHOT_DIR': shots,
                                      'POKEPORT_SPEED': str(speed), 'POKEPORT_DRIVER': script}, log)
        text = open(log, encoding='utf-8', errors='replace').read() if os.path.exists(log) else ''
        for line in text.splitlines():
            if re.match(r'(PASS|FAIL|NOTE|LUA ERROR|driver error)|.*stack traceback', line) or '[pokemontbd]' in line:
                print(line)
        passed = re.search(r'^PASS .* failures=0$', text, re.M) is not None
        print(f'== {tag} {phase}: {"ok" if passed else "FAILED"} in {time.time() - started:.0f} s  ({os.path.relpath(log, ROOT)})')
        ok = ok and passed
    lock.close()
    return ok


SKIP = {'lib', 'rec', 'film_reel'}   # helpers, and footage that is only for looking at
ONLY = {'scene_reclamation': ['theft', 'reclaim', 'restored']}  # `normal` is 25 minutes at real speed


def suite(drivers: list[str]) -> bool:
    """Every driver, each in its own process and save, six games at a time. The last run's times are
    kept, so that the slowest start first and the end is not one long driver alone."""
    build()
    import_rom().close()
    names = drivers or sorted({os.path.basename(f)[:-4] for f in glob.glob(os.path.join(DRIVERS, '*.lua'))} - SKIP)
    record = os.path.join(OUT, 'suite.json')
    times = json.load(open(record)) if os.path.exists(record) else {}
    names.sort(key=lambda n: -times.get(n, 1e9))  # never timed: first
    begun, failed = time.time(), []

    def one(name: str) -> None:
        started = time.time()
        done = subprocess.run([sys.executable, os.path.abspath(__file__), 'run', name, *ONLY.get(name, [])],
                              capture_output=True, text=True)
        times[name] = round(time.time() - started)
        print(f'{"ok    " if done.returncode == 0 else "FAILED"} {name:<24} {times[name]:>4} s', flush=True)
        if done.returncode:
            failed.append(name)
            print('\n'.join('       ' + line for line in (done.stdout + done.stderr).splitlines()
                            if re.match(r'FAIL|LUA|driver error|== .*FAILED|native:', line)), flush=True)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, names))
    json.dump(times, open(record, 'w'), indent=1)
    print(f'{len(names) - len(failed)} of {len(names)} drivers pass, {time.time() - begun:.0f} s'
          + (f'; failed: {" ".join(failed)}' if failed else ''))
    return not failed


def scenes(names: list[str]) -> bool:
    """The scene checklist (native/scenes.py): print it, or replay the named scenes' drivers."""
    spec = importlib.util.spec_from_file_location('scenes', SCENES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not names:
        for scene in module.SCENES:
            print(f"{scene['name']:<26} {scene['status']:<10} tools/native.py scenes {scene['name']}")
            print(f"{'':<26} {scene['what']}")
        return True
    ok = True
    for name in names:
        scene = next((s for s in module.SCENES if s['name'] == name), None) or die(f'no scene {name}')
        ok = run(scene['driver'], scene.get('phases', []), variant=scene.get('variant', '')) and ok
    return ok


# ------------------------------------------------------------------ evidence

def capture():
    """The picture and sound code (recomp/clip.py, recomp/mix.py), loaded as modules."""
    modules = []
    for name in ('clip', 'mix'):
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'recomp', f'{name}.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        modules.append(module)
    return modules


def film(out: str, items: list[str]) -> None:
    clip, mix = capture()
    for item in items:
        item = item.partition('@')[0]  # FOLDER@120-600: part of a recording
        log, track = os.path.join(item, 'audio.log'), os.path.join(item, 'audio.pcm')
        if not item.startswith('card:') and os.path.exists(log) and not (
                os.path.exists(track) and os.path.getmtime(track) > os.path.getmtime(log)):
            mix.mix(item)  # the clip's soundtrack, from what the engine played
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    clip.film(out, items)


def status() -> None:
    def git(folder: str) -> str:
        return subprocess.run(['git', '-C', folder, 'log', '-1', '--format=%h %ad %s', '--date=short'],
                              capture_output=True, text=True).stdout.strip()[:90]
    print('game   ', git(GAME))
    print('engine ', git(ENGINE))
    print('ROM    ', f'{time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(ROM)))}' if os.path.exists(ROM) else 'not built')
    mark = os.path.join(LOVE_DATA, BASE, 'tbd-import-stamp')
    print('import ', 'current' if os.path.exists(mark) and os.path.exists(ROM) and open(mark).read() == stamp() else 'stale or missing')
    print('LOVE   ', LOVE_APP or 'missing')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('build')
    commands.add_parser('status')
    p = commands.add_parser('import'); p.add_argument('--force', action='store_true')
    p = commands.add_parser('play'); p.add_argument('--new', action='store_true'); p.add_argument('--scenario', default='')
    p = commands.add_parser('run'); p.add_argument('driver'); p.add_argument('phases', nargs='*')
    p.add_argument('--speed', type=int, default=20); p.add_argument('--variant', default='')
    p = commands.add_parser('suite'); p.add_argument('drivers', nargs='*')
    p = commands.add_parser('scenes'); p.add_argument('names', nargs='*')
    p = commands.add_parser('sheet'); p.add_argument('folder'); p.add_argument('out', nargs='?')
    p = commands.add_parser('film'); p.add_argument('out'); p.add_argument('items', nargs='+')
    a = parser.parse_args()
    if a.command == 'build':
        build()
    elif a.command == 'import':
        build(); import_rom(a.force)
    elif a.command == 'play':
        play(a.new, a.scenario)
    elif a.command == 'run':
        sys.exit(0 if run(a.driver, a.phases, a.speed, a.variant) else 1)
    elif a.command == 'suite':
        sys.exit(0 if suite(a.drivers) else 1)
    elif a.command == 'scenes':
        sys.exit(0 if scenes(a.names) else 1)
    elif a.command == 'sheet':
        capture()[0].sheet(a.folder, a.out or os.path.join(a.folder, 'sheet.png'))
    elif a.command == 'film':
        film(a.out, a.items)
    elif a.command == 'status':
        status()


if __name__ == '__main__':
    main()
