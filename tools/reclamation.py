#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = ["pillow==13.0.0"]
# ///
"""reclamation: the Pokémon Reclamation project tool. One program, many subcommands.

    tools/reclamation.py -h                 list every subcommand
    tools/reclamation.py <command> -h       help for one

Needs uv (see README.md). The script requires Python 3.15 or newer and pins Pillow 13.0.0. uv fetches both.

Files: this one holds the commands and everything they share. Two parts load only when used:
tools/gen/AREA.py (one file of generators per map area, deleted when the area is finished, ADR
0005; gen/common.py holds what they share) and tools/crystal_music.py (the `music` converter).
They import what they need with `from reclamation import ...`.

Building
    build [--quiet] [make args]     build the ROM (takes the shared build lock)
    build-playtest [SCENARIO]       one ROM that opens SCENARIO (a debug start name) on launch; every
                                    other start is under Start -> Cheats -> Scenarios
    rebuild-all [NAME...]           every debug ROM, then the normal ROM; config.h always restored;
                                    saves kept (--fresh-saves clears the rebuilt ones)
    test                            compile and run tools/tests/*.c

Generating
    gen NAME|all [args]             map, tileset and sprite generators (gen list shows them)
    gen check [--keep]              run gen all twice in a throwaway copy; list files that drift
    encounters GSC FR LABEL         Johto wild table from Gold/Silver/Crystal
    render MAP [-o out.png]         render a FireRed map
    render-crystal ...              reference render of a Crystal map
    metatiles PRI SEC out.png       labelled metatile sheet
    seams [...]                     map-connection seam views
    music SONG.asm OUT.mid ...      Crystal music to MIDI

Looking things up
    mapinfo MAP                     a map's objects, warps, triggers, signs; undefined script labels
    crystal trainer NAME [--fr]     a Crystal trainer's team (optionally as FireRed C)
    crystal map MAP                 a Crystal map's people, warps, signs, items, trainers
    free-ids flags|vars|trainers [N]
    offsetof TYPE [FIELD...]        struct offsets/sizes as the game compiles them

Checking maps
    lint [MAP...|all]               doors without warps, no way out, people on solid tiles or in
                                    front of a PC or wall map, triggers you can walk around
                                    (default: the maps this project changed)
    compare MAP                     terrain against Crystal's map; renders/MAP_vs_crystal.png

Editing
    sub FILE OLD NEW [-n COUNT]     replace text that must occur exactly COUNT times
    py [-c CODE | FILE] [args]      run Python with `import reclamation` giving this file's functions

Playing
    play ROM [--fresh-save]         open a ROM in the mGBA app (keeps its save unless --fresh-save)
    play-stats LOG[:FIRST-LAST] ... compare recorded playtest calls, offline
    emu ...                         headless emulator: run inputs, screenshots, memory, save states
                                    (tools/reclamation.py emu -h)
    check ilex|ruins [--build]      emulator smoke tests on a fresh game (need mgba-src): Ilex Forest;
                                    the Kabuto puzzle solved by game input, its flag, the fall, Unown A-K

ROM names: a path, `release` (game/pokefirered.gba), `playtest` or a debug start name
(summons, sendoff, violetcity, azaleatown, ilexforest, route34, route37, ecruteakgym, route38, mtmortar, route40, darkcave, olivinegym,
route42, mahogany, mahoganygym, radiotower, whirlislands, tintower, icepath, blackthorn, route45, route27, victoryroad, league, reclamation, magnettrain, rainbowwing, hooh, celebi, masters, masterselite, mtsilver, oak ->
roms/pokefirered-debug-NAME.gba).
"""
import argparse, collections, difflib, functools, glob, hashlib, importlib, inspect, json, os, re, shutil, struct
import subprocess, sys, tempfile, time

# This file runs as __main__; registering it as `reclamation` lets tools/gen/*.py, tools/crystal_music.py
# and `reclamation.py py` scripts `from reclamation import ...` without loading it a second time.
sys.modules.setdefault('reclamation', sys.modules[__name__])

from collections.abc import Callable, Iterable, Iterator, Sequence
from typing import IO, Any, NoReturn
lazy from PIL import Image, ImageDraw

# JSON documents (map.json, layouts.json, wild_encounters.json, music profiles, emu session files)
# are indexed several levels deep. Typing them as object would need an isinstance check at every
# step, so they are Any. The few other uses of Any are mixed-value records read by key; each
# carries a `# Any:` comment saying why.
Json = Any

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
GAME = os.path.join(ROOT, 'game')
RENDERS = os.path.join(ROOT, 'renders')         # previews (git-ignored)
ROMS = os.path.join(ROOT, 'roms')               # debug ROMs with their .sav and .sym (git-ignored)
STATE_DIR = os.path.join(ROOT, '.reclamation')          # git-ignored: logs, emulator sessions
MGBA_SRC = os.path.join(ROOT, 'mgba-src')
BUILD_LOCK = '/tmp/reclamation-build.lock'        # shared with any other build in this tree
ENV = os.environ.copy()
if sys.platform == 'darwin':
    ENV['PATH'] = '/opt/homebrew/bin:' + ENV.get('PATH', '')

DEBUG_STARTS = [('SUMMONS', 'summons'), ('SENDOFF', 'sendoff'), ('VIOLET_CITY', 'violetcity'), ('AZALEA_TOWN', 'azaleatown'),
                ('ILEX_FOREST', 'ilexforest'), ('ROUTE_34', 'route34'),
                ('ROUTE_37', 'route37'), ('ECRUTEAK_GYM', 'ecruteakgym'), ('ROUTE_38', 'route38'),
                ('MT_MORTAR', 'mtmortar'), ('ROUTE_40', 'route40'), ('DARK_CAVE', 'darkcave'), ('OLIVINE_GYM', 'olivinegym'),
                ('ROUTE_42', 'route42'), ('MAHOGANY', 'mahogany'), ('MAHOGANY_GYM', 'mahoganygym'), ('RADIO_TOWER', 'radiotower'), ('WHIRL_ISLANDS', 'whirlislands'), ('TIN_TOWER', 'tintower'), ('ICE_PATH', 'icepath'), ('BLACKTHORN', 'blackthorn'), ('ROUTE_45', 'route45'), ('ROUTE_27', 'route27'), ('VICTORY_ROAD', 'victoryroad'), ('LEAGUE', 'league'),
                ('RECLAMATION', 'reclamation'), ('MAGNET_TRAIN', 'magnettrain'), ('RAINBOW_WING', 'rainbowwing'), ('HO_OH', 'hooh'), ('CELEBI', 'celebi'), ('MASTERS_LEAGUE', 'masters'), ('MASTERS_ELITE_FOUR', 'masterselite'), ('MT_SILVER', 'mtsilver'), ('OAK', 'oak')]


class ToolError(Exception):
    pass


def die(msg: str) -> NoReturn:
    raise ToolError(msg)


def read(path: str) -> str:
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path: str, text: str) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def write_config(path: str, text: str) -> None:
    """Write config.h a second after the last build's objects. make (3.81 on macOS) compares
    whole seconds, so objects compiled in the same second as a switch of debug start count as
    up to date: a debug start_menu.o once went into the normal ROM (undefined OpenCheatsMenu)."""
    time.sleep(1.1)
    write(path, text)


def render_path(name: str) -> str:
    """Where a preview PNG goes: renders/NAME (git-ignored; created on first use)."""
    os.makedirs(RENDERS, exist_ok=True)
    return os.path.join(RENDERS, name)


def game(*p: str) -> str:
    return os.path.join(GAME, *p)


def generator(name: str) -> Callable[[Sequence[str]], int | None]:
    return getattr(importlib.import_module('gen.' + GENERATORS[name]), 'gen_' + name)


def cmd_gen(argv: list[str]) -> int:
    if not argv or argv[0] in ('-h', '--help', 'list'):
        print('usage: reclamation.py gen NAME [args] | gen all | gen check [--keep]\n\ngenerators:')
        for n in sorted(GENERATORS):
            doc = (generator(n).__doc__ or '').strip()
            print(f'  {n:18} {doc.splitlines()[0] if doc else ""}')
        return 0
    if argv[0] == 'check':
        return cmd_gen_check(argv[1:])
    if argv[0] == 'all':
        for n in GENERATORS:
            print(f'== gen {n}', flush=True)
            rc = generator(n)(GEN_ALL_ARGS.get(n, []))
            if rc:
                return rc
        return 0
    name = argv[0]
    if name not in GENERATORS:
        die(f'no generator {name!r}; `reclamation.py gen list` shows them')
    rc = generator(name)(argv[1:]) or 0
    if not rc and name not in ('tree_edges', 'hidden_items'):
        rc = generator('hidden_items')([]) or 0    # the generator has drawn its maps afresh: put these back,
        rc = rc or generator('tree_edges')([]) or 0    # and mend their edges again
    return rc


def _tree_hashes(top: str, skip: tuple[str, ...] = ('build', '.git')) -> dict[str, str]:
    out = {}
    for d, dirs, files in os.walk(top):
        dirs[:] = [x for x in dirs if x not in skip and not os.path.islink(os.path.join(d, x))]
        for f in files:
            path = os.path.join(d, f)
            if not os.path.islink(path):
                with open(path, 'rb') as fh:
                    out[os.path.relpath(path, top)] = hashlib.sha1(fh.read()).hexdigest()
    return out


def _diff_hashes(a: dict[str, str], b: dict[str, str]) -> list[str]:
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def cmd_gen_check(argv: list[str]) -> int:
    """Run `gen all` twice in a throwaway copy and list the files it changes. The copy starts from
    the working tree as it is now (uncommitted edits included), so an empty result means the
    generators reproduce the current files exactly; nothing in the real tree is written."""
    keep = '--keep' in argv
    tmp = tempfile.mkdtemp(prefix='reclamation-gen-check-')
    try:
        shutil.copytree(TOOLS, os.path.join(tmp, 'tools'), ignore=shutil.ignore_patterns('__pycache__'))
        subprocess.check_call(['cp', '-cR' if sys.platform == 'darwin' else '-R', GAME, os.path.join(tmp, 'game')])
        for ref in ('pokecrystal', 'pokegold'):         # read-only references
            os.symlink(os.path.join(ROOT, ref), os.path.join(tmp, ref))
        os.makedirs(os.path.join(tmp, '.reclamation'))
        game_copy = os.path.join(tmp, 'game')     # renders/ and other previews are not compared
        runs = [_tree_hashes(game_copy)]
        for i in (1, 2):
            print(f'== gen all in the copy (run {i} of 2)', flush=True)
            log = os.path.join(tmp, '.reclamation', f'gen-all-{i}.log')
            with open(log, 'w') as fh:
                rc = subprocess.run([sys.executable, os.path.join(tmp, 'tools', 'reclamation.py'), 'gen', 'all'],
                                    cwd=tmp, stdout=fh, stderr=subprocess.STDOUT,
                                    env={**ENV, 'RECLAMATION_PROJECT_MAPS': ','.join(sorted(project_maps()))}).returncode
            if rc:
                print(f'FAILED  gen all exited {rc}; last lines of the log:')
                print(''.join(open(log).readlines()[-15:]), end='')
                keep = True
                return 1
            runs.append(_tree_hashes(game_copy))
        drift = ['game/' + f for f in _diff_hashes(runs[0], runs[1])]
        unstable = ['game/' + f for f in _diff_hashes(runs[1], runs[2])]
        for f in drift:
            rel = f.removeprefix('game/')
            print(f'drift   {f}' + ('  (no longer written)' if rel not in runs[1] else '  (new)' if rel not in runs[0] else ''))
        for f in unstable:
            print(f'unstable {f}  (changed again on the second run)')
        if drift or unstable:
            keep = True
            print(f'{len(drift)} file(s) differ from the working tree, {len(unstable)} change between runs')
            return 1
        print('all generated files match the working tree, and a second run changes nothing')
        return 0
    finally:
        if keep:
            print(f'copy kept at {tmp} (compare with: diff -r {tmp}/game game)')
        else:
            shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------------------------
# Building

def _lock() -> None:
    while True:
        try:
            os.mkdir(BUILD_LOCK)
            return
        except FileExistsError:
            time.sleep(2)


def make(make_args: Sequence[str] = (), quiet: bool = False, log_name: str = 'build.log') -> tuple[int, str | None]:
    """Build under the shared lock. Returns (exit code, log path or None)."""
    os.makedirs(STATE_DIR, exist_ok=True)
    log = os.path.join(STATE_DIR, log_name) if quiet else None
    cmd = ['make', f'-j{os.cpu_count() or 8}'] + list(make_args)
    _lock()
    try:
        if quiet:
            with open(log, 'w') as f:
                rc = subprocess.call(cmd, cwd=GAME, env=ENV, stdout=f, stderr=subprocess.STDOUT)
        else:
            rc = subprocess.call(cmd, cwd=GAME, env=ENV)
    finally:
        os.rmdir(BUILD_LOCK)
    return rc, log


def summarize_log(log: str, limit: int = 25) -> list[str]:
    """The lines that matter in a build log: compiler errors, undefined references, make failures."""
    errors, undefined, seen = [], [], set()
    for line in read(log).splitlines():
        m = re.search(r"undefined reference to [`'](\w+)'", line)
        if m:
            if m.group(1) not in seen:
                seen.add(m.group(1))
                undefined.append(m.group(1))
            continue
        if re.search(r'\berror\b|Error \d|\*\*\*|No rule to make', line, re.I) and line not in seen:
            seen.add(line)
            errors.append(line.strip())
    out = errors[:limit]
    if len(errors) > limit:
        out.append(f'... {len(errors) - limit} more error lines')
    if undefined:
        out.append('undefined: ' + ', '.join(undefined))
    return out


def cmd_build(a: argparse.Namespace) -> int:
    rc, log = make(a.make_args, quiet=a.quiet)
    if rc == 0 and not a.make_args:
        write_syms(game('pokefirered.sym'))  # emu reads addresses from the .sym beside the ROM
    if a.quiet:
        print(f'build exit {rc}' + ('' if rc == 0 else f'  (full log: {os.path.relpath(log, ROOT)})'))
        for line in summarize_log(log):
            print('  ' + line)
        warnings = sorted({l.strip() for l in read(log).splitlines()
                           if 'warning:' in l and 'RWX permissions' not in l})
        if warnings:
            print(f'  {len(warnings)} warning line(s), e.g. {warnings[0]}')
    return rc


def rom_path(name: str) -> str:
    if os.path.exists(name):
        return os.path.abspath(name)
    if name == 'release':
        return game('pokefirered.gba')
    if name == 'playtest':
        return debug_rom('playtest')
    for _, n in DEBUG_STARTS:
        if name == n:
            return debug_rom(n)
    die(f'no ROM {name!r} (a path, release, or one of {", ".join(n for _, n in DEBUG_STARTS)})')


def debug_rom(name: str, ext: str = 'gba') -> str:
    """roms/pokefirered-debug-NAME.EXT (the .sav and .sym sit next to the ROM)."""
    return os.path.join(ROMS, f'pokefirered-debug-{name}.{ext}')


def write_syms(dest: str) -> None:
    """Symbol table of the ROM just built, for the emulator (debug ROMs move code around)."""
    out = subprocess.run(['arm-none-eabi-nm', game('pokefirered.elf')], env=ENV,
                         capture_output=True, text=True).stdout
    write(dest, out)


RELEASE_FILES = ('pokefirered.gba', 'pokefirered.elf', 'pokefirered.map', 'pokefirered.sym')


def keep_release() -> tuple[str, list[str]]:
    """Every build writes game/pokefirered.gba (where `release` points). Set the release
    files aside before debug builds; restore_release() puts them back if no release build replaced
    them, or removes a debug build's leftovers if there was no release before."""
    keep = os.path.join(STATE_DIR, 'release')
    shutil.rmtree(keep, ignore_errors=True)
    os.makedirs(keep)
    had = [f for f in RELEASE_FILES if os.path.exists(game(f))]
    for f in had:
        shutil.copy2(game(f), os.path.join(keep, f))
    return keep, had


def restore_release(keep: str, had: list[str]) -> None:
    for f in RELEASE_FILES:
        if f in had:
            shutil.copy2(os.path.join(keep, f), game(f))
        elif os.path.exists(game(f)):
            os.remove(game(f))


def cmd_rebuild_all(a: argparse.Namespace, *, playtest: bool = False) -> int:
    config = game('include', 'config.h')
    original = read(config)
    wanted = [(d, n) for d, n in DEBUG_STARTS if not a.names or n in a.names]
    if a.names and len(wanted) != len(a.names):
        die(f'unknown debug start in {a.names}; names are {[n for _, n in DEBUG_STARTS]}')
    on = [d for d, _ in DEBUG_STARTS if re.search(rf'^#define DEBUG_START_AT_{d}\s*$', original, re.M)]
    if on:
        die(f'config.h has {on} switched on; comment it out first so the normal ROM is right')
    auto_start = '//#define DEBUG_AUTO_START_SCENARIO\n'
    if auto_start[2:] in original.splitlines(keepends=True):
        die('config.h has DEBUG_AUTO_START_SCENARIO switched on; comment it out before building')
    config_for_build = original
    if playtest:
        if original.count(auto_start) != 1:
            die(f'config.h should contain exactly one line {auto_start.strip()!r}')
        config_for_build = original.replace(auto_start, auto_start[2:])

    failed = 0
    built = []
    keep, had = keep_release()
    try:
        for define, name in wanted:
            off = f'//#define DEBUG_START_AT_{define}\n'
            if original.count(off) != 1:
                die(f'config.h should contain exactly one line {off.strip()!r}')
            write_config(config, config_for_build.replace(off, off[2:]))
            if playtest:
                name = 'playtest'
            rc, log = make(quiet=True, log_name=f'build-{name}.log')
            if rc == 0:
                os.makedirs(ROMS, exist_ok=True)
                # a new file, not an overwrite: an mGBA app playing this ROM maps the old file
                # into memory, and rewriting it under the running game can crash it
                shutil.copy(game('pokefirered.gba'), debug_rom(name) + '.tmp')
                os.replace(debug_rom(name) + '.tmp', debug_rom(name))
                write_syms(debug_rom(name, 'sym'))
                built.append(name)
                print(f'ok      pokefirered-debug-{name}.gba')
            else:
                failed += 1
                print(f'FAILED  pokefirered-debug-{name}.gba  (log: {os.path.relpath(log, ROOT)})')
                for line in summarize_log(log, 8):
                    print('        ' + line)
                if not a.keep_going:
                    break
    finally:
        write_config(config, original)
    commented = len(re.findall(r'^//#define DEBUG_START_AT_', read(config), re.M))
    if commented != len(DEBUG_STARTS):
        print(f'WARNING config.h has {commented} commented debug starts, expected {len(DEBUG_STARTS)}')
        failed += 1
    release_ok = False
    if not a.no_release and not (failed and not a.keep_going):
        rc, log = make(quiet=True)
        if rc == 0:
            write_syms(game('pokefirered.sym'))
            release_ok = True
            print('ok      game/pokefirered.gba (normal ROM)')
        else:
            failed += 1
            print(f'FAILED  normal ROM (log: {os.path.relpath(log, ROOT)})')
            for line in summarize_log(log, 8):
                print('        ' + line)
    if not release_ok and wanted:
        restore_release(keep, had)
        print('kept    game/pokefirered.gba (the normal ROM from before)' if 'pokefirered.gba' in had
              else 'note    no normal ROM built (run without --no-release to build one)')
    shutil.rmtree(keep, ignore_errors=True)
    if a.fresh_saves:                       # only the ROMs rebuilt just now
        for name in built:
            sav = debug_rom(name, 'sav')
            if os.path.exists(sav):
                os.remove(sav)
                print(f'cleared pokefirered-debug-{name}.sav')
    return 1 if failed else 0


def cmd_build_playtest(a: argparse.Namespace) -> int:
    options = argparse.Namespace(names=[a.scenario], no_release=True, keep_going=False, fresh_saves=False)
    return cmd_rebuild_all(options, playtest=True)


def cmd_test(a: argparse.Namespace) -> int:
    tests = sorted(glob.glob(os.path.join(TOOLS, 'tests', '*.c')))
    failed = 0
    for src in tests:
        exe = os.path.join(tempfile.gettempdir(), 'reclamation-' + os.path.basename(src)[:-2])
        r = subprocess.run(['cc', '-Wall', '-Wno-unused-function', '-I', game('include'), '-o', exe, src],
                           capture_output=True, text=True)
        if r.returncode:
            failed += 1
            print(f'FAILED to compile {os.path.relpath(src, ROOT)}\n{r.stderr}')
            continue
        r = subprocess.run([exe], capture_output=True, text=True)
        status = 'ok    ' if r.returncode == 0 else 'FAILED'
        failed += r.returncode != 0
        print(f'{status} {os.path.relpath(src, ROOT)}: {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""}')
        if r.returncode:
            print(r.stdout + r.stderr)
    return 1 if failed else 0


# ---------------------------------------------------------------------------------------------
# Offline playtest comparisons

def play_stats(spec: str) -> dict[str, str]:
    """Summarize an inclusive range of calls from one supervisor log."""
    import datetime, shlex

    path = spec
    interval = ''
    if match := re.search(r':(\d+-\d+)$', spec):
        path, interval = spec[:match.start()], match[1]
    try:
        records = re.split(r'^### ', read(path), flags=re.M)[1:]
        first, last = map(int, interval.split('-')) if interval else (1, len(records))
        if not 1 <= first <= last <= len(records):
            die(f'{spec}: expected a nonempty range within {len(records)} calls')
        times = []
        seconds = 0.0
        requested = 0
        snapshots = {}
        for i in range(first, last + 1):
            header, line, output = records[i - 1].split('\n', 2)
            stamp, duration = header.split(' took ')
            times.append(datetime.datetime.fromisoformat(stamp))
            seconds += float(duration.removesuffix('s'))
            if not line.startswith('$ '):
                die(f'{path}: missing command at call {i}')
            command = line[2:]
            if command.startswith('tools/reclamation.py '):
                # Early players logged the shell command, including the session name.
                requested += sum(not arg.startswith('--') for arg in shlex.split(command)[4:])
            else:
                requested += len(command.split(' | '))
            for match in re.finditer(r'^> (state|bag)\n((?:  .*\n)+)', output, re.M):
                kind, text = match.groups()
                if text.startswith('  frame ' if kind == 'state' else '  ITEMS:'):
                    snapshots[kind] = (str(i), [line.strip() for line in text.splitlines()])
    except (OSError, ValueError) as err:
        die(f'{spec}: {err}')
    state_call, state = snapshots.get('state', ('unknown', []))
    bag_call, bag = snapshots.get('bag', ('unknown', []))
    metrics = {
        'calls': str(last - first + 1),
        'requested commands': str(requested),
        'logged runtime (s)': f'{seconds:.2f}',
        'first to last timestamp (s)': f'{(times[-1] - times[0]).total_seconds():g}',
        'last state call': state_call,
        'last bag call': bag_call,
    }
    if len(state) >= 4:
        metrics['map and position'], _, metrics['money'] = state[1].partition('  money ')
        metrics['badges'] = state[2].removeprefix('badges: ')
        for slot, mon in enumerate(state[4:], 1):
            metrics[f'party {slot}'] = ' '.join(mon.split())
    for pocket in bag:
        label, _, contents = pocket.partition(': ')
        metrics[label] = contents
    return metrics


def cmd_play_stats(a: argparse.Namespace) -> int:
    """Tab-separated columns, one per assignment. No emulator or save access."""
    columns = [play_stats(spec) for spec in a.logs]
    print('metric', *a.logs, sep='\t')
    for key in dict.fromkeys(k for col in columns for k in col):
        print(key, *(col.get(key) or 'unknown' for col in columns), sep='\t')
    return 0


# ---------------------------------------------------------------------------------------------
# The mGBA app

def cmd_play(a: argparse.Namespace) -> int:
    rom = rom_path(a.rom)
    base = rom[:-4]
    subprocess.call(['pkill', '-x', 'mGBA'])
    time.sleep(1)
    if a.fresh_save and os.path.exists(base + '.sav'):
        os.remove(base + '.sav')
    for png in glob.glob(base + '-*.png'):
        os.remove(png)
    subprocess.check_call(['open', '-g', '-a', 'mGBA', rom])
    print(f'opened {os.path.relpath(rom, ROOT)} in mGBA' + (' (fresh save)' if a.fresh_save else ''))
    return 0


# ---------------------------------------------------------------------------------------------
# C constants

_DEFINE_RE = re.compile(r'^[ \t]*#define[ \t]+(\w+)[ \t]+([^\n]*?)[ \t]*(?://.*)?$', re.M)


def defines(*rel_paths: str) -> dict[str, int | None]:
    """#define NAME VALUE from the given game headers, with values evaluated where possible."""
    raw = {}
    for rel in rel_paths:
        for name, value in _DEFINE_RE.findall(read(game(rel))):
            raw.setdefault(name, re.sub(r'/\*.*?\*/|//.*', '', value).strip())
    done = {}

    def ev(name: str, depth: int = 0) -> int | None:
        if name in done:
            return done[name]
        if depth > 50 or name not in raw:
            return None
        expr = raw[name]
        expr2 = re.sub(r'\b[A-Za-z_]\w*\b', lambda m: str(ev(m.group(0), depth + 1)) if ev(m.group(0), depth + 1) is not None else m.group(0), expr)
        try:
            v = int(eval(expr2.replace('/', '//'), {'__builtins__': {}}))
        except Exception:
            v = None
        done[name] = v
        return v

    return {n: ev(n) for n in raw}


# ---------------------------------------------------------------------------------------------
# Maps

class MapRecord:
    """One FireRed map: its directory under data/maps, its place in map_groups.json (the group and
    number the game uses, as in MAP_* constants and warps), and, each read when first used, its
    map.json, its layout (size, blocks, border, tilesets) and a renderer for its tilesets."""

    def __init__(self, name: str, group: int | None, num: int | None) -> None:
        self.name, self.group, self.num = name, group, num

    @functools.cached_property
    def json(self) -> Json:
        with open(game('data', 'maps', self.name, 'map.json')) as f:
            return json.load(f)

    @property
    def id(self) -> str | None:
        return self.json.get('id')

    @functools.cached_property
    def layout(self) -> Json:
        return layouts()[self.json['layout']]

    @property
    def w(self) -> int:
        return self.layout['width']

    @property
    def h(self) -> int:
        return self.layout['height']

    @property
    def bw(self) -> int:
        return self.layout['border_width']

    @property
    def bh(self) -> int:
        return self.layout['border_height']

    @functools.cached_property
    def blocks(self) -> tuple[int, ...]:
        return read_blocks(self.layout['blockdata_filepath'])

    @functools.cached_property
    def border(self) -> tuple[int, ...]:
        return read_blocks(self.layout['border_filepath'])

    @functools.cached_property
    def renderer(self) -> Renderer:
        dirs = tileset_dirs()
        return Renderer(Tileset(dirs[self.layout['primary_tileset']]), Tileset(dirs[self.layout['secondary_tileset']]))

    @property
    def conns(self) -> list[Json]:
        return self.json.get('connections') or []

    def own(self, x: int, y: int) -> int | None:
        return self.blocks[y * self.w + x] if 0 <= x < self.w and 0 <= y < self.h else None

    def view(self, x: int, y: int) -> tuple[int, str]:
        """Block drawn at local (x, y) while this map is the current map: (block, source)."""
        b = self.own(x, y)
        if b is not None:
            return b, 'map'
        if -MARGIN <= x <= self.w + MARGIN and -MARGIN <= y < self.h + MARGIN:   # inside the backup map
            for c in self.conns:
                o, off, d = find_map(c['map']), c['offset'], c['direction']
                if d == 'left' and -MARGIN <= x < 0:
                    s = o.own(o.w + x, y - off)
                elif d == 'right' and self.w <= x <= self.w + MARGIN:
                    s = o.own(x - self.w, y - off)
                elif d == 'up' and -MARGIN <= y < 0:
                    s = o.own(x - off, o.h + y)
                elif d == 'down' and self.h <= y < self.h + MARGIN:
                    s = o.own(x - off, y - self.h)
                else:
                    continue
                if s is not None:
                    return s, 'conn'
        return self.border[(x % self.bw) + (y % self.bh) * self.bw] | 0x400, 'border'

    def __repr__(self) -> str:
        return f'<map {self.name} {self.group}.{self.num}>'


@functools.cache
def layouts() -> dict[str, Json]:
    """Every layout in layouts.json with an id, by id. Read once per run."""
    with open(game('data', 'layouts', 'layouts.json')) as f:
        return {l['id']: l for l in json.load(f)['layouts'] if 'id' in l}


_MAP_TABLE = []


def map_table() -> list[MapRecord]:
    """Every map, in map_groups.json order, then any map directory that file does not list
    (group and num None). Read once per run."""
    if not _MAP_TABLE:
        groups = json.load(open(game('data', 'maps', 'map_groups.json')))
        listed = set()
        for g, gname in enumerate(groups['group_order']):
            for n, name in enumerate(groups[gname]):
                _MAP_TABLE.append(MapRecord(name, g, n))
                listed.add(name)
        for p in sorted(glob.glob(game('data', 'maps', '*', 'map.json'))):
            name = os.path.basename(os.path.dirname(p))
            if name not in listed:
                _MAP_TABLE.append(MapRecord(name, None, None))
    return _MAP_TABLE


def _loose(name: str) -> str:
    return re.sub(r'[^a-z0-9]', '', name.lower().removeprefix('map_'))


def find_map(token: str, what: str = 'map') -> MapRecord:
    """The map a name on the command line means: its directory (Route33), its MAP_ constant
    (MAP_ROUTE33), GROUP.NUM as the game numbers it (44.11), or a loose spelling (route_33)."""
    table = map_table()
    m = re.match(r'^(\d+)[.:](\d+)$', token)
    if m:
        g, n = int(m.group(1)), int(m.group(2))
        for r in table:
            if (r.group, r.num) == (g, n):
                return r
        die(f'no {what} {token!r}: map_groups.json has no group {g} map {n}')
    for r in table:
        if r.name == token:
            return r
    for r in table:
        if token in (r.id, r.json.get('name')):
            return r
    want = _loose(token)
    loose = [r for r in table if want in (_loose(r.name), _loose(r.id or ''))]
    if len(loose) == 1:
        return loose[0]
    if loose:
        die(f'{token!r} could be any of {[r.name for r in loose]}')
    close = difflib.get_close_matches(token, [r.name for r in table], n=3)
    die(f'no {what} {token!r}' + (f'; did you mean {", ".join(close)}?' if close else
                                  ' (use a data/maps directory name, a MAP_ constant or GROUP.NUM)'))


def map_name(group: int, num: int) -> str:
    """data/maps directory name of the map the game numbers group.num"""
    for r in map_table():
        if (r.group, r.num) == (group, num):
            return r.name
    return f'group {group} map {num}'


def defined_labels() -> set[str]:
    labels = set()
    files = glob.glob(game('data', '**', '*.inc'), recursive=True) + glob.glob(game('data', '*.s'))
    for p in files:
        labels.update(re.findall(r'^([A-Za-z_]\w*)::?', read(p), re.M))
    return labels


def cmd_mapinfo(a: argparse.Namespace) -> int:
    rec = find_map(a.map)
    key, d = rec.name, rec.json
    maps = {r.name: r.json for r in map_table()}
    by_id = {r.id: r.name for r in map_table()}
    print(f"{key}  ({d.get('id')})  layout {d.get('layout')}  music {d.get('music')}  "
          f"type {d.get('map_type')}  weather {d.get('weather')}")
    scripts = []
    obs = d.get('object_events', [])
    print(f'\nobjects ({len(obs)}):')
    for i, o in enumerate(obs, 1):
        script = o.get('script', '')
        scripts.append(script)
        extra = []
        if o.get('trainer_type') not in (None, 'TRAINER_TYPE_NONE', '0'):
            extra.append(f"{o['trainer_type']} sight {o.get('trainer_sight_or_berry_tree_id')}")
        if o.get('flag') not in (None, '0'):
            extra.append(o['flag'])
        print(f"  {i:2} {o.get('local_id', '-'):34} ({o.get('x'):>2},{o.get('y'):>2}) e{o.get('elevation')} "
              f"{o.get('graphics_id', '').replace('OBJ_EVENT_GFX_', '')} {o.get('movement_type', '').replace('MOVEMENT_TYPE_', '').lower()} "
              f"-> {script} {' '.join(extra)}")
    warps = d.get('warp_events', [])
    print(f'\nwarps ({len(warps)}):')
    for i, w in enumerate(warps):
        dest = w.get('dest_map')
        note = ''
        dk = by_id.get(dest)
        if dest != 'MAP_DYNAMIC' and dk is None:
            note = '  !! no such map'
        elif dk is not None:
            n = len(maps[dk].get('warp_events', []))
            try:
                if int(w.get('dest_warp_id')) >= n:
                    note = f'  !! {dk} has only {n} warps'
            except (TypeError, ValueError):
                pass
            if dk == key and str(w.get('dest_warp_id')) == str(i):
                note += '  (points at itself)'
        print(f"  {i:2} ({w.get('x'):>2},{w.get('y'):>2}) e{w.get('elevation')} -> {dest} warp {w.get('dest_warp_id')}{note}")
    coords = d.get('coord_events', [])
    print(f'\ntriggers ({len(coords)}):')
    for c in coords:
        scripts.append(c.get('script', ''))
        print(f"     ({c.get('x'):>2},{c.get('y'):>2}) {c.get('type', '')} {c.get('var', '')} == {c.get('var_value', '')} -> {c.get('script', '')}")
    bgs = d.get('bg_events', [])
    print(f'\nsigns/hidden ({len(bgs)}):')
    for b in bgs:
        what = b.get('script') or b.get('item') or ''
        if b.get('script'):
            scripts.append(b['script'])
        print(f"     ({b.get('x'):>2},{b.get('y'):>2}) {b.get('type', '')} {b.get('player_facing_dir', '')} -> {what}")
    conns = d.get('connections') or []
    if conns:
        print('\nconnections: ' + ', '.join(f"{c['direction']} {c['map']} {c['offset']:+}" for c in conns))
    labels = defined_labels()
    missing = sorted({s for s in scripts if s and s not in ('0', 'NULL', '0x0') and s not in labels})
    print('\nundefined script labels: ' + (', '.join(missing) if missing else 'none'))
    return 0


# ---------------------------------------------------------------------------------------------
# Lint: static map checks for the kinds of bug that used to reach play-testing (doors that don't
# open, no way out, people standing on furniture, triggers you can walk around)

MB_WARPS = set(range(0x60, 0x72))      # MB_CAVE_DOOR .. MB_UNION_ROOM_WARP: tiles a warp can fire on
MB_WARP_DOOR, MB_COUNTER = 0x69, 0x80
MB_USED_FROM_BELOW = {0x83: 'PC', 0x85: 'Town Map'}      # MB_PC, MB_REGION_MAP
OUTDOORS = ('MAP_TYPE_TOWN', 'MAP_TYPE_CITY', 'MAP_TYPE_ROUTE')
MB_JUMPS = {0x38: (1, 0), 0x39: (-1, 0), 0x3A: (0, -1), 0x3B: (0, 1)}   # MB_JUMP_EAST/WEST/NORTH/SOUTH
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))
SIDES = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}
# The General tileset's tree is two cells tall and its pieces overlap: a crown's lower part is drawn
# on the cell of the trunk above it. A piece above another is right if FireRed's own maps draw that
# pairing, or if it is one our generators draw (tools/gen/common.py Map.tree, which ends a tree
# with crown 00E/00F where FireRed uses a third, tip cell). Anything else is a half-drawn tree.
TREE_TOP_FREE = {0x00E, 0x00F}                  # a crown with sky above
TREE_TOP_OVER = {0x01C, 0x01D, 0x01E, 0x01F}    # a crown, with the trunk of the tree above in the same cell
TREE_BOT_CONT = {0x014, 0x015, 0x016, 0x017}    # a trunk whose cell continues into the crown below
TREE_BOT_END = {0x024, 0x025, 0x026, 0x027}     # a trunk standing on the ground
TREE_TILES = TREE_TOP_FREE | TREE_TOP_OVER | TREE_BOT_CONT | TREE_BOT_END


def tree_fits(a: int, b: int) -> bool:
    """May tile A sit directly above tile B, by the generators' way of drawing trees?"""
    if a in TREE_TOP_FREE | TREE_TOP_OVER:
        return b in TREE_BOT_CONT | TREE_BOT_END
    if a in TREE_BOT_CONT:
        return b in TREE_TOP_OVER
    return b not in TREE_BOT_CONT | TREE_BOT_END | TREE_TOP_OVER     # a is ground, or a trunk on the ground


def project_maps() -> set[str]:
    """Names of the maps this project added or changed (not FireRed's own)."""
    if os.environ.get('RECLAMATION_PROJECT_MAPS'):       # `gen check` runs in a copy that is not a Git checkout
        return set(os.environ['RECLAMATION_PROJECT_MAPS'].split(','))
    base = 'ce6406d8c2eaf46d543c8a2606de0c3cb1951982'    # last upstream FireRed commit before Pokémon Reclamation's first
    # The upstream commit has data/ at its root. Wrap its tree in game/ so Git
    # can compare against the working copy, including edits since the last commit.
    tree = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', base + '^{tree}'], text=True).strip()
    baseline = subprocess.check_output(['git', '-C', ROOT, 'mktree'], text=True,
                                       input=f'040000 tree {tree}\tgame\n').strip()
    diff = subprocess.run(['git', '-C', GAME, 'diff', '--relative', '--name-only', baseline, '--', 'data/maps', 'data/layouts'],
                          capture_output=True, text=True)
    if diff.returncode:
        die(f'Cannot compare maps with FireRed baseline {base[:9]}: {diff.stderr.strip()}\n'
            'To lint specific maps, run tools/reclamation.py lint Route35 Route35_GoldenrodGate Route35_NationalParkGate')
    changed = diff.stdout.split()
    changed += subprocess.run(['git', '-C', GAME, 'ls-files', '--others', '--exclude-standard', 'data/maps', 'data/layouts'],
                              capture_output=True, text=True, check=True).stdout.split()
    return {p.split('/')[2] for p in changed if p.count('/') >= 3}


@functools.cache
def firered_tree_pairs() -> set[tuple[int, int]]:
    """Every (tile, tile below it) with a tree piece in it that FireRed's untouched outdoor maps use."""
    ours, pairs = project_maps(), set()
    for rec in map_table():
        if rec.group is None or rec.name in ours or rec.layout['primary_tileset'] != 'gTileset_General':
            continue
        for y in range(rec.h - 1):
            for x in range(rec.w):
                a, b = rec.own(x, y) & 0x3FF, rec.own(x, y + 1) & 0x3FF
                if a in TREE_TILES or b in TREE_TILES:
                    pairs.add((a, b))
    return pairs


def cut_trees(rec: MapRecord, standable: set[tuple[int, int]]) -> list[str]:
    """Half trees the player can see: cells past the map's edge come from the neighbouring map or
    the border filler (rec.view), where most cut trees used to be. The screen shows 7 cells to
    each side of the player and 5 above and below, so a spot nobody can stand near is not judged."""
    if rec.layout['primary_tileset'] != 'gTileset_General':
        return []
    ok, out = firered_tree_pairs(), []
    for y in range(-1, rec.h):
        for x in range(rec.w):
            a, b = rec.view(x, y)[0] & 0x3FF, rec.view(x, y + 1)[0] & 0x3FF
            # pieces of the town's own tileset (640 and up: buildings, our added tiles) are not judged
            if ((a in TREE_TILES or b in TREE_TILES) and a < 640 and b < 640 and (a, b) not in ok and not tree_fits(a, b)
                    and any((x + dx, y + dy) in standable for dx in range(-7, 8) for dy in range(-5, 7))):
                out.append(f'cut tree at ({x}, {y}): tile {a:03X} above {b:03X} leaves half a tree')
    return out


# General's sea tiles and the sides their rocky lip runs along (the near bank, land to the south, has
# none in FireRed). Land beside water on a side without a lip looks like grass floating on the sea.
SEA_LIPS = {0x12B: '', 0x123: 'n', 0x122: 'nw', 0x121: 'ne', 0x12A: 'w', 0x129: 'w', 0x12C: 'e', 0x128: 'e',
            0x131: '', 0x130: ''}


def seam_shores(rec: MapRecord) -> list[str]:
    """Land (ground or trees) at the map's edge beside the next map's sea, where neither map draws the shore's lip
    (a generator sees only its own map; Cianwood's east edge against Route 41 once had none)."""
    if rec.layout['primary_tileset'] != 'gTileset_General':
        return []
    out = []
    for x in range(rec.w):
        for y in range(rec.h):
            b = rec.own(x, y)
            if not (b >> 12 == 3 or (b & 0x3FF) in TREE_TILES):   # land: ground or trees (not sea rocks)
                continue
            for dx, dy, side in ((1, 0, 'w'), (-1, 0, 'e'), (0, 1, 'n')):
                q = (x + dx, y + dy)
                if rec.own(*q) is not None:
                    continue
                v, src = rec.view(*q)
                if src != 'map' and v is not None and v >> 12 == 1 and (v & 0x3FF) in SEA_LIPS \
                        and side not in SEA_LIPS[v & 0x3FF]:
                    out.append(f'shore at ({x}, {y}): the sea at {q} in {src} has no lip facing this land')
    return out


# FireRed's cave rock (gTileset_Cave): tiles whose top is the light rock top, the edge of a mass of
# rock (rims, corners, the rock top itself) and ledges drawn on the light top. One alone in the
# floor shows as a light patch (Whirl Islands B1F once had a ledge end and a cliff piece like that).
CAVE_LIGHT_TOPS = {0x291, 0x299, 0x289, 0x292, 0x290, 0x29A, 0x298, 0x28A, 0x288, 0x29B, 0x29C, 0x2A3, 0x2A4,
                   0x2BE, 0x2BF, 0x2C2}


def cave_light_patches(rec: MapRecord) -> list[str]:
    if rec.layout.get('secondary_tileset') != 'gTileset_Cave':
        return []
    out = []
    for y in range(rec.h):
        for x in range(rec.w):
            if rec.own(x, y) & 0x3FF not in CAVE_LIGHT_TOPS:
                continue
            near = [rec.own(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
            if None not in near and not any(b & 0x3FF in CAVE_LIGHT_TOPS | {0x28E, 0x294} for b in near):   # + a ladder's top, a door
                out.append(f'light patch at ({x}, {y}): cave rock top {rec.own(x, y) & 0x3FF:03X} with no rock beside it')
    return out


# Lint problems that are on purpose: (map, pattern the problem text matches, why). An entry that
# matches nothing is itself reported, so this list cannot outlive what it excuses.
LINT_INTENDED = [
    ('SaffronCity', r'cut tree at|no other exit can be reached', "FireRed's own map (ours is only the station's door): its tree border, and its roads leave through gatehouses"),
    ('CeruleanCity', r'from warp 8 no other exit', "FireRed's own map: the fenced garden behind the BADGE man's house, entered only through it"),
    ('CinnabarIsland_Gym', r'cannot be reached from any exit', "FireRed's own quiz doors, opened by a right answer or a battle; BLAINE's room is behind the last"),
    ('PokemonMansion_B1F', r'cannot be reached from any exit', "FireRed's own barrier, opened by the statue's switch (check_mew.py walks it)"),
    ('SaffronCity_Gym', r'from warp 20 no other exit', "FireRed's own teleport pads: SABRINA's room is entered and left by its one pad"),
    ('PokemonLeague_(Lorelei|Bruno)sRoom', r'the row under the floor', "FireRed's own rooms: their scene walks the player in from the entry"),
    ('SeafoamIslands_B4F', r"floor at the map's edge", "FireRed's own map"),
    ('MtMoon_B2F', r'from warp 2 no other exit|light patch at \(12, 12\)', "FireRed's own map: the walled hall you come down into and leave by the same ladder, and its rock"),
    ('VictoryRoad_2F', r"floor at the map's edge|trigger VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER\d|light patch at", "FireRed's own map: its rock, and the switches the STRENGTH boulders press"),
    ('FuchsiaCity', r'from warp 8 no other exit', "FireRed's own map: the yard behind the fishing guru's house, entered only through it"),
    ('PalletTown', r'trigger VAR_TEMP_2 at \[\(13, 2\)\]', "FireRed's own: the sign lady's trigger beside the road north, not a gate"),
    ('BlackthornCity', r'cut tree at \((18|19|20|21), -1\)', "the Dragon's Den mound against the top edge: the border's trees stand whole behind it"),
    ('Route27', r'cut tree at \(\d+, 25\)', "the sea padding below Crystal's map (gen/route27.py SEA_PAD): the edge is further than the screen shows"),
    ('Route26', r'cut tree at \(\d+, 115\)', "the sea padding below Crystal's map (gen/route27.py SEA_PAD): the edge is further than the screen shows"),
    ('Route27', r'at \((58, 13|60, 12)\) cannot be reached', "behind Crystal's whirlpool (66,14), which HM09 calms: JOSE and TM22"),
    (r'JohtoLeague_\w+', r'warp 1 leads to JohtoLeague_\w+ \(6, 1[25]\), the row under the floor', "FireRed's League rooms: the player arrives in the entry and the room's script walks them in and shuts it"),
    ('IndigoPlateau_PokemonCenter_1F', r'object [68] \(0\) stands on a solid tile at \(2[23], 9\)', "FireRed's own unseen objects on the counter"),
    ('VictoryRoad_Johto', r'warp 9 leads out to Route23 \(15, 0\)', "Route 23's script draws the door there from the Theft on (its layout stays FireRed's)"),
    ('VictoryRoad_Johto', r'from warp 6 no other exit', "Crystal's layout: the top level's east pocket is entered over a one-way ledge and left by this ladder"),
    ('VictoryRoad_Johto', r'at \(4, 29\) cannot be reached', "Crystal's layout: TM26 is reached by falling through the pit on the top level"),
    ('Route45', r'from left edge \(MAP_ROUTE46\) no other exit', "Crystal's layout: the mountain road is one-way, down the ledges; from Route 46 only Route 45's foot is reached"),
    ('DarkCave_BlackthornEntrance', r'from warp 1 no other exit', "Crystal's layout: the Violet entrance's door leads up into a pocket below one-way ledges; the way through is down from Route 45"),
    ('MtMortar_1F_Outside', r'from warp [45] no other exit', "Crystal's layout: the two upper rooms (DAIKI, MIKA) are dead ends, entered and left by one ladder"),
    ('TheftShip_Cabin', r'door at \(2, 1\)', 'the cabin door is scenery: the theft cutscene never frees the player there'),
    ('OlivineCity', r'trigger VAR_MAP_SCENE_OLIVINE_CITY', "Crystal's own trigger spot; Silver's Gym scene is missed by walking south round the Good Rod house"),
    ('OlivineLighthouse_[2356]F', r'trigger VAR_TEMP_1', 'pits: falling through is the point, there is nothing to guard'),
    ('OlivineLighthouse_[35]F', r'no other exit', "Crystal's layout: a ladder pocket reached from the floor above"),
    ('MtSilver_ItemRooms', r'no other exit', "Crystal's layout: two separate item rooms on one map, each entered and left by its one door"),
    ('BirthIsland_Exterior', r'object 2 .* solid tile', "FireRed's own map: DEOXYS, hidden in the rock until the puzzle is solved, then flying down from there"),
    ('TeamRocketBase_B2F', r'from warp 3 no other exit', "Crystal's layout: the item room is reached only by the stairs from B3F"),
    ('GoldenrodUnderground_SwitchRooms', r'no other exit|cannot be reached',
     'the shutters are opened by the switches (C code, special UndergroundDrawDoors), which lint cannot read'),
    ('RadioTower_5F', r'no other exit', "Crystal's layout: the floor is two halves, each with its own stairs"),
    ('TinTower_1F', r'\((SUICUNE|RAIKOU|ENTEI)\) (stands on a solid tile|at \(9, 9\) cannot be reached)', "the beasts stand on the dais in the middle; run from, SUICUNE waits at its front edge (9,10)"),
    ('TinTower_5F', r'from warp [23] no other exit', "Crystal's layout: one-way gaps end at these two ladders, the way back down to 4F; tools/tests/check_tin_tower.py checks the whole climb"),
    ('TinTower_8F', r'from warp [45] no other exit', "Crystal's layout: pockets entered and left by one warp panel"),
    ('TinTower_Roof', r'\(HO_OH\) stands on a solid tile', "HO-OH waits out of sight over the ridge and flies down"),
    ('Route41', r'from warp [0-3] no other exit', "each Whirl Island is fenced by rocks and a whirlpool, which HM09 calms (C code, ADR 0008); lint reads it as solid"),
    ('WhirlIslands_NE', r'from warp [12] no other exit', "Crystal's layout: the ledges hop east only, so the two ladders' side has no way back to the cave mouth"),
    ('WhirlIslands_B2F', r'from warp 1 no other exit', "Crystal's layout: a walled item room reached only by its ladder from B1F"),
    # cut trees that `gen tree_edges` cannot mend: a whole tree needs two free rows at the edge
    ('Route29|Route35|RuinsOfAlph_Outside', r'cut tree at \(\d+, -1\): tile 01[45] above 04[456]', "a gatehouse's roof on the top row: the border's trees stand behind it"),
    ('Route34', r'cut tree at \(1[234], 49\)', "the path from the Ilex gate's door runs to the bottom edge"),
    ('VioletCity', r'cut tree at \((22|23|27), -1\)', "the Sprout Tower's roof is on row 1: no room for a tree between it and the border"),
    ('EcruteakCity', r'cut tree at \((2|3|7|34|35|36|37), -1\)', "the two towers' roofs are on row 1: no room for a tree between them and the border"),
    ('Route38', r'cut tree at \([45], -1\)', "SCHOOLBOY CHAD stands at (4, 1), under the corner"),
    ('Route42', r'cut tree at \((26|27), 17\)', "SUICUNE stands at (26, 16), at the bottom edge"),
]


@functools.cache
def tileset_attrs(sym: str) -> tuple[int, ...]:
    data = open(os.path.join(GAME, tileset_dirs()[sym], 'metatile_attributes.bin'), 'rb').read()
    return struct.unpack('<%dI' % (len(data) // 4), data)


FACES = {'FACE_UP': (0, -1), 'FACE_DOWN': (0, 1), 'FACE_LEFT': (-1, 0), 'FACE_RIGHT': (1, 0)}


class Grid:
    """A map's cells as the player meets them: behaviour, elevation, and where a step leads."""

    def __init__(self, rec: MapRecord) -> None:
        self.rec, self.w, self.h = rec, rec.w, rec.h
        pri, sec = tileset_attrs(rec.layout['primary_tileset']), tileset_attrs(rec.layout['secondary_tileset'])
        self.warps = {(w['x'], w['y']) for w in rec.json.get('warp_events', [])}
        self.mb, self.elev, self.free = {}, {}, {}
        for y in range(self.h):
            for x in range(self.w):
                b = rec.own(x, y)
                mid = b & 0x3FF
                attrs, i = (pri, mid) if mid < 640 else (sec, mid - 640)
                self.mb[x, y] = attrs[i] & 0x1FF if i < len(attrs) else 0
                self.elev[x, y] = b >> 12
                # Water counts as walkable (the player may have Surf); so does a warp tile.
                self.free[x, y] = not b & 0xC00 or (x, y) in self.warps
        # A door or shutter some script of this map opens (setmetatile X, Y, ID, FALSE) can be passed.
        scripts = game('data/maps', rec.name, 'scripts.inc')
        for x, y in re.findall(r'setmetatile (\d+), (\d+), \w+, (?:FALSE|0)\b', read(scripts) if os.path.exists(scripts) else ''):
            self.free[int(x), int(y)] = True

    @staticmethod
    def fires(rec: MapRecord, w: Json) -> bool:
        """Does stepping on this warp of REC take the player somewhere?"""
        return Grid.of(rec).mb.get((w['x'], w['y'])) in MB_WARPS

    @staticmethod
    @functools.cache
    def of(rec: MapRecord) -> 'Grid':
        return Grid(rec)

    def steps(self, x: int, y: int, avoid: set[tuple[int, int]] = frozenset()) -> Iterator[tuple[int, int]]:
        for dx, dy in STEPS:
            n = (x + dx, y + dy)
            if n in avoid or n not in self.free:
                continue
            if self.free[n]:
                yield n
            elif MB_JUMPS.get(self.mb[n]) == (dx, dy) and self.free.get((n[0] + dx, n[1] + dy)):
                yield n[0] + dx, n[1] + dy           # hop the ledge

    def reach(self, starts: Iterable[tuple[int, int]], avoid: set[tuple[int, int]] = frozenset()
              ) -> set[tuple[int, int]]:
        seen = {s for s in starts if s not in avoid}
        todo = list(seen)
        while todo:
            for n in self.steps(*todo.pop(), avoid):
                if n not in seen:
                    seen.add(n)
                    todo.append(n)
        return seen

    def exits(self) -> dict[str, list[tuple[int, int]]]:
        """Where the player can leave: each warp that fires, and each side with a map connection.
        (A warp on a plain tile is only a place to arrive.)"""
        out = {f'warp {i}': [(w['x'], w['y'])] for i, w in enumerate(self.rec.json.get('warp_events', []))
               if self.mb.get((w['x'], w['y'])) in MB_WARPS}
        for c in self.rec.conns:
            d = c['direction']
            edge = ([(x, 0) for x in range(self.w)] if d == 'up' else [(x, self.h - 1) for x in range(self.w)]
                    if d == 'down' else [(0, y) for y in range(self.h)] if d == 'left'
                    else [(self.w - 1, y) for y in range(self.h)] if d == 'right' else [])
            cells = [p for p in edge if self.free[p]]
            if cells:
                out[f'{d} edge ({c["map"]})'] = cells
        return out


PLAYER_IDS = ('LOCALID_PLAYER', 'OBJ_EVENT_ID_PLAYER')


def stuck_trigger_paths(rec: MapRecord, script: str, var: str) -> str | None:
    """A step trigger's script starts while the player's step is still finishing. If it ends without
    lock or lockall (which wait for the step), without moving the player and without changing the
    trigger's variable, the step never finishes and the trigger fires again every frame: the game
    freezes (the League door, a spent hideout camera and the Burned Tower's basement all did this).
    Returns the labels of one such path, or None.
    Follows goto and goto_if within the map's own scripts.inc; a call, or a jump out of the file
    (shared scripts), is taken to be fine."""
    path = game('data/maps', rec.name, 'scripts.inc')
    if not os.path.exists(path):
        return None
    blocks, name = {}, None
    for line in read(path).splitlines():
        line = line.split('@')[0].strip()
        m = re.match(r'^(\w+)::?$', line)
        if m:
            name = m.group(1)
            blocks[name] = []
        elif line and name:
            blocks[name].append(line)
    order = list(blocks)
    moves = {n for n, body in blocks.items() if any(re.match(r'(walk|jump|slide|ride|player_run|fly)', c)
                                                    and 'in_place' not in c for c in body)}

    def walk(label: str, trail: tuple[str, ...]) -> tuple[str, ...] | None:
        if label not in blocks or label in trail:
            return None
        trail += (label,)
        for cmd in blocks[label]:
            op, _, rest = cmd.partition(' ')
            args = [a.strip() for a in rest.split(',')]
            if op in ('setvar', 'addvar', 'subvar', 'copyvar') and args[0] == var:
                return None
            if op in ('lock', 'lockall', 'release', 'releaseall'):
                return None                  # lock waits for the step to finish; a release ends it
            if op.startswith('warp') or op in ('trainerbattle_no_intro', 'special', 'waitstate', 'call', 'call_if_eq',
                                               'call_if_set', 'call_if_unset', 'call_if_ne', 'call_if_lt', 'call_if_ge',
                                               'call_if_gt', 'call_if_le') or op.startswith('trainerbattle'):
                return None                  # leaves the map, or too much to follow: taken to be fine
            if op == 'applymovement' and args[0] in PLAYER_IDS and args[1] in moves:
                return None
            if op.startswith('goto_if'):
                found = walk(args[-1], trail)
                if found:
                    return found
            elif op == 'goto':
                return walk(args[0], trail)
            elif op in ('end', 'return'):
                return trail
        nxt = order.index(label) + 1          # falls through into the next label
        return walk(order[nxt], trail) if nxt < len(order) else trail

    found = walk(script, ())
    return ' -> '.join(found) if found else None



def lint_map(rec: MapRecord, by_id: dict[str, MapRecord]) -> list[str]:
    d, g = rec.json, Grid.of(rec)
    problems = []
    warps = d.get('warp_events', [])
    for i, w in enumerate(warps):
        p = (w['x'], w['y'])
        if p not in g.mb:
            problems.append(f'warp {i} at {p} is outside the map')
            continue
        if w['elevation'] not in (0, g.elev[p]) and g.elev[p] not in (0, 15):
            problems.append(f'warp {i} at {p} has elevation {w["elevation"]} but its tile has {g.elev[p]}: it never fires')
        dest = by_id.get(w['dest_map'])
        if w['dest_map'] != 'MAP_DYNAMIC' and dest is None:
            problems.append(f'warp {i} leads to {w["dest_map"]}, which does not exist')
        elif dest is not None and int(w['dest_warp_id']) >= len(dest.json.get('warp_events', [])):
            problems.append(f'warp {i} leads to {dest.name} warp {w["dest_warp_id"]}, which does not exist')
        elif (dest is not None and dest.json.get('map_type') in OUTDOORS and g.mb[p] in MB_WARPS
              and not Grid.fires(dest, dest.json['warp_events'][int(w['dest_warp_id'])])):
            v = dest.json['warp_events'][int(w['dest_warp_id'])]
            problems.append(f"warp {i} leads out to {dest.name} ({v['x']}, {v['y']}), but that tile is not a "
                            f'door or warp tile, so the player cannot come back in')
        # A building's way out is often three warps wide with the door mat on the middle one only.
        if (dest is not None and d.get('map_type') in OUTDOORS and dest.json.get('map_type') not in OUTDOORS
                and int(w['dest_warp_id']) < len(dest.json.get('warp_events', []))):
            v, gd = dest.json['warp_events'][int(w['dest_warp_id'])], Grid.of(dest)
            q = (v['x'], v['y'])
            if gd.mb.get(q) not in MB_WARPS and any(gd.mb.get((q[0] + dx, q[1])) == 0x65 for dx in (-1, 1)):
                problems.append(f'warp {i} leads to {dest.name} {q}, beside the door mat, not on it')
        if dest is not None and int(w['dest_warp_id']) < len(dest.json.get('warp_events', [])):
            v = dest.json['warp_events'][int(w['dest_warp_id'])]
            q = (v['x'], v['y'])       # the warehouse's back door once landed below the store's doormat
            gd = Grid.of(dest)         # (the row under a room's floor, where only its own door-mat sends the player)
            if (q in gd.mb and dest.own(*q) & 0xC00 and g.mb[p] not in (0x62, 0x63, 0x64, 0x65)   # not from an arrow warp
                    and not any(gd.free.get((q[0], y)) and (q[0], y) not in gd.warps for y in range(q[1] + 1, gd.h))):
                problems.append(f"warp {i} leads to {dest.name} ({v['x']}, {v['y']}), the row under the floor: the "
                                f'player lands outside the room')
    # A cave whose floor runs to the map's edge shows its border there. The Cave and Seafoam
    # tilesets' rock top (0x291) is as light as floor (Seafoam's is white), so the cave looks open.
    if (rec.layout.get('secondary_tileset') in ('gTileset_Cave', 'gTileset_SeafoamIslands')
            and 0x291 in {v & 0x3FF for v in rec.border}):
        edge = [q for q, ok in g.free.items() if ok and (q[0] in (0, g.w - 1) or q[1] in (0, g.h - 1))]
        if edge:
            problems.append(f"floor at the map's edge (e.g. {edge[0]}) with a rock-top border: the screen past "
                            f'the edge looks like open floor, not rock')
    signs = {(b['x'], b['y']) for b in d.get('bg_events', [])}
    for p, mb in g.mb.items():
        if mb == MB_WARP_DOOR and p not in g.warps and p not in signs:      # a sign on it: a locked door
            problems.append(f'door at {p} has no warp: it cannot be entered')

    exits = g.exits()
    reached = {name: g.reach(cells) for name, cells in exits.items()}
    if len(exits) > 1:
        for name, seen in reached.items():
            others = [o for o, cells in exits.items() if o != name and seen & set(cells)]
            if not others:
                problems.append(f'from {name} no other exit can be reached')
    anywhere = set().union(*reached.values()) if reached else set()
    for i, o in enumerate(d.get('object_events', []), 1):
        p = (o['x'], o['y'])
        what = f"object {i} ({o.get('graphics_id', '').replace('OBJ_EVENT_GFX_', '')})"
        if p not in g.mb:
            continue                         # FireRed itself places some cut trees in the next map
        # things that lie on a table or block the way on purpose may stand on solid tiles
        if not g.free[p] and not any(k in o.get('graphics_id', '') for k in ('ITEM_BALL', 'BOULDER', 'POKEDEX', 'CLIPBOARD')):
            problems.append(f'{what} stands on a solid tile at {p}')
        if g.mb.get((p[0], p[1] - 1)) in MB_USED_FROM_BELOW:
            problems.append(f'{what} at {p} stands in front of the {MB_USED_FROM_BELOW[g.mb[p[0], p[1] - 1]]}: '
                            'the player cannot use it')
        # removeobject hides it by setting its flag: with none it is back once it scrolls off screen
        if o.get('script') in ('EventScript_RockSmash', 'EventScript_CutTree') and o.get('flag') in (None, '0'):
            problems.append(f'{what} at {p} has no flag: once smashed or cut it comes back as soon as it is off screen')
        # The VS Seeker's table makes a trainer say yes; only their own script starts the rematch.
        talk = re.search(rf"^{re.escape(o.get('script') or '-')}::\n(.*?)(?=^\w+::|\Z)", read(game('data/maps', rec.name, 'scripts.inc')), re.S | re.M)
        fights = talk and re.search(r'\btrainerbattle_(?:single|double) (TRAINER_\w+)', talk[1])
        if fights and 'ShouldTryRematchBattle' not in talk[1] and re.search(rf'\{{\s*{fights[1]}\b', read(game('src/vs_seeker.c'))):
            problems.append(f'{what} at {p} answers the VS SEEKER but their script never starts the rematch')
        # The battle's end lets everyone go again: someone who looks around or wanders does so while still talking.
        after = talk and re.search(r'\btrainerbattle_no_intro .*\n(?!\s*lock\n\s*faceplayer\b)', talk[1])
        if after and not re.fullmatch('MOVEMENT_TYPE_(NONE|INVISIBLE|FACE_(UP|DOWN|LEFT|RIGHT))', o.get('movement_type', '')):
            problems.append(f'{what} at {p} turns away while talking after the battle: lock and faceplayer again after trainerbattle_no_intro')
        if o.get('script') in (None, '0x0', '0', 'NULL') or not anywhere:
            continue
        near = {(p[0] + dx * k, p[1] + dy * k) for dx, dy in STEPS for k in (1, 2)
                if k == 1 or g.mb.get((p[0] + dx, p[1] + dy)) == MB_COUNTER}
        if p not in anywhere and not near & anywhere:
            problems.append(f'{what} at {p} cannot be reached from any exit')
        # A trainer stays where the battle left them: where they stand, or as far along their line of
        # sight as they walked to meet the player. On the only cell between two exits they shut the
        # way (Victory Road's VINCE once did, on the way to the League; a walk lasts until the map reloads).
        if (o.get('trainer_type', 'TRAINER_TYPE_NONE') != 'TRAINER_TYPE_NONE' and o.get('flag') in (None, '0')
                and not re.search('WANDER|WALK', o.get('movement_type', ''))):
            faces = [v for k, v in FACES.items() if k in o.get('movement_type', '')] or list(STEPS)
            sight = int(o.get('trainer_sight_or_berry_tree_id') or 0)
            spots = {p: 'stands'}
            for dx, dy in faces:
                for k in range(1, sight):
                    q = (p[0] + dx * k, p[1] + dy * k)
                    if not g.free.get(q):
                        break
                    spots.setdefault(q, 'can walk')
            for q, how in spots.items():
                lost = [(name, n) for name, seen in reached.items() for n, cells in exits.items()
                        if n != name and seen & set(cells) and not g.reach(exits[name], avoid={q}) & set(cells)]
                if lost:
                    problems.append(f'{what} at {p} is a trainer who {how} on {q}, the only way from {lost[0][0]} '
                                    f'to {lost[0][1]}: after the battle the way is shut')
                    break
                # The same for what lies in a dead end (Mt. Mortar's RENA once stood on the one cell to KIYO).
                left = set().union(*(g.reach(cells, avoid={q}) for cells in exits.values()))
                shut = [(v['x'], v['y']) for v in d['object_events'] if v is not o and v.get('script') not in (None, '0x0', '0', 'NULL')
                        and any((v['x'] + dx, v['y'] + dy) in anywhere for dx, dy in STEPS)
                        and not any((v['x'] + dx, v['y'] + dy) in left for dx, dy in STEPS)]
                if shut and not lost:
                    problems.append(f'{what} at {p} is a trainer who {how} on {q}, the only way to whoever or '
                                    f'whatever is at {shut[0]}: after the battle it cannot be reached')
                    break
    # The next map's people are not loaded until the player crosses into it, so someone standing in
    # sight of the seam pops up out of nowhere. FireRed lists them in the neighbour's map too, as a
    # clone at the same spot past its edge. (Cut trees and rocks: FireRed leaves some of its own out.)
    for c in rec.conns:
        there = by_id.get(c['map'])
        if there is None or c['direction'] not in SIDES:
            continue
        off, (dx, dy) = int(c['offset']), SIDES[c['direction']]
        ox, oy = (off, -there.h if dy < 0 else g.h) if dy else (-there.w if dx < 0 else g.w, off)
        edge = [(x, y) for x, y in g.free if g.free[x, y] and ((dx and x == (0 if dx < 0 else g.w - 1))
                                                               or (dy and y == (0 if dy < 0 else g.h - 1)))]
        stand = [(x + dx, y + dy) for x, y in edge if Grid.of(there).free.get((x + dx - ox, y + dy - oy))]
        clones = {(o['x'] + ox, o['y'] + oy) for o in there.json.get('object_events', []) if o.get('type') == 'clone'}
        for i, o in enumerate(d.get('object_events', []), 1):
            p = (o['x'], o['y'])
            if (o.get('type') != 'clone' and o.get('flag') in (None, '0') and p not in clones
                    and not any(k in o['graphics_id'] for k in ('CUT_TREE', 'ROCK_SMASH', 'BOULDER'))
                    and any(abs(p[0] - x) <= 7 and abs(p[1] - y) <= 5 for x, y in stand)):
                problems.append(f"object {i} ({o['graphics_id'].replace('OBJ_EVENT_GFX_', '')}) at {p} is in sight of the "
                                f"seam with {there.name} and has no clone there: it appears only once the player crosses")
    triggers = collections.defaultdict(set)
    for c in d.get('coord_events', []):
        p = (c['x'], c['y'])
        if p in g.elev and c['elevation'] not in (0, g.elev[p]) and g.elev[p] not in (0, 15):
            problems.append(f'trigger {c["script"]} at {p} has elevation {c["elevation"]} but its tile has '
                            f'{g.elev[p]}: it never fires')
        if c.get('var') and c.get('script'):
            stuck = stuck_trigger_paths(rec, c['script'], c['var'])
            if stuck:
                problems.append(f"trigger {c['script']} at {p} can end without lock, moving the player or "
                                f"changing {c['var']}: it fires again every frame and the game freezes ({stuck})")
        # Triggers waiting on the same var value guard the same thing (Left/Mid/Right tiles of one gate).
        triggers[(c.get('var'), str(c.get('var_value'))) if c.get('var') else (c['script'], '')].add(p)
    for (script, _), cells in triggers.items():
        # A trigger that guards a way through splits the cells around it into sides that only
        # meet through it. If they all still meet with the trigger taken away, it can be bypassed.
        # People who stand still (like the officer beside his trigger) block the way round too.
        blocked = cells | {(o['x'], o['y']) for o in d.get('object_events', [])
                           if not re.search('WANDER|WALK', o.get('movement_type', ''))}
        around = {n for x, y in cells for n in g.steps(x, y) if n not in blocked}
        # People standing right behind the trigger are what blocks the way (sages who push you back).
        guarded = any(n in blocked - cells for x, y in cells for n in g.steps(x, y))
        if not guarded and len(around) > 1 and around <= g.reach([min(around)], avoid=blocked):
            problems.append(f'trigger {script} at {sorted(cells)} can be walked around')
    return problems + cut_trees(rec, anywhere or {p for p, f in g.free.items() if f}) + seam_shores(rec) + cave_light_patches(rec)


def cmd_lint(a: argparse.Namespace) -> int:
    table = map_table()
    by_id = {r.id: r for r in table if r.group is not None}
    if a.maps == ['all']:
        recs = [r for r in table if r.group is not None]
    elif a.maps:
        recs = [find_map(m) for m in a.maps]
    else:
        names = project_maps()
        recs = [r for r in table if r.group is not None and r.name in names]
    bad, used = 0, set()
    for rec in recs:
        for p in lint_map(rec, by_id):
            hit = [i for i, (m, pat, _) in enumerate(LINT_INTENDED) if re.fullmatch(m, rec.name) and re.search(pat, p)]
            used.update(hit)
            if not hit or a.intended:
                bad += not hit
                print(f'{rec.name}: {p}' + (f'   [intended: {LINT_INTENDED[hit[0]][2]}]' if hit else ''))
    names = {r.name for r in recs}
    for i, (m, pat, _) in enumerate(LINT_INTENDED):       # only judged when its map was linted
        if i not in used and any(re.fullmatch(m, n) for n in names):
            bad += 1
            print(f'LINT_INTENDED entry ({m!r}, {pat!r}) matches no problem any more: delete it from tools/reclamation.py')
    print(f'{bad} problem(s) in {len(recs)} map(s); {len(used)} kind(s) marked intended (--intended lists them)')
    return 1 if bad else 0


# ---------------------------------------------------------------------------------------------
# Crystal lookups

CRYSTAL = os.path.join(ROOT, 'pokecrystal')
CRYSTAL_NAME_FIXES = {  # Crystal constant -> FireRed constant (without prefix)
    'PSYCHIC_M': 'PSYCHIC', 'DOUBLESLAP': 'DOUBLE_SLAP', 'HI_JUMP_KICK': 'HI_JUMP_KICK',
    'SELFDESTRUCT': 'SELF_DESTRUCT', 'THUNDERPUNCH': 'THUNDER_PUNCH', 'THUNDERSHOCK': 'THUNDER_SHOCK',
    'DYNAMICPUNCH': 'DYNAMIC_PUNCH', 'SAND_ATTACK': 'SAND_ATTACK', 'SMOKESCREEN': 'SMOKESCREEN',
    'SOLARBEAM': 'SOLAR_BEAM', 'POISONPOWDER': 'POISON_POWDER', 'DRAGONBREATH': 'DRAGON_BREATH',
    'ANCIENTPOWER': 'ANCIENT_POWER', 'EXTREMESPEED': 'EXTREME_SPEED', 'FAINT_ATTACK': 'FAINT_ATTACK',
    'BUBBLEBEAM': 'BUBBLE_BEAM', 'SONICBOOM': 'SONIC_BOOM', 'VICEGRIP': 'VICE_GRIP',
    'FARFETCH_D': 'FARFETCHD', 'MR__MIME': 'MR_MIME',
}
CRYSTAL_TYPES = {'TRAINERTYPE_NORMAL': (False, False), 'TRAINERTYPE_ITEM': (True, False),
                 'TRAINERTYPE_MOVES': (False, True), 'TRAINERTYPE_ITEM_MOVES': (True, True)}


def crystal_parties() -> list[dict[str, Any]]:  # Any: mixed-type trainer/mon records (str, int, lists) read by key
    """Every Crystal trainer: dicts with group, class, index, name, type, mons."""
    out, group, cls, index = [], None, None, 0
    lines = read(os.path.join(CRYSTAL, 'data', 'trainers', 'parties.asm')).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^(\w+)Group:', line)
        if m:
            group = m.group(1)
        m = re.match(r'\s*;\s*([A-Z0-9_]+)\s*\((\d+)\)', line)
        if m:
            cls, index = m.group(1), int(m.group(2))
        m = re.match(r'\s*db\s+"([^"@]*)@",\s*(TRAINERTYPE_\w+)', line)
        if m:
            item, moves = CRYSTAL_TYPES[m.group(2)]
            t = {'group': group, 'class': cls, 'index': index, 'name': m.group(1), 'type': m.group(2), 'mons': []}
            i += 1
            while i < len(lines) and not re.match(r'\s*db\s+-1', lines[i]):
                v = [x.strip() for x in lines[i].split(';')[0].strip()[2:].split(',')] if lines[i].strip().startswith('db') else None
                if v:
                    mon = {'level': int(v[0]), 'species': v[1]}
                    rest = v[2:]
                    if item:
                        mon['item'], rest = rest[0], rest[1:]
                    if moves:
                        mon['moves'] = [x for x in rest[:4]]
                    t['mons'].append(mon)
                i += 1
            out.append(t)
        i += 1
    return out


def fr_const(prefix: str, crystal_name: str, known: set[str]) -> tuple[str, bool]:
    name = CRYSTAL_NAME_FIXES.get(crystal_name, crystal_name)
    c = f'{prefix}_{name}'
    return c, c in known


def cmd_crystal_trainer(a: argparse.Namespace) -> int:
    found = [t for t in crystal_parties() if t['name'].upper() == a.name.upper()
             and (not a.trainer_class or t['class'] == a.trainer_class.upper())]
    if not found:
        die(f'no Crystal trainer named {a.name!r}')
    known = set(defines('include/constants/species.h', 'include/constants/moves.h', 'include/constants/items.h'))
    for t in found:
        print(f"{t['class']} {t['name']} ({t['index']})  {t['type'].replace('TRAINERTYPE_', '').lower()}  group {t['group']}")
        for m in t['mons']:
            bits = [f"lv{m['level']:>3} {m['species']}"]
            if 'item' in m:
                bits.append(f"@{m['item']}")
            if 'moves' in m:
                bits.append('[' + ', '.join(x for x in m['moves'] if x != 'NO_MOVE') + ']')
            print('   ' + ' '.join(bits))
        if a.fr:
            has_item = any(m.get('item', 'NO_ITEM') != 'NO_ITEM' for m in t['mons'])
            has_moves = 'moves' in t['mons'][0] if t['mons'] else False
            kind = f"TrainerMon{'Item' if has_item else 'NoItem'}{'CustomMoves' if has_moves else 'DefaultMoves'}"
            words = [t['name']] if t['class'] == t['name'] else [t['class'], t['name']]
            label = 'sParty_' + ''.join(w.capitalize() for w in '_'.join(words).split('_'))
            print(f'\nstatic const struct {kind} {label}[] = {{')
            for m in t['mons']:
                sp, ok = fr_const('SPECIES', m['species'], known)
                print('    {')
                print(f'        .iv = {a.iv},')
                print(f"        .lvl = {m['level'] + a.bonus},")
                print(f'        .species = {sp},' + ('' if ok else '  // CHECK: not a FireRed constant'))
                if has_item:
                    it, ok = fr_const('ITEM', m.get('item', 'NO_ITEM').replace('NO_ITEM', 'NONE'), known)
                    print(f'        .heldItem = {it},' + ('' if ok else '  // CHECK: no such FireRed item'))
                if has_moves:
                    mv = []
                    for x in m['moves']:
                        c, ok = fr_const('MOVE', x.replace('NO_MOVE', 'NONE'), known)
                        mv.append(c + ('' if ok else ' /* CHECK */'))
                    print(f"        .moves = {{{', '.join(mv)}}},")
                print('    },')
            print('};\n')
    return 0


def crystal_map_file(name: str) -> str:
    cands = [name, name.replace('_', '')]
    for c in cands:
        p = os.path.join(CRYSTAL, 'maps', c + '.asm')
        if os.path.exists(p):
            return p
    loose = [f for f in os.listdir(os.path.join(CRYSTAL, 'maps'))
             if f.endswith('.asm') and f[:-4].lower() == name.replace('_', '').lower()]
    if loose:
        return os.path.join(CRYSTAL, 'maps', loose[0])
    die(f'no Crystal map {name!r} (names look like UnionCaveB1F, RuinsOfAlphOutside)')


def cmd_crystal_map(a: argparse.Namespace) -> int:
    p = crystal_map_file(a.map)
    text = read(p)
    print(os.path.relpath(p, ROOT))
    for kind in ('warp_event', 'coord_event', 'bg_event', 'object_event'):
        rows = re.findall(rf'^\s*{kind}\s+(.*)$', text, re.M)
        print(f'\n{kind}s ({len(rows)}):')
        for i, r in enumerate(rows):
            print(f'  {i:2} ' + re.sub(r'\s+', ' ', r.split(';')[0]).strip())
    trainers = re.findall(r'^\s*trainer\s+(\w+),\s*(\w+),\s*(\w+)', text, re.M)
    if trainers:
        print('\ntrainers: ' + ', '.join(f'{c} {n}' for c, n, _ in trainers))
    items = re.findall(r'^(\w+):\s*\n\s*itemball\s+([\w, ]+)', text, re.M)
    if items:
        print('item balls: ' + ', '.join(f'{it.strip()} ({lab})' for lab, it in items))
    hidden = re.findall(r'^(\w+):\s*\n\s*hiddenitem\s+(\w+)', text, re.M)
    if hidden:
        print('hidden items: ' + ', '.join(f'{it} ({lab})' for lab, it in hidden))
    if a.text:
        print()
        for lab, body in re.findall(r'^(\w+Text\w*):\s*\n((?:\s+(?:text|line|cont|para|done|text_ram|text_end|prompt)[^\n]*\n)+)', text, re.M):
            words = ' '.join(re.findall(r'"([^"]*)"', body))
            print(f'{lab}: {words}')
    return 0


# ---------------------------------------------------------------------------------------------
# Free ids

def _used_names(pattern: str) -> set[str]:
    used = set()
    for p in glob.glob(game('src', '**', '*.[ch]'), recursive=True) + glob.glob(game('include', '**', '*.h'), recursive=True) \
            + glob.glob(game('data', '**', '*.inc'), recursive=True) + glob.glob(game('data', '**', '*.json'), recursive=True) \
            + glob.glob(game('data', '*.s')):
        if p.endswith(('constants/flags.h', 'constants/vars.h')):
            continue
        used.update(re.findall(pattern, read(p)))
    return used


def cmd_free_ids(a: argparse.Namespace) -> int:
    if a.kind == 'trainers':
        d = defines('include/constants/opponents.h')
        n, cap, orig = d['NUM_TRAINERS'], d['TRAINERS_LIMIT'], d['MAX_TRAINERS_COUNT']
        print(f'next trainer id: {n}  (NUM_TRAINERS)')
        print(f'room left: {cap - n} of {cap} (TRAINERS_LIMIT); ids {orig}+ record defeat in extraTrainerFlags')
        return 0
    header = 'include/constants/flags.h' if a.kind == 'flags' else 'include/constants/vars.h'
    prefix = 'FLAG' if a.kind == 'flags' else 'VAR'
    d = defines(header)
    free = [(v, k) for k, v in d.items() if re.match(rf'^{prefix}_(0x[0-9A-Fa-f]+|UNUSED\w*)$', k) and v is not None]
    used = _used_names(rf'\b{prefix}_(?:0x[0-9A-Fa-f]+|UNUSED\w*)\b')
    taken = {v for k, v in d.items() if v is not None and k.startswith(prefix + '_') and not re.match(rf'^{prefix}_(0x[0-9A-Fa-f]+|UNUSED\w*)$', k)}
    free = sorted((v, k) for v, k in free if k not in used and v not in taken)
    if a.kind == 'flags':
        free = [(v, k) for v, k in free if v < d.get('TRAINER_FLAGS_START', 0x500) or v > d.get('TRAINER_FLAGS_END', 0x7FF)]
    print(f'{len(free)} free {a.kind}; the first {min(a.count, len(free))}:')
    for v, k in free[:a.count]:
        print(f'  0x{v:03X}  {k}')
    return 0


# ---------------------------------------------------------------------------------------------
# Editing

def sub(path: str, old: str, new: str, count: int = 1) -> None:
    """Replace OLD with NEW in PATH, insisting OLD occurs exactly COUNT times."""
    text = read(path)
    n = text.count(old)
    if n != count:
        die(f'{path}: expected {count} occurrence(s) of the old text, found {n}')
    write(path, text.replace(old, new))


def cmd_sub(a: argparse.Namespace) -> int:
    old = read(a.old) if a.files else a.old
    new = read(a.new) if a.files else a.new
    sub(a.file, old, new, a.count)
    print(f'{a.file}: replaced {a.count}')
    return 0


def cmd_py(argv: list[str]) -> int:
    if argv and argv[0] == '-c':
        g = {'__name__': '__main__', '__builtins__': __builtins__}
        sys.argv = ['-c'] + argv[2:]
        exec(compile(argv[1], '<reclamation py -c>', 'exec'), g)
        return 0
    if not argv or argv[0] in ('-h', '--help'):
        print('usage: reclamation.py py -c CODE [args] | FILE [args] | - [args]   (- reads the script from standard input)')
        return 0 if argv else 2
    sys.argv = list(argv)
    g = {'__name__': '__main__', '__file__': os.path.abspath(argv[0]), '__builtins__': __builtins__}
    exec(compile(sys.stdin.read() if argv[0] == '-' else read(argv[0]), argv[0], 'exec'), g)
    return 0


# ---------------------------------------------------------------------------------------------
# Struct layout, as the game is compiled: agbcc itself, so the answer matches the ROM
# (the modern ARM compiler lays some structs out differently, e.g. SaveBlock2.encryptionKey).

def offsetof(type_name: str, fields: Sequence[str] = ()) -> dict[str, int]:
    """{'sizeof': n, field: offset, ...} for a game type, computed by agbcc."""
    lines = ['#include "global.h"', '#include "global.fieldmap.h"', '#include "main.h"', '#include "battle.h"',
             f'char reclamation_sizeof[sizeof({type_name}) + 1];']
    for i, f in enumerate(fields):
        lines.append(f'char reclamation_f{i}[(int)&(({type_name} *)0)->{f} + 1];')
    # Match game/Makefile. Linux needs only ARM binutils, which don't include a preprocessor.
    preprocessor = ['arm-none-eabi-cpp'] if sys.platform == 'darwin' else ['cc', '-E']
    cpp = subprocess.run([*preprocessor, '-iquote', 'include', '-Wno-trigraphs', '-DFIRERED', '-DREVISION=0',
                          '-DENGLISH', '-DMODERN=0', '-I', 'tools/agbcc/include', '-I', 'tools/agbcc', '-nostdinc',
                          '-undef', '-std=gnu89', '-'], input='\n'.join(lines) + '\n', cwd=GAME, env=ENV,
                         capture_output=True, text=True)
    if cpp.returncode:
        die('preprocessor: ' + cpp.stderr.strip())
    cc = subprocess.run([game('tools', 'agbcc', 'bin', 'agbcc'), '-mthumb-interwork', '-O2', '-fhex-asm', '-o', '-', '-'],
                        input=cpp.stdout, cwd=GAME, env=ENV, capture_output=True, text=True)
    if cc.returncode or 'error' in cc.stderr.lower():
        die('agbcc: ' + ' '.join(l.strip() for l in cc.stderr.splitlines() if l.strip())[:400])
    sizes = {n: int(v) - 1 for n, v in re.findall(r'\.comm\s+(\w+),\s*\d+\s*@\s*(\d+)', cc.stdout)}
    if 'reclamation_sizeof' not in sizes or len(sizes) != len(fields) + 1:
        die('agbcc: ' + (cc.stderr.strip() or 'no answer (unknown type or field?)'))
    out = {'sizeof': sizes['reclamation_sizeof']}
    for i, f in enumerate(fields):
        out[f] = sizes[f'reclamation_f{i}']
    return out


def cmd_offsetof(a: argparse.Namespace) -> int:
    for k, v in offsetof(a.type, a.fields).items():
        print(f'{k:24} {v:6}  0x{v:X}')
    return 0


# ---------------------------------------------------------------------------------------------
# Headless emulator: reclamation-emu, a small C program on mGBA's core library (source: tools/reclamation-emu.c)

EMU_DIR = os.path.join(MGBA_SRC, 'build')
EMU_BIN = os.path.join(EMU_DIR, 'reclamation-emu')
EMU_SRC = os.path.join(TOOLS, 'reclamation-emu.c')               # the runner's C source (tracked)
EMU_SESSIONS = os.path.join(STATE_DIR, 'emu')
MGBA_CMAKE = ['-DCMAKE_BUILD_TYPE=Release', '-DBUILD_QT=OFF', '-DBUILD_SDL=OFF', '-DBUILD_STATIC=ON',
              '-DBUILD_SHARED=OFF', '-DBUILD_GL=OFF', '-DBUILD_GLES2=OFF', '-DBUILD_GLES3=OFF', '-DUSE_FFMPEG=OFF',
              '-DUSE_LUA=OFF', '-DUSE_SQLITE3=OFF', '-DUSE_ELF=OFF', '-DUSE_LIBZIP=OFF', '-DUSE_MINIZIP=OFF',
              '-DUSE_EDITLINE=OFF', '-DUSE_DISCORD_RPC=OFF', '-DM_CORE_GB=OFF', '-DUSE_EPOXY=OFF',
              '-DUSE_DEBUGGERS=OFF', '-DUSE_GDB_STUB=OFF', '-DUSE_PNG=ON', '-DUSE_ZLIB=ON', '-DENABLE_SCRIPTING=OFF',
              '-DCMAKE_POLICY_VERSION_MINIMUM=3.5']
if sys.platform == 'darwin':
    MGBA_CMAKE.append('-DPNG_PNG_INCLUDE_DIR=/opt/homebrew/include')
    EMU_FLAGS = ['-I/opt/homebrew/include', '-L/opt/homebrew/lib', '-framework', 'CoreFoundation', '-framework', 'Foundation']
else:
    EMU_FLAGS = ['-lm']


def emu_build(force: bool = False, quiet: bool = False) -> str:
    lib = os.path.join(EMU_DIR, 'libmgba.a')
    if not os.path.exists(lib):
        if not os.path.isdir(MGBA_SRC):
            die('mGBA source is missing: it goes in mgba-src (mGBA 0.10.5 from '
                'github.com/mgba-emu/mgba, git-ignored). Then run `reclamation.py emu build`.')
        os.makedirs(EMU_DIR, exist_ok=True)
        print('building libmgba (one time, about a minute)...', file=sys.stderr)
        subprocess.check_call(['cmake', '..'] + MGBA_CMAKE, cwd=EMU_DIR, env=ENV, stdout=subprocess.DEVNULL)
        subprocess.check_call(['make', '-j8', 'mgba'], cwd=EMU_DIR, env=ENV, stdout=subprocess.DEVNULL)
    with open(EMU_SRC, 'rb') as f:              # rebuild whenever tools/reclamation-emu.c changes
        digest = hashlib.sha1(f.read()).hexdigest()
    stamp = EMU_BIN + '.sha1'
    if not force and os.path.exists(EMU_BIN) and os.path.exists(stamp) and read(stamp) == digest:
        return EMU_BIN
    subprocess.check_call(['cc', '-O2', '-Wall', '-I', os.path.join(MGBA_SRC, 'include'), '-I', os.path.join(EMU_DIR, 'include'),
                           EMU_SRC, lib, *EMU_FLAGS, '-lpng', '-lz', '-o', EMU_BIN], env=ENV)
    write(stamp, digest)
    if not quiet:
        print(f'built {os.path.relpath(EMU_BIN, ROOT)}')
    return EMU_BIN


MP4_SRC = os.path.join(TOOLS, 'reclamation-mp4.swift')          # recording -> MP4, with macOS's AVFoundation
MP4_BIN = os.path.join(EMU_DIR, 'reclamation-mp4')
MP4_TIMEOUT = 60                                        # seconds per encode attempt
GBA_FRAME = 280896 / 16777216                            # seconds per GBA frame (about 1/59.73)
CLIP_EVERY = 2                                           # keep every 2nd frame: about 30 frames a second


def make_clip(raw: str, out: str) -> tuple[str, str]:
    """raw.rgb + raw.pcm (from reclamation-emu's `record`) -> out.mp4 (4x, with sound) and out.gif (2x, silent)."""
    with open(MP4_SRC, 'rb') as f:
        digest = hashlib.sha1(f.read()).hexdigest()
    if not (os.path.exists(MP4_BIN + '.sha1') and read(MP4_BIN + '.sha1') == digest):
        subprocess.check_call(['swiftc', '-O', MP4_SRC, '-o', MP4_BIN])   # a few seconds, once
        write(MP4_BIN + '.sha1', digest)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as tmp:
        encoded = os.path.join(tmp, 'clip.mp4')
        command = [MP4_BIN, raw, '240', '160', str(CLIP_EVERY), '4', encoded]
        for attempt in range(2):
            try:
                subprocess.check_call(command, stdout=subprocess.DEVNULL, timeout=MP4_TIMEOUT)
                break
            except subprocess.TimeoutExpired:
                if attempt:
                    die(f'MP4 encoder timed out twice. Raw recording kept at {raw}.rgb and {raw}.pcm')
                print(f'MP4 encoder timed out after {MP4_TIMEOUT}s. Retrying the recording.', file=sys.stderr)
        os.replace(encoded, out + '.mp4')
    data = open(raw + '.rgb', 'rb').read()
    size = 240 * 160 * 4
    frames = [Image.frombytes('RGBX', (240, 160), data[i:i + size]).convert('RGB').resize((480, 320), Image.NEAREST)
              for i in range(0, len(data), size)]
    # GIF delays are whole hundredths of a second: round the running time so the total stays exact.
    cs = [round(i * CLIP_EVERY * GBA_FRAME * 100) for i in range(len(frames) + 1)]
    frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], loop=0,
                   duration=[10 * (b - a) for a, b in zip(cs, cs[1:])])
    os.remove(raw + '.rgb')
    os.remove(raw + '.pcm')
    return out + '.mp4', out + '.gif'


class EmuError(ToolError):
    pass


def rom_symbols(rom: str) -> dict[str, list[int]]:
    """name -> addresses for a ROM, from the .sym beside it (`build` and `rebuild-all` write one per ROM).
    A name can have several: about 1300 static functions and variables share a name with another file's."""
    sym = rom[:-4] + '.sym'
    if not os.path.exists(sym):
        die(f'no {os.path.relpath(sym, ROOT)}: build that ROM with tools/reclamation.py build or rebuild-all')
    table = {}
    for line in read(sym).splitlines():
        parts = line.split()
        if len(parts) == 3:
            table.setdefault(parts[2], []).append(int(parts[0], 16))
    return table


# Offsets inside the game's structures (from `reclamation.py offsetof`; re-check if global.h changes).
SB1_POS, SB1_LOCATION, SB1_MONEY, SB1_FLAGS, SB1_VARS = 0x0, 0x4, 0x290, 0xEE0, 0x1000
SB1_EXTRA_TRAINER_FLAGS = 0x3A94
SB2_ENCRYPTION_KEY = 0xF20
MON_SIZE, MON_STATUS, MON_LEVEL, MON_HP = 100, 80, 84, 86
OBJECT_EVENT_SIZE, OBJECT_EVENT_COORDS, PLAYER_AVATAR_OBJECT_ID, MAIN_CALLBACK2 = 36, 16, 5, 4
MAP_OFFSET = 7
MAIN_STATE = 0x438  # gMain.state (include/main.h)
SUBSTRUCT_ORDERS = ['GAEM', 'GAME', 'GEAM', 'GEMA', 'GMAE', 'GMEA', 'AGEM', 'AGME', 'AEGM', 'AEMG', 'AMGE', 'AMEG',
                    'EGAM', 'EGMA', 'EAGM', 'EAMG', 'EMGA', 'EMAG', 'MGAE', 'MGEA', 'MAGE', 'MAEG', 'MEGA', 'MEAG']
KEYS = {'up': 'UP', 'down': 'DOWN', 'left': 'LEFT', 'right': 'RIGHT'}


def decode_text(b: bytes) -> str:
    out = []
    for c in b:
        if c == 0xFF:
            break
        if 0xBB <= c <= 0xD4:
            out.append(chr(ord('A') + c - 0xBB))
        elif 0xD5 <= c <= 0xEE:
            out.append(chr(ord('a') + c - 0xD5))
        elif 0xA1 <= c <= 0xAA:
            out.append(chr(ord('0') + c - 0xA1))
        else:
            out.append({0x00: ' ', 0xAB: '!', 0xAC: '?', 0xAD: '.', 0xAE: '-', 0xB4: "'", 0x1B: 'é'}.get(c, '?'))
    return ''.join(out)


class Emu:
    """One running reclamation-emu process. cmd() sends a protocol line and returns the reply after 'ok'."""

    def __init__(self, rom: str, sav: str | None = None) -> None:
        self.rom = rom_path(rom)
        self.syms = None
        self.shot_dir = os.path.join(STATE_DIR, 'shots')
        args = [emu_build(quiet=True), self.rom] + ([os.path.abspath(sav)] if sav else [])
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        ready = self.p.stdout.readline()
        if not ready.startswith('ok ready'):
            die(f'emulator did not start: {ready.strip()}')

    def close(self) -> None:
        if self.p.poll() is None:
            self.p.stdin.write('quit\n')
            self.p.stdin.flush()
            self.p.wait(timeout=10)

    def __enter__(self) -> Emu:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def raw(self, line: str) -> str:
        self.p.stdin.write(line + '\n')
        self.p.stdin.flush()
        reply = self.p.stdout.readline().strip()
        if not reply:
            die(f'emulator exited during {line!r}')
        if reply.startswith('err'):
            raise EmuError(f'{line}: {reply}')
        return reply[3:]

    # --- addresses and symbols
    def addr(self, token: str) -> int:
        """0x02024284, 33703556, gPlayerParty, gMain+4."""
        m = re.match(r'^([A-Za-z_]\w*)([+-](?:0x[0-9a-fA-F]+|\d+))?$', token)
        if not m:
            return int(token, 0)
        found = self.addrs(m.group(1))
        if len(found) > 1:
            die(f"{m.group(1)} names {len(found)} things (static, one per file): {', '.join(hex(x) for x in found)}; "
                'give the address instead')
        return found[0] + (int(m.group(2), 0) if m.group(2) else 0)

    def addrs(self, name: str) -> list[int]:
        """Every address with this name."""
        if self.syms is None:
            self.syms = rom_symbols(self.rom)
        if name not in self.syms:
            die(f'unknown symbol {name}')
        return self.syms[name]

    def r8(self, a: int | str) -> int:
        return int(self.raw(f'r8 {self.addr(str(a)) if isinstance(a, str) else a}').split()[0])

    def r16(self, a: int | str) -> int:
        return int(self.raw(f'r16 {self.addr(str(a)) if isinstance(a, str) else a}').split()[0])

    def r32(self, a: int | str) -> int:
        return int(self.raw(f'r32 {self.addr(str(a)) if isinstance(a, str) else a}').split()[0])

    def read(self, a: int | str, n: int) -> bytes:
        a = self.addr(a) if isinstance(a, str) else a
        return bytes.fromhex(self.raw(f'read {a} {n}').strip())

    def frame(self) -> int:
        return int(self.raw('frame'))

    # --- game knowledge
    def in_overworld(self) -> bool:
        return self.r32(self.addr('gMain') + MAIN_CALLBACK2) == (self.addr('CB2_Overworld') | 1)

    def player(self) -> tuple[int, int, int, int]:
        sb1 = self.r32('gSaveBlock1Ptr')
        loc = self.read(sb1 + SB1_LOCATION, 8)
        group, num = struct.unpack('<bb', loc[:2])
        oid = self.r8(self.addr('gPlayerAvatar') + PLAYER_AVATAR_OBJECT_ID)
        x, y = struct.unpack('<hh', self.read(self.addr('gObjectEvents') + oid * OBJECT_EVENT_SIZE + OBJECT_EVENT_COORDS, 4))
        return group, num, x - MAP_OFFSET, y - MAP_OFFSET

    def flag(self, fid: int) -> bool:
        sb1 = self.r32('gSaveBlock1Ptr')
        return bool(self.r8(sb1 + SB1_FLAGS + fid // 8) >> (fid % 8) & 1)

    def var(self, vid: int) -> int:
        sb1 = self.r32('gSaveBlock1Ptr')
        return self.r16(sb1 + SB1_VARS + (vid - 0x4000) * 2)

    def party(self, which: str = 'gPlayerParty', count: int | None = None) -> list[dict[str, Any]]:  # Any: mixed-type mon record (int, str, list[int]) read by key
        """Decoded mons of gPlayerParty, or of gEnemyParty with count=1 (the wild mon)."""
        count = self.r8('gPlayerPartyCount') if count is None else count
        base = self.addr(which)
        mons = []
        for i in range(min(count, 6)):
            for _ in range(10):     # the game decrypts a mon in place while it reads it, and a frame can end there
                b = self.read(base + i * MON_SIZE, MON_SIZE)
                pid, otid = struct.unpack('<II', b[:8])
                key = pid ^ otid
                sec = b''.join(struct.pack('<I', struct.unpack('<I', b[32 + j:36 + j])[0] ^ key) for j in range(0, 48, 4))
                if sum(struct.unpack('<24H', sec)) & 0xFFFF == struct.unpack('<H', b[28:30])[0]:    # its checksum
                    break
                self.raw('frames 1')
            order = SUBSTRUCT_ORDERS[pid % 24]
            g = sec[order.index('G') * 12:][:12]
            at = sec[order.index('A') * 12:][:12]
            species, item = struct.unpack('<HH', g[:4])
            moves = struct.unpack('<HHHH', at[:8])
            level, hp, maxhp = b[MON_LEVEL], *struct.unpack('<HH', b[MON_HP:MON_HP + 4])
            mons.append({'personality': pid, 'nickname': decode_text(b[8:18]), 'species': species, 'level': level,
                         'hp': hp, 'max_hp': maxhp, 'status': struct.unpack('<I', b[MON_STATUS:MON_STATUS + 4])[0],
                         'item': item, 'moves': [m for m in moves if m],
                         'pp': list(at[8:8 + sum(1 for m in moves if m)])})
        return mons


def _names(header: str, prefix: str) -> dict[int, str]:
    out = {}
    for k, v in defines(header).items():
        if k.startswith(prefix) and v is not None and v not in out:
            out[v] = k[len(prefix):]
    return out


def flag_address(emu: Emu, d: dict[str, int], name: str) -> tuple[int, int]:
    """The byte address and bit of a flag. A TRAINER_* name is that trainer's 'beaten' flag; trainers
    from MAX_TRAINERS_COUNT up keep theirs in SaveBlock1's extraTrainerFlags (battle_setup.c,
    HasTrainerBeenFought)."""
    sb1 = emu.r32('gSaveBlock1Ptr')
    if name.startswith('TRAINER_') and d[name] >= d['MAX_TRAINERS_COUNT']:
        fid = d[name] - d['MAX_TRAINERS_COUNT']
        return sb1 + SB1_EXTRA_TRAINER_FLAGS + fid // 8, fid % 8
    fid = d['TRAINER_FLAGS_START'] + d[name] if name.startswith('TRAINER_') else d[name]
    return sb1 + SB1_FLAGS + fid // 8, fid % 8


def game_state(emu: Emu, flags: Iterable[str] = (), vars_: Iterable[str] = (), var_match: str | None = None) -> dict[str, Any]:  # Any: mixed-type state record (ints, strs, lists, dicts) read by key and dumped as JSON
    fl = defines('include/constants/flags.h', 'include/constants/opponents.h')  # opponents.h: MAX_TRAINERS_COUNT, under SYS_FLAGS
    vr = defines('include/constants/vars.h')
    group, num, x, y = emu.player()
    sb1, sb2 = emu.r32('gSaveBlock1Ptr'), emu.r32('gSaveBlock2Ptr')
    money = emu.r32(sb1 + SB1_MONEY) ^ emu.r32(sb2 + SB2_ENCRYPTION_KEY)
    species = _names('include/constants/species.h', 'SPECIES_')
    moves = _names('include/constants/moves.h', 'MOVE_')
    items = _names('include/constants/items.h', 'ITEM_')
    st = {'frame': emu.frame(), 'overworld': emu.in_overworld(), 'map': map_name(group, num),
          'map_group': group, 'map_num': num, 'x': x, 'y': y, 'money': money, 'party': []}
    for m in emu.party():
        st['party'].append({'species': species.get(m['species'], m['species']), 'nickname': m['nickname'],
                            'level': m['level'], 'hp': f"{m['hp']}/{m['max_hp']}",
                            'item': items.get(m['item'], str(m['item'])) if m['item'] else None,
                            'moves': [moves.get(v, str(v)) for v in m['moves']]})
    st['kanto_badges'] = [i for i in range(1, 9) if fl.get(f'FLAG_BADGE0{i}_GET') is not None and emu.flag(fl[f'FLAG_BADGE0{i}_GET'])]
    st['johto_badges'] = [i for i in range(1, 9) if fl.get(f'FLAG_JOHTO_BADGE0{i}_GET') is not None and emu.flag(fl[f'FLAG_JOHTO_BADGE0{i}_GET'])]
    st['flags'] = {}
    for f in flags:
        if fl.get(f) is None:
            die(f'unknown flag {f}')
        a, bit = flag_address(emu, fl, f)
        st['flags'][f] = bool(emu.r8(a) >> bit & 1)
    st['vars'] = {}
    names = list(vars_)
    if var_match:
        names += sorted(k for k, v in vr.items() if re.search(var_match, k) and v is not None and 0x4000 <= v < 0x8000)
    for v in names:
        if vr.get(v) is None or not 0x4000 <= vr[v] < 0x8000:
            die(f'unknown or non-saved var {v}')
        st['vars'][v] = emu.var(vr[v])
    return st


def format_state(st: dict[str, Any]) -> str:  # Any: mixed-type state record (ints, strs, lists, dicts) read by key and dumped as JSON
    out = [f"frame {st['frame']}  {'overworld' if st['overworld'] else 'not in the overworld (menu, battle or script screen)'}"]
    out.append(f"map {st['map']} ({st['map_group']}.{st['map_num']})  x {st['x']} y {st['y']}  money {st['money']}")
    out.append(f"badges: Kanto {st['kanto_badges'] or 'none'}  Johto {st['johto_badges'] or 'none'}")
    out.append(f"party ({len(st['party'])}):")
    for m in st['party']:
        out.append(f"  {m['species']:12} lv{m['level']:>3}  hp {m['hp']:9} {('@' + m['item']) if m['item'] else ''}  "
              f"{', '.join(m['moves'])}" + (f"  \"{m['nickname']}\"" if m['nickname'].upper() != str(m['species']).replace('_', ' ') else ''))
    for k, v in st['flags'].items():
        out.append(f'  {k} = {v}')
    for k, v in st['vars'].items():
        out.append(f'  {k} = {v}')
    return '\n'.join(out)


EMU_HELP = """emulator commands (one per line in a script, or as arguments):
  frames N                   run N frames (60 = one second)
  press KEYS [HOLD] [AFTER]  press KEYS for HOLD frames (4), then wait AFTER frames (12); KEYS like A, START, UP, A+B
  hold KEYS | release KEYS   keep keys down across commands (release all)
  walk DIR [N]               walk N tiles up/down/left/right (stops early if blocked or at a door) and report the position
  warp MAP [X Y | WARP]      jump to MAP (RuinsOfAlph_Outside, MAP_RUINS_OF_ALPH_OUTSIDE or 44.16) at X Y,
                             or standing on its warp number WARP (default 0); must be in the overworld
  mash KEY N [GAP]           press KEY N times, GAP frames apart (20)
  boot [MAX]                 press through the intro, title and menus until the overworld (MAX presses, 400)
  until ADDR SIZE VALUE MAX  run until the SIZE-byte value at ADDR equals VALUE (MAX frames)
  wait battle-menu|move-menu [MAX]  run until the player's FIGHT/BAG menu (or move list) takes input;
                             battle text moves on by itself, so extra A presses would start the next turn
  shot [PATH]                screenshot (default .reclamation/shots/<session>-<frame>.png)
  read ADDR LEN | r8/r16/r32 ADDR | w8/w16/w32 ADDR VALUE   memory; ADDR may be a symbol (gPlayerParty+4)
  state                      decoded game state (map, position, party, money, badges)
  flag NAME | var NAME       one flag or var from flags.h / vars.h
  setflag NAME | clearflag NAME   set a flag (skip ahead in a story: a badge, an event; TRAINER_X: beaten)
  setvar NAME VALUE               set a saved var (0x4000-0x40FF), e.g. a map's scene
  win [MAX] [move N]              B through the text up to a battle, then FIGHT with the first move (or move N)
                                  each turn until it is over (with the 1-HIT KO cheat on)
  savestate PATH | loadstate PATH | savedata PATH | reset | frame
Lines starting with # are comments. Saved scenarios for features live in tools/scenarios/*.txt:
  tools/reclamation.py emu run route34 --script tools/scenarios/goldenrod-vs-seeker.txt --no-save --sheet
(--sheet puts every screenshot of the run into one numbered picture to look at.)
  clip | clip end            with --video: start the recording here instead of at the beginning,
                             and stop it here instead of at the end
--video records the run as .reclamation/clips/NAME.mp4 (4x, with sound) and NAME.gif (2x, silent), to show a
scene that moves; take shots and read state too, to check what the clip shows.
"""


def contact_sheet(shots: list[tuple[str, str]], out: str, cols: int = 4) -> str:
    """Screenshots side by side at 2x, each captioned with its number and the command before it."""
    w, h, cap = 480, 320, 14
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w, rows * (h + cap)), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, (path, before) in enumerate(shots):
        x, y = (i % cols) * w, (i // cols) * (h + cap)
        draw.text((x + 4, y + 1), f'{i + 1}. {before}'[:78], fill='black')
        sheet.paste(Image.open(path).convert('RGB').resize((w, h), Image.NEAREST), (x, y + cap))
    sheet.save(out)
    return out


def emu_run_line(emu: Emu, line: str, label: str = 'emu') -> str | None:
    """Run one command (protocol or macro). Returns the text to print."""
    parts = line.split()
    if not parts or parts[0].startswith('#'):
        return None
    c, args = parts[0].lower(), parts[1:]
    if c in ('read', 'r8', 'r16', 'r32', 'w8', 'w16', 'w32', 'until') and args:
        args[0] = str(emu.addr(args[0]))
        return emu.raw(' '.join([c] + args)).strip()
    if c == 'shot':
        path = args[0] if args else os.path.join(emu.shot_dir, f'{label}-{emu.frame()}.png')
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        emu.raw(f'shot {os.path.abspath(path)}')
        return os.path.abspath(path)
    if c == 'walk':
        d = KEYS.get(args[0].lower()) if args else None
        if not d:
            die('walk up|down|left|right [N]')
        n = int(args[1]) if len(args) > 1 else 1
        _, _, x0, y0 = emu.player()
        dx, dy = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}[d]
        emu.raw(f'hold {d}')
        frames = 0
        g0, m0 = emu.player()[:2]
        while frames < 24 * n + 16:
            emu.raw('frames 1')
            frames += 1
            g, m, x, y = emu.player()
            if (g, m) != (g0, m0) or not emu.in_overworld():
                break
            if (x - x0) * dx + (y - y0) * dy >= n:
                break
        emu.raw(f'release {d}')
        # a door only starts its fade a few frames after the step lands, so look again after a short wait
        for _ in range(4):
            g, m = emu.player()[:2]
            if (g, m) != (g0, m0) or not emu.in_overworld():
                why = settle_overworld(emu, die_on_timeout=False)
                if why:
                    return f'stopped: {why}'
                g, m, x, y = emu.player()
                return f'went through a warp to {map_name(g, m)} ({x},{y})'
            emu.raw('frames 10')
        _, _, x, y = emu.player()
        moved = abs(x - x0) + abs(y - y0)
        return f'at ({x},{y}), moved {moved} of {n}' + ('' if moved >= n else ' (blocked or turned)')
    if c == 'warp':
        return emu_warp(emu, args)
    if c == 'mash':
        key, n = args[0], int(args[1])
        gap = int(args[2]) if len(args) > 2 else 20
        for _ in range(n):
            emu.raw(f'press {key} 4 {gap}')
        return f'frame {emu.frame()}'
    if c == 'boot':
        limit = int(args[0]) if args else 400
        for i in range(limit):
            if emu.in_overworld():
                emu.raw('frames 30')
                g, nm, x, y = emu.player()
                return f'overworld after {i} presses: {map_name(g, nm)} ({x},{y})'
            emu.raw('press A 4 16' if i % 3 else 'press START 4 16')
        die(f'not in the overworld after {limit} presses')
    if c == 'state':
        return format_state(game_state(emu))
    if c == 'wait':             # battle text moves on by itself, so presses can't time the menu
        if not args or args[0] not in ('battle-menu', 'move-menu'):
            die('wait battle-menu|move-menu [MAX]')
        handler = {'battle-menu': 'HandleInputChooseAction', 'move-menu': 'HandleInputChooseMove'}[args[0]]
        limit = int(args[1]) if len(args) > 1 else 3600
        # Each battle controller (player, Safari, Oak's old man, Pokedude) has its own static
        # function of that name; whichever one is running means the same thing.
        want = {x | 1 for x in emu.addrs(handler)}
        text_wait = {x | 1 for x in emu.addrs('CompleteOnInactiveTextPrinter2')}   # one per controller too
        start = still = emu.frame()
        last = None
        while (now := emu.r32('gBattlerControllerFuncs')) not in want:
            if emu.frame() - start > limit:
                die(f'no {args[0]} within {limit} frames')
            if now != last:
                last, still = now, emu.frame()
            # A message waiting for a button: the controller's own ("Wild PIDGEY appeared!"), or the
            # battle engine's while the controller idles ("CAMPER ELLIOT would like to battle!").
            if now in text_wait or emu.frame() - still > 90:
                emu_run_line(emu, 'press B 4 10')
                still = emu.frame()
            else:
                emu.raw('frames 10')
        return f'{args[0]} at frame {emu.frame()}'
    if c == 'win':              # needs a cheat that makes the move win (1-HIT KO); `win [MAX] [move N]`
        slot = 0
        if 'move' in args:
            i = args.index('move')
            slot, args = int(args[i + 1]) - 1, args[:i] + args[i + 2:]
        limit = int(args[0]) if args else 30000
        start = emu.frame()
        menu = {x | 1 for x in emu.addrs('HandleInputChooseAction')}
        moves = {x | 1 for x in emu.addrs('HandleInputChooseMove')}
        targets = {x | 1 for x in emu.addrs('HandleInputChooseTarget')}
        shown = emu.addr('gDisplayedStringBattle')

        def choosing(screen: set[int]) -> int | None:   # which of the player's side (0, and 2 in a double battle)
            at = emu.addr('gBattlerControllerFuncs')
            return next((i for i in (0, 2) if emu.r32(at + 4 * i) in screen), None)
        while not in_battle(emu):                       # the text before the battle
            if emu.frame() - start > limit:
                die(f'no battle within {limit} frames')
            emu.raw('press B 4 20')
        while in_battle(emu):
            if emu.frame() - start > limit:
                stuck = os.path.join(emu.shot_dir, f'{label}-stuck.png')
                emu.raw(f'shot {stuck}')
                die(f'battle not over within {limit} frames; the screen is in {stuck}')
            if (mine := choosing(menu)) is not None:
                emu.raw('press A 4 30')                 # FIGHT
                for _ in range(30):
                    if choosing(moves) is not None:
                        break
                    emu.raw('frames 5')
                emu.raw(f'w8 {emu.addr("gMoveSelectionCursor") + mine} {slot}')
                emu.raw('press A 4 30')                 # the move (the first, or `move N`)
            elif choosing(targets) is not None:
                emu.raw('press A 4 30')                 # a double battle: the foe it points at
            elif b'\xCD\xE8\xE3\xE4' in emu.read(shown, 12):   # 'Stop', after a pause code
                emu.raw('press A 4 20')                 # "Stop learning ...?" YES (NO asks again for ever)
            else:
                emu.raw('press B 4 20')                 # text, level-up boxes, NO to yes/no
        return f'battle over at frame {emu.frame()}'
    if c in ('setflag', 'clearflag'):
        a, bit = flag_address(emu, defines('include/constants/flags.h', 'include/constants/opponents.h'), args[0])
        b = emu.r8(a)
        emu.raw(f'w8 {a} {b | 1 << bit if c == "setflag" else b & ~(1 << bit)}')
        return f'{args[0]}={c == "setflag"}'
    if c == 'setvar':
        vid, value = defines('include/constants/vars.h')[args[0]], int(args[1], 0)
        assert 0x4000 <= vid < 0x4100, f'{args[0]} is not a saved var'
        emu.raw(f'w16 {emu.r32("gSaveBlock1Ptr") + SB1_VARS + (vid - 0x4000) * 2} {value}')
        return f'{args[0]}={value}'
    if c in ('flag', 'var'):
        st = game_state(emu, flags=args if c == 'flag' else (), vars_=args if c == 'var' else ())
        return ' '.join(f'{k}={v}' for k, v in {**st['flags'], **st['vars']}.items())
    if c in ('savestate', 'loadstate', 'savedata') and args:
        args[0] = os.path.abspath(args[0])
    return emu.raw(' '.join([c] + args)).strip()


def in_battle(emu: Emu) -> bool:
    return emu.r32(emu.addr('gMain') + MAIN_CALLBACK2) == (emu.addr('BattleMainCB2') | 1)


def settle_overworld(emu: Emu, max_frames: int = 600, die_on_timeout: bool = True) -> str | None:
    """Run until the overworld is back and has been for a moment (map loads, fades).
    Returns None, or (with die_on_timeout=False) why it did not come back."""
    for _ in range(max_frames // 10):
        if emu.in_overworld():
            break
        if in_battle(emu):
            return 'a battle started (`state` shows it; run or fight with presses)'
        emu.raw('frames 10')
    else:
        if die_on_timeout:
            die(f'not back in the overworld after {max_frames} frames')
        return f'left the overworld and did not come back within {max_frames} frames (a menu or scene?)'
    emu.raw('frames 40')
    return None


def emu_find_map(token: str) -> tuple[int, int, str]:
    """(group, num, name) for a map the emulator can warp to; find_map() says which names work."""
    rec = find_map(token)
    if rec.group is None:
        die(f'{rec.name} is not in map_groups.json, so the game has no number for it to warp to')
    return rec.group, rec.num, rec.name


def emu_warp(emu: Emu, args: list[str]) -> str:
    """Jump straight to a map, the way the game's own WarpIntoMap + CB2_LoadMap do it."""
    if not args:
        die('warp MAP [X Y | WARP]')
    g, n, name = emu_find_map(args[0])
    if len(args) >= 3:
        x, y = int(args[1]), int(args[2])
    else:
        wid = int(args[1]) if len(args) == 2 else 0
        warps = find_map(name).json.get('warp_events', [])
        if wid >= len(warps):
            die(f'{name} has {len(warps)} warps; give X Y instead')
        x, y = int(warps[wid]['x']), int(warps[wid]['y'])
    if not emu.in_overworld():
        die('warp only works from the overworld (close menus and text first)')
    if emu.r8('sLockFieldControls'):
        die('a script is running (text box or scene); finish it before warping')
    dest = struct.pack('<bbbxhh', g, n, -1, x, y)
    sb1 = emu.r32('gSaveBlock1Ptr')
    for addr in (sb1 + SB1_LOCATION, emu.addr('sWarpDestination')):
        for i, b in enumerate(dest):
            emu.raw(f'w8 {addr + i} {b}')
    emu.raw(f'w16 {sb1 + SB1_POS} {x}')
    emu.raw(f'w16 {sb1 + SB1_POS + 2} {y}')
    emu.raw(f"w8 {emu.addr('gMain') + MAIN_STATE} 0")
    emu.raw(f"w32 {emu.addr('gFieldCallback')} 0")
    emu.raw(f"w32 {emu.addr('gMain') + MAIN_CALLBACK2} {emu.addr('CB2_LoadMap') | 1}")
    emu.raw('frames 10')
    settle_overworld(emu)
    g2, n2, x2, y2 = emu.player()
    if (g2, n2) != (g, n):
        die(f'warp ended up on {map_name(g2, n2)} instead of {name}')
    return f'warped to {name} ({x2},{y2})'


def session_dir(name: str) -> str:
    return os.path.join(EMU_SESSIONS, name)


def open_target(target: str, sav: str | None = None) -> tuple[Emu, str | None]:
    """A session name (state persists) or a ROM (fresh boot). Returns (emu, session or None)."""
    sd = session_dir(target)
    if os.path.exists(os.path.join(sd, 'session.json')):
        meta = json.load(open(os.path.join(sd, 'session.json')))
        emu = Emu(meta['rom'], meta.get('sav'))
        emu.shot_dir = sd
        if os.path.exists(os.path.join(sd, 'state.ss')):
            emu.raw(f"loadstate {os.path.join(sd, 'state.ss')}")
        return emu, target
    return Emu(target, sav), None


def cmd_emu(a: argparse.Namespace) -> int:
    if a.emu_cmd == 'build':
        emu_build(force=True)
        return 0
    if a.emu_cmd == 'commands':
        print(EMU_HELP)
        return 0
    if a.emu_cmd == 'sessions':
        for d in sorted(glob.glob(os.path.join(EMU_SESSIONS, '*', 'session.json'))):
            meta = json.load(open(d))
            print(f"{os.path.basename(os.path.dirname(d)):16} {os.path.relpath(meta['rom'], ROOT)}")
        return 0
    if a.emu_cmd == 'new':
        sd = session_dir(a.name)
        if os.path.exists(sd):
            shutil.rmtree(sd)
        os.makedirs(sd)
        meta = {'rom': rom_path(a.rom), 'sav': os.path.abspath(a.sav) if a.sav else None}
        write(os.path.join(sd, 'session.json'), json.dumps(meta, indent=1))
        with Emu(meta['rom'], meta['sav']) as emu:
            emu.shot_dir = sd
            if a.boot:
                print(emu_run_line(emu, 'boot', a.name))
            emu.raw(f"savestate {os.path.join(sd, 'state.ss')}")
            print(emu_run_line(emu, 'shot', a.name))
        print(f'session {a.name} ready: tools/reclamation.py emu run {a.name} "press A" ...')
        return 0
    if a.emu_cmd == 'rm':
        shutil.rmtree(session_dir(a.name))
        return 0
    emu, session = open_target(a.target, getattr(a, 'sav', None))
    label = session or os.path.basename(emu.rom)[:-4]
    try:
        if a.emu_cmd == 'run':
            lines = list(a.commands)
            if a.script:
                lines = read(a.script).splitlines() + lines
            if a.load:
                emu.raw(f'loadstate {os.path.abspath(a.load)}')
            shots, before = [], ''          # (screenshot, the command before it) for --sheet
            old = os.path.join(emu.shot_dir, f'{label}-sheet.png')
            if a.sheet and os.path.exists(old):
                os.remove(old)              # a run that stops early must not leave the last run's picture
            clip = os.path.join(STATE_DIR, 'clips', label)
            if a.video:                     # record from a `clip` line, or from the start if there is none
                os.makedirs(os.path.dirname(clip), exist_ok=True)
                if 'clip' not in (l.strip() for l in lines):
                    emu.raw(f'record {clip} {CLIP_EVERY}')
            for line in lines:
                if line.strip() in ('clip', 'clip end'):
                    if a.video:
                        emu.raw('record stop' if line.strip() == 'clip end' else f'record {clip} {CLIP_EVERY}')
                    continue
                if line.strip() and not line.strip().startswith('#') and not a.quiet:
                    print(f'> {line.strip()}')
                out = emu_run_line(emu, line, label)
                if out is not None and not a.quiet:
                    print(f'  {out}')
                if line.split()[:1] == ['shot']:
                    shots.append((out, before))
                elif line.strip() and not line.strip().startswith('#'):
                    before = line.strip()
            if a.save:
                emu.raw(f'savestate {os.path.abspath(a.save)}')
            if a.shot:
                shots.append((emu_run_line(emu, 'shot', label), 'end'))
                print(shots[-1][0])
            if a.sheet and shots:
                print('sheet', contact_sheet(shots, os.path.join(emu.shot_dir, f'{label}-sheet.png')))
            if a.video:
                if 'clip end' not in (l.strip() for l in lines):
                    emu.raw('record stop')
                print('clip', *make_clip(clip, clip))
        elif a.emu_cmd == 'shot':
            print(emu_run_line(emu, 'shot ' + (a.out or ''), label))
        elif a.emu_cmd == 'mem':
            print(emu_run_line(emu, f'read {a.addr} {a.length}' if a.length else f'r32 {a.addr}', label))
        elif a.emu_cmd == 'state':
            st = game_state(emu, a.flag, a.var, a.vars)
            print(json.dumps(st, indent=1) if a.json else '', end='\n' if a.json else '')
            if not a.json:
                print(format_state(st))
        if session and a.emu_cmd == 'run' and not a.no_save:
            emu.raw(f"savestate {os.path.join(session_dir(session), 'state.ss')}")
    finally:
        emu.close()
    return 0


# ---------------------------------------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog='tools/reclamation.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', metavar='COMMAND')

    b = s.add_parser('build', help='build the ROM under the shared lock')
    b.add_argument('-q', '--quiet', action='store_true', help='log to .reclamation/build.log; print exit code, errors, undefined labels')
    b.add_argument('make_args', nargs='*')

    ptest = s.add_parser('build-playtest', help='build one ROM that opens the selected scenario on launch')
    ptest.add_argument('scenario', nargs='?', choices=[n for _, n in DEBUG_STARTS], default='summons')

    r = s.add_parser('rebuild-all', help='every debug ROM then the normal ROM')
    r.add_argument('names', nargs='*', help='only these debug starts (default all)')
    r.add_argument('--no-release', action='store_true', help='skip the normal ROM (the existing one is kept)')
    r.add_argument('--keep-going', action='store_true')
    r.add_argument('--fresh-saves', action='store_true',
                   help='delete the cartridge saves of the debug ROMs rebuilt successfully (saves are kept by default)')

    s.add_parser('test', help='compile and run tools/tests/*.c')

    c = s.add_parser('check', help='emulator smoke test of a map on its debug ROM')
    c.add_argument('what', choices=sorted(CHECKS))
    c.add_argument('--build', action='store_true', help='rebuild that debug ROM first (the normal ROM is kept)')

    stats = s.add_parser('play-stats', help='compare supervisor logs offline (tab-separated columns)')
    stats.add_argument('logs', nargs='+', metavar='LOG[:FIRST-LAST]',
                       help='commands.log path, optionally restricted to inclusive call numbers starting at 1')

    pl = s.add_parser('play', help='open a ROM in the mGBA app')
    pl.add_argument('rom')
    pl.add_argument('--fresh-save', action='store_true', help="delete the ROM's save first (kept by default)")

    m = s.add_parser('mapinfo', help="a map's events and any undefined script labels")
    m.add_argument('map')
    li = s.add_parser('lint', help='static map checks: doors, warps, exits, people on solid tiles, triggers')
    li.add_argument('maps', nargs='*', help='maps to check, or all (default: the maps this project added or changed)')
    li.add_argument('--intended', action='store_true', help='also list the problems marked as on purpose, with the reason')
    co = s.add_parser('compare', help="a map's terrain (walk, grass, water, ledge, solid) against Crystal's, "
                                      'differences marked on a render')
    co.add_argument('map')
    co.add_argument('--crystal', help="pokecrystal map name, if not the same as ours")
    co.add_argument('--offset', type=int, nargs=2, metavar=('DX', 'DY'),
                    help="where Crystal's (0,0) is on our map (default: the best fit)")
    co.add_argument('-o', '--out', help='picture (default renders/MAP_vs_crystal.png)')

    c = s.add_parser('crystal', help='look things up in pokecrystal')
    cs = c.add_subparsers(dest='crystal_cmd', required=True)
    ct = cs.add_parser('trainer')
    ct.add_argument('name')
    ct.add_argument('--class', dest='trainer_class')
    ct.add_argument('--fr', action='store_true', help='also print a FireRed party struct')
    ct.add_argument('--bonus', type=int, default=0, help='levels to add (docs/adr/0004)')
    ct.add_argument('--iv', type=int, default=0)
    cm = cs.add_parser('map')
    cm.add_argument('map')
    cm.add_argument('--text', action='store_true', help='also print the dialogue')

    f = s.add_parser('free-ids', help='unused flags, vars, or room for trainers')
    f.add_argument('kind', choices=['flags', 'vars', 'trainers'])
    f.add_argument('count', nargs='?', type=int, default=10)

    o = s.add_parser('offsetof', help='struct size and field offsets as compiled for the GBA')
    o.add_argument('type', help='e.g. "struct SaveBlock1"')
    o.add_argument('fields', nargs='*')

    su = s.add_parser('sub', help='replace text that must occur exactly COUNT times')
    su.add_argument('file')
    su.add_argument('old')
    su.add_argument('new')
    su.add_argument('-n', '--count', type=int, default=1)
    su.add_argument('--files', action='store_true', help='OLD and NEW are files holding the text')

    e = s.add_parser('emu', help='headless emulator', formatter_class=argparse.RawDescriptionHelpFormatter,
                     description='Headless emulator (mGBA core). TARGET is a session name or a ROM.\n\n' + EMU_HELP)
    es = e.add_subparsers(dest='emu_cmd', required=True)
    es.add_parser('build', help='(re)build reclamation-emu')
    es.add_parser('commands', help='list the commands run/scripts accept')
    es.add_parser('sessions', help='list sessions')
    en = es.add_parser('new', help='start a session: its state is saved after every run')
    en.add_argument('name')
    en.add_argument('rom')
    en.add_argument('--sav', help='start from this .sav (read only)')
    en.add_argument('--boot', action='store_true', help='press through to the overworld first')
    er = es.add_parser('rm', help='delete a session')
    er.add_argument('name')
    eu = es.add_parser('run', help='run commands on a session or a fresh ROM')
    emu_run_args(eu)
    et = es.add_parser('shot', help='screenshot a session (or a ROM at power-on)')
    et.add_argument('target')
    et.add_argument('out', nargs='?')
    em = es.add_parser('mem', help='read memory: ADDR may be a symbol')
    em.add_argument('target')
    em.add_argument('addr')
    em.add_argument('length', nargs='?', type=int)
    est = es.add_parser('state', help='decoded game state')
    est.add_argument('target')
    est.add_argument('--flag', action='append', default=[])
    est.add_argument('--var', action='append', default=[])
    est.add_argument('--vars', help='every saved var whose name matches this regex')
    est.add_argument('--json', action='store_true')

    for name, (fn, _) in PASSTHROUGH.items():
        s.add_parser(name, help=f'({fn.__name__}; arguments pass through)', add_help=False)
    s.add_parser('gen', help='run a generator: gen list | gen NAME [args] | gen all', add_help=False)
    s.add_parser('py', help='run Python with `import reclamation` giving this file\'s functions', add_help=False)
    return p


def emu_run_args(eu: argparse.ArgumentParser) -> None:
    eu.add_argument('target')
    eu.add_argument('commands', nargs='*')
    eu.add_argument('-s', '--script', help='file of commands, one per line')
    eu.add_argument('--sav')
    eu.add_argument('--load', help='load this save state first')
    eu.add_argument('--save', help='save a state here at the end')
    eu.add_argument('--shot', action='store_true', help='screenshot at the end')
    eu.add_argument('--sheet', action='store_true',
                    help="also put every screenshot of the run into one numbered picture (.reclamation/shots/NAME-sheet.png)")
    eu.add_argument('--video', action='store_true',
                    help='also record the run (from a `clip` line, if the script has one) as .reclamation/clips/NAME.mp4 and .gif')
    eu.add_argument('--no-save', action='store_true', help="don't update the session's state")
    eu.add_argument('-q', '--quiet', action='store_true')


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(line_buffering=True)   # show progress lines as they happen, even through a pipe
    try:
        if argv and argv[0] in PASSTHROUGH:
            fn, least = PASSTHROUGH[argv[0]]
            if least is not None and (len(argv) - 1 < least or argv[1] in ('-h', '--help')):
                print(inspect.cleandoc(fn.__doc__))
                return 0 if argv[1:2] in (['-h'], ['--help']) else 2
            return fn(argv[1:]) or 0
        if argv and argv[0] == 'gen':
            return cmd_gen(argv[1:])
        if argv and argv[0] == 'py':
            return cmd_py(argv[1:])
        if argv[:2] == ['emu', 'run']:
            # commands and options may come in any order
            rp = argparse.ArgumentParser(prog='tools/reclamation.py emu run')
            emu_run_args(rp)
            a = rp.parse_intermixed_args(argv[2:])
            a.cmd, a.emu_cmd = 'emu', 'run'
            return cmd_emu(a)
        a = parser().parse_args(argv)
        if not a.cmd:
            parser().print_help()
            return 0
        if a.cmd == 'crystal':
            return cmd_crystal_trainer(a) if a.crystal_cmd == 'trainer' else cmd_crystal_map(a)
        return {'build': cmd_build, 'build-playtest': cmd_build_playtest, 'rebuild-all': cmd_rebuild_all, 'test': cmd_test, 'play': cmd_play,
                'mapinfo': cmd_mapinfo, 'lint': cmd_lint, 'compare': cmd_compare, 'free-ids': cmd_free_ids, 'offsetof': cmd_offsetof,
                'play-stats': cmd_play_stats, 'sub': cmd_sub, 'emu': cmd_emu, 'check': cmd_check}[a.cmd](a)
    except ToolError as e:
        sys.stdout.flush()                   # so the error comes after the output that led to it
        print(f'reclamation: {e}', file=sys.stderr)
        return 1


# ---------------------------------------------------------------------------------------------
# Checks: repeatable emulator smoke tests (reclamation.py check NAME)

ILEX_SOURCES = ['data/maps/IlexForest', 'data/layouts/IlexForest', 'data/maps/IlexForestAzaleaGate',
                'data/maps/Route34IlexForestGate', 'data/maps/AzaleaTown', 'data/tilesets/secondary/viridian_forest',
                'src/headbutt_tree.c', 'data/scripts/field_moves.inc']


def newest_mtime(paths: Iterable[str]) -> float:
    t = 0
    for p in paths:
        for f in [p] if os.path.isfile(p) else glob.glob(os.path.join(p, '**', '*'), recursive=True):
            t = max(t, os.path.getmtime(f))
    return t


def check_ilex(emu: Emu) -> Iterator[tuple[str, str | None]]:
    """Ilex Forest: both doors each way, walking under tree crowns, grass under a crown, a tree
    without Headbutt. Each test starts from the same booted state. Yields (name, problem or None)."""
    def at(want_map: str, want_x: int, want_y: int, out: str | None) -> str | None:
        g, n, x, y = emu.player()
        got = map_name(g, n)
        if not emu.in_overworld():
            return f'not in the overworld after the last step ({out})'
        if (got, x, y) != (want_map, want_x, want_y):
            return f'expected {want_map} ({want_x},{want_y}), got {got} ({x},{y}); last step said: {out}'
        return None

    def walks(*cmds: str) -> str | None:
        out = None
        for c in cmds:
            out = emu_run_line(emu, c)
        return out

    out = walks('warp AzaleaTown 3 13', 'walk left 2')
    yield 'Azalea Town -> gatehouse', at('IlexForestAzaleaGate', 11, 5, out)
    out = walks('walk left 10', 'walk left 1')
    yield 'gatehouse -> Ilex Forest', at('IlexForest', 5, 44, out)
    out = walks('walk left 1', 'walk right 1', 'walk right 1')
    yield 'Ilex Forest -> gatehouse', at('IlexForestAzaleaGate', 1, 5, out)
    out = walks('walk right 10', 'walk right 2')
    yield 'gatehouse -> Azalea Town', at('AzaleaTown', 2, 13, out)
    out = walks('warp IlexForest 3 8', 'walk up 1', 'walk up 1')
    yield 'Ilex Forest -> Route 34 gatehouse', at('Route34IlexForestGate', 4, 9, out)
    out = walks('walk up 1', 'walk down 1', 'walk down 1')       # the game walks the player out one step
    yield 'Route 34 gatehouse -> Ilex Forest', at('IlexForest', 3, 8, out)
    out = walks('warp IlexForest 26 33', 'walk right 3')
    yield 'walk under tree crowns (26..29,33)', at('IlexForest', 29, 33, out)
    # a tree with no Headbutt Pokemon in the party: A does nothing and the player can still walk
    out = walks('walk down 1', 'press A 4 60', 'walk left 1')     # the trees start below the crown row
    yield 'A at a tree, no Headbutt', at('IlexForest', 28, 33, out)
    # tall grass drawn under a crown (18..23,31) must still start battles
    walks('warp IlexForest 18 31')
    for i in range(40):
        out = walks('walk right 5' if i % 2 == 0 else 'walk left 5')
        if 'battle started' in (out or ''):
            yield 'battle in grass under a crown', None
            break
    else:
        yield 'battle in grass under a crown', 'no wild battle in 200 steps of crown-covered tall grass'


RUINS_SOURCES = ['data/maps/RuinsOfAlph_KabutoChamber', 'data/maps/RuinsOfAlph_InnerChamber',
                 'data/layouts/RuinsOfAlph_KabutoChamber', 'data/layouts/RuinsOfAlph_InnerChamber',
                 'data/scripts/ruins_of_alph.inc', 'src/unown_puzzle.c', 'src/wild_encounter.c',
                 'graphics/unown_puzzle', 'data/tilesets/secondary/tanoby_ruins', 'src/data/wild_encounters.json']

# struct UnownPuzzleScreen (src/unown_puzzle.c): u16 tilemap[32*32], u8 heldTiles[16*32], then these u8s
PUZZLE_BOARD, PUZZLE_ID, PUZZLE_CURSOR, PUZZLE_HELD, PUZZLE_STATE, PUZZLE_SOLVED = 0xA00, 0xA24, 0xA25, 0xA26, 0xA27, 0xA2C
PUZZLE_STATE_INPUT = 1
UNOWN_SAMPLES = 8                              # wild Unown looked at after the solve, one per RNG seed


def puzzle_cursor_move(sq: int, key: str) -> int:
    """Puzzle_MoveCursor in src/unown_puzzle.c: 6x6 board, no wrapping, the hint plate (squares
    31..34) is skipped and LEFT/RIGHT along the bottom row jump across it."""
    row, col = divmod(sq, 6)
    if key == 'UP':
        return sq - 6 if row > 0 else sq
    if key == 'DOWN':
        return sq + 6 if row < 5 and not 30 < sq + 6 < 35 else sq
    if key == 'LEFT':
        return 30 if sq == 35 else sq - 1 if col > 0 else sq
    return 35 if sq == 30 else sq + 1 if col < 5 else sq


def puzzle_path(a: int, b: int) -> list[str]:
    """Shortest list of d-pad keys taking the cursor from square A to square B."""
    prev = {a: None}
    todo = [a]
    while todo:
        sq = todo.pop(0)
        if sq == b:
            break
        for key in ('UP', 'DOWN', 'LEFT', 'RIGHT'):
            n = puzzle_cursor_move(sq, key)
            if n not in prev:
                prev[n] = (sq, key)
                todo.append(n)
    keys = []
    while prev[b]:
        b, key = prev[b]
        keys.append(key)
    return keys[::-1]


def unown_letter(personality: int) -> int:
    """GET_UNOWN_LETTER (include/pokemon.h): 0 = A ... 25 = Z, 26 = !, 27 = ?"""
    p = personality
    return (((p & 0x03000000) >> 18) | ((p & 0x030000) >> 12) | ((p & 0x0300) >> 6) | (p & 0x03)) % 28


UNOWN_LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ!?'


def unown_forms_a_to_k(forms: Iterable[int]) -> bool:
    """Kabuto alone unlocks forms 0-10 (A-K). Compare form numbers, not characters: '!' and '?'
    sort before 'K', so a character test would let them through (issue #21)."""
    return all(0 <= f <= 10 for f in forms)


def wild_battle_mon(emu: Emu, start: str, max_walks: int = 40) -> dict[str, Any] | None:  # Any: mixed-type mon record (int, str, list[int]) read by key
    """Walk up and down from START (a 'warp MAP X Y' line) until a wild battle starts; the wild mon
    or None."""
    emu_run_line(emu, start)
    for i in range(max_walks):
        out = emu_run_line(emu, 'walk down 3' if i % 2 == 0 else 'walk up 3')
        if 'battle started' in (out or ''):
            return emu.party('gEnemyParty', count=1)[0]
    return None


def check_ruins(emu: Emu) -> Iterator[tuple[str, str | None]]:
    """Ruins of Alph, Kabuto puzzle: no Unown before a puzzle is solved; solve the panel through
    game input (cursor moves and A, reading the shuffled board from memory); the solved flag; the fall
    into the Inner Chamber; and the wild Unown there are only A..K. Yields (name, problem or None)."""
    flags = defines('include/constants/flags.h')
    species = defines('include/constants/species.h')
    solved_flag = flags['FLAG_SOLVED_KABUTO_PUZZLE']

    yield 'fresh game: Kabuto not solved', 'FLAG_SOLVED_KABUTO_PUZZLE is already set' if emu.flag(solved_flag) else None
    mon = wild_battle_mon(emu, 'warp RuinsOfAlph_InnerChamber 16 5', max_walks=40)   # 120 steps
    yield 'no wild Unown before a puzzle is solved', None if mon is None else f"a wild battle started (species {mon['species']})"

    # stand under the Kabuto panel (5,3), facing it
    emu_run_line(emu, 'warp RuinsOfAlph_KabutoChamber 5 5')
    emu_run_line(emu, 'walk up 1')
    out = emu_run_line(emu, 'walk up 1')
    g, n, x, y = emu.player()
    if (map_name(g, n), x, y) != ('RuinsOfAlph_KabutoChamber', 5, 4):
        yield 'stand at the Kabuto panel', f'at {map_name(g, n)} ({x},{y}); last step said: {out}'
        return
    emu.raw('press A 4 10')
    ptr = 0
    for _ in range(120):
        ptr = emu.r32('sPuzzle')
        if ptr and emu.r8(ptr + PUZZLE_STATE) == PUZZLE_STATE_INPUT:
            break
        emu.raw('frames 5')
    else:
        yield 'A at the panel opens the puzzle', 'the puzzle screen did not open within 600 frames'
        return
    board = list(emu.read(ptr + PUZZLE_BOARD, 36))
    pid = emu.r8(ptr + PUZZLE_ID)
    centre = [r * 6 + c for r in range(1, 5) for c in range(1, 5)]
    if pid != 0 or sorted(board)[-16:] != list(range(1, 17)) or any(board[sq] for sq in centre):
        yield 'A at the panel opens the puzzle', f'puzzle {pid}, board {board}: expected Kabuto (0) with 16 pieces on the ring'
        return
    yield 'A at the panel opens the Kabuto puzzle (16 pieces on the ring)', None

    def cursor_to(target: int) -> str | None:
        for key in puzzle_path(emu.r8(ptr + PUZZLE_CURSOR), target):
            want = puzzle_cursor_move(emu.r8(ptr + PUZZLE_CURSOR), key)
            emu.raw(f'press {key} 2 6')
            got = emu.r8(ptr + PUZZLE_CURSOR)
            if got != want:
                return f'{key} moved the cursor to square {got}, expected {want}'
        return None

    for piece in range(1, 17):
        src = board.index(piece)
        dst = centre[piece - 1]
        problem = cursor_to(src)
        if not problem:
            emu.raw('press A 2 6')
            if emu.r8(ptr + PUZZLE_HELD) != piece:
                problem = f'A on square {src} did not pick up piece {piece} (holding {emu.r8(ptr + PUZZLE_HELD)})'
        if not problem:
            problem = cursor_to(dst)
        if not problem:
            emu.raw('press A 2 6')
            board = list(emu.read(ptr + PUZZLE_BOARD, 36))
            if board[dst] != piece or emu.r8(ptr + PUZZLE_HELD):
                problem = f'A on square {dst} did not place piece {piece}'
        if problem:
            yield f'move piece {piece} into place', problem
            return
    yield 'all 16 pieces placed: the puzzle says solved', None if emu.r8(ptr + PUZZLE_SOLVED) == 1 else 'its solved byte is still 0'

    # the chime, the word, the tremors and the fall: press A through the message until the Inner Chamber
    for _ in range(300):
        g, n, x, y = emu.player()
        if map_name(g, n) == 'RuinsOfAlph_InnerChamber' and emu.in_overworld() and not emu.r8('sLockFieldControls'):
            break
        if map_name(g, n) == 'RuinsOfAlph_KabutoChamber' and emu.in_overworld():
            emu.raw('press A 4 16')
        else:
            emu.raw('frames 20')
    yield 'FLAG_SOLVED_KABUTO_PUZZLE set', None if emu.flag(solved_flag) else 'the flag is not set'
    # the script warps to the Inner Chamber's warp 4, the Kabuto stairs (an MB_CAVE_DOOR tile), and the
    # game walks the player out of a door it arrives on: one step south
    w = find_map('RuinsOfAlph_InnerChamber').json['warp_events'][4]
    want = ('RuinsOfAlph_InnerChamber', w['x'], w['y'] + 1)
    got = (map_name(g, n), x, y)
    yield 'fell into the Inner Chamber', None if got == want and emu.in_overworld() \
        else f'expected {want[0]} ({want[1]},{want[2]}) in the overworld, got {got[0]} ({x},{y})'

    # wild Unown: each sample starts from the same moment with its own RNG seed, so the letters are fixed
    inner = os.path.join(STATE_DIR, 'check-ruins-inner.state')
    emu.raw(f'savestate {inner}')
    forms, problem = [], None
    for seed in range(UNOWN_SAMPLES):
        emu.raw(f'loadstate {inner}')
        emu.raw(f"w32 {emu.addr('gRngValue')} {(seed + 1) * 0x9E3779B1 & 0xFFFFFFFF}")
        mon = wild_battle_mon(emu, 'warp RuinsOfAlph_InnerChamber 16 5')
        if mon is None:
            problem = f'no wild battle in 120 steps (seed {seed})'
            break
        if mon['species'] != species['SPECIES_UNOWN']:
            problem = f"seed {seed}: a wild species {mon['species']}, not Unown"
            break
        forms.append(unown_letter(mon['personality']))
    letters = ''.join(UNOWN_LETTERS[f] for f in forms)
    if not problem and not unown_forms_a_to_k(forms):
        problem = f"letters {letters}: Kabuto alone unlocks only A-K"
    yield f"wild Unown after Kabuto are A-K ({letters or 'none'})", problem


CHECKS = {'ilex': ('ilexforest', ILEX_SOURCES, check_ilex),
          'ruins': ('violetcity', RUINS_SOURCES, check_ruins)}


def cmd_check(a: argparse.Namespace) -> int:
    rom_name, sources, run = CHECKS[a.what]
    if a.build:
        rc = cmd_rebuild_all(argparse.Namespace(names=[rom_name], no_release=True, keep_going=False,
                                                fresh_saves=False))
        if rc:
            return rc
    rom = debug_rom(rom_name)
    if not os.path.exists(rom):
        die(f'no {os.path.basename(rom)}; run with --build')
    if newest_mtime([game(p) for p in sources]) > os.path.getmtime(rom):
        print(f'warning {os.path.basename(rom)} is older than its maps or code; --build rebuilds it first')
    failed = 0
    with Emu(rom) as emu:                     # no save file: a fresh game every time
        emu_run_line(emu, 'boot')
        base = os.path.join(STATE_DIR, f'check-{a.what}.state')
        os.makedirs(STATE_DIR, exist_ok=True)
        emu.raw(f'savestate {base}')
        tests = run(emu)
        while True:
            try:
                name, problem = next(tests)
            except StopIteration:
                break
            except (EmuError, ToolError, SystemExit) as e:
                print(f'FAIL    stopped early: {e}')
                failed += 1
                break
            print(f'ok      {name}' if not problem else f'FAIL    {name}: {problem}')
            failed += bool(problem)
    print(f'{failed} failed' if failed else 'all passed')
    return 1 if failed else 0


# ---------------------------------------------------------------------------------------------
# johto_encounters

GSC_GRASS_RATES = [30, 30, 20, 10, 5, 4, 1]
FR_LAND_RATES = [20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1]
SPECIES_FIXES = {"NIDORAN_F": "NIDORAN_F", "NIDORAN_M": "NIDORAN_M", "FARFETCH_D": "FARFETCHD", "MR__MIME": "MR_MIME", "HO_OH": "HO_OH"}


def variant_lines(path: str, defines: set[str]) -> Iterator[str]:
    """Yield the file's lines with IF DEF(_X)/ELIF/ELSE/ENDC resolved."""
    stack = []  # [taken_already, active]
    for raw in open(path):
        line = raw.split(";")[0].strip()
        m = re.match(r"(IF|ELIF)\s+DEF\((\w+)\)", line)
        if m:
            cond = m.group(2) in defines
            if m.group(1) == "IF":
                stack.append([cond, cond])
            else:
                stack[-1][1] = cond and not stack[-1][0]
                stack[-1][0] = stack[-1][0] or cond
            continue
        if line == "ELSE":
            stack[-1][1] = not stack[-1][0]
            continue
        if line == "ENDC":
            stack.pop()
            continue
        if all(s[1] for s in stack):
            yield line


def wild_table(kind: str, count: int, path: str, defines: set[str], gsc_map: str) -> tuple[int, list[tuple[int, str]]] | None:
    """Read a map's def_{kind}_wildmons block (kind is grass or water): (percent, [(level, species) x count]) or None.
    Grass has 21 slots (7 each for morning, day, night); water has 3."""
    lines = list(variant_lines(path, defines))
    for i, line in enumerate(lines):
        if line == f"def_{kind}_wildmons {gsc_map}":
            percent = int(re.match(r"db (\d+) percent", lines[i + 1]).group(1))
            mons = []
            for l in lines[i + 2:]:
                if l.startswith(f"end_{kind}_wildmons"):
                    break
                m = re.match(r"db (\d+), (\w+)", l)
                if m:
                    mons.append((int(m.group(1)), m.group(2)))
            assert len(mons) == count, (path, gsc_map, len(mons))
            return percent, mons
    return None


def water_mons(table: tuple[int, list[tuple[int, str]]], bonus: int) -> Json:
    """Crystal's 60/30/10 water slots onto FireRed's 60/30/5/4/1, at Crystal's own rate (percent a step)."""
    percent, mons = table
    slots = [mons[0], mons[1], mons[2], mons[2], mons[2]]
    out = [{"min_level": lvl + bonus, "max_level": lvl + bonus,
             "species": "SPECIES_" + SPECIES_FIXES.get(sp, sp)} for lvl, sp in slots]
    return {"encounter_rate": percent, "mons": out}


FR_ROD_RATES = {"Old": [70, 30], "Good": [60, 20, 20], "Super": [40, 40, 15, 4, 1]}


def fishing_mons(gsc_map: str, bonus: int) -> Json | None:
    """The map's Crystal fishing group (data/maps/maps.asm) onto FireRed's rod slots. Each rod's
    species keep Crystal's rates as closely as its slots allow (fit); a time_group entry is its
    day and night species at half the rate each (there is no clock yet)."""
    name = gsc_map.replace("_", "")
    m = re.search(r"map (\w+), .*?, (FISHGROUP_\w+)", "\n".join(
        l for l in open(os.path.join(CRYSTAL, "data/maps/maps.asm")) if l.split(",")[0].strip().upper() == "MAP " + name))
    if not m or m.group(2) == "FISHGROUP_NONE":
        return None
    consts = re.findall(r"const (FISHGROUP_\w+)", open(os.path.join(CRYSTAL, "constants/map_data_constants.asm")).read())
    fish = open(os.path.join(CRYSTAL, "data/wild/fish.asm")).read()
    groups = re.findall(r"fishgroup [^,]+, \.(\w+), +\.(\w+), +\.(\w+)", fish)
    times = [re.findall(r"(\w+), +(\d+)", l) for l in
             re.search(r"TimeFishGroups:\n(.*?)(?:\n\n|\Z)", fish, re.S).group(1).split("\n") if l.strip().startswith("db")]
    out = []
    for rod, label in zip(("Old", "Good", "Super"), groups[consts.index(m.group(2)) - 1]):
        body = re.search(rf"^\.{label}:\n(.*?)(?:\n\n|\n\.)", fish, re.S | re.M).group(1)
        target, levels, last = {}, {}, 0
        for l in body.split("\n"):
            e = re.match(r"\s*db +(\d+) percent(?: \+ 1)?, +(?:time_group (\d+)|(\w+), +(\d+))", l)
            rate, last = int(e.group(1)) - last, int(e.group(1))
            picks = [(sp, int(lv), rate / 2) for sp, lv in times[int(e.group(2))]] if e.group(2) else \
                [(e.group(3), int(e.group(4)), rate)]
            for sp, lv, r in picks:
                target[sp] = target.get(sp, 0) + r
                lo, hi = levels.get(sp, (lv + bonus, lv + bonus))
                levels[sp] = (min(lo, lv + bonus), max(hi, lv + bonus))
        out += fit(target, levels, FR_ROD_RATES[rod])
    return {"encounter_rate": 20, "mons": out}


def fit(target: dict[str, float], levels: dict[str, tuple[int, int]], rates: list[int]) -> list[Json]:
    given = {s: 0 for s in target}
    count = {s: 0 for s in target}
    out = [None] * len(rates)
    order = sorted(range(len(rates)), key=lambda i: (-rates[i], i))
    for n, i in enumerate(order):
        uncovered = [s for s in target if count[s] == 0]
        pool = uncovered if len(uncovered) >= len(order) - n else list(target)
        s = max(pool, key=lambda x: (target[x] - given[x], target[x], x))
        lo, hi = levels[s]
        out[i] = {"min_level": lo, "max_level": hi, "species": "SPECIES_" + SPECIES_FIXES.get(s, s)}
        given[s] += rates[i]
        count[s] += 1
    return out


# Levels added to Crystal's wild levels so the Johto campaign follows FireRed's
# level curve (docs/adr/0004). Maps not listed keep Crystal's levels.
LEVEL_BONUS = {
    "MAP_ROUTE30": 1,
    "MAP_ROUTE31": 2,
    "MAP_DARK_CAVE_VIOLET_ENTRANCE": 2,         # as Route 31, whose mouth it is
    "MAP_VIOLET_CITY_SPROUT_TOWER_2F": 2,
    "MAP_VIOLET_CITY_SPROUT_TOWER_3F": 2,
    "MAP_ROUTE32": 6,
    "MAP_UNION_CAVE_1F": 7,
    "MAP_ROUTE33": 8,
    "MAP_SLOWPOKE_WELL_B1F": 8,
    "MAP_UNION_CAVE_B1F": 7,
    "MAP_UNION_CAVE_B2F": 7,
    "MAP_RUINS_OF_ALPH_OUTSIDE": 7,
    "MAP_RUINS_OF_ALPH_INNER_CHAMBER": 7,
    "MAP_ILEX_FOREST": 8,
    "MAP_ROUTE34": 8,
    "MAP_ROUTE35": 8,
    "MAP_ROUTE36": 8,
    "MAP_ROUTE37": 8,
    "MAP_NATIONAL_PARK": 8,
    "MAP_BURNED_TOWER_1F": 8,
    "MAP_BURNED_TOWER_B1F": 8,
    "MAP_ROUTE38": 10,
    "MAP_OLIVINE_CITY": 10,
    "MAP_ROUTE39": 10,
    "MAP_ROUTE40": 14,
    "MAP_ROUTE41": 14,
    "MAP_CIANWOOD_CITY": 14,
    "MAP_MT_MORTAR_1F_OUTSIDE": 14,
    "MAP_MT_MORTAR_1F_INSIDE": 14,
    "MAP_MT_MORTAR_B1F": 14,                    # SURF alone reaches most of it, as it does the lake on 1F
    "MAP_MT_MORTAR_2F": 18,                     # above the waterfall: after Clair (46-50)
    "MAP_ROUTE42": 20,
    "MAP_ROUTE43": 20,
    "MAP_LAKE_OF_RAGE": 20,
    "MAP_ROUTE44": 23,
    "MAP_BLACKTHORN_CITY": 23,
    "MAP_ROUTE45": 23,
    "MAP_DARK_CAVE_BLACKTHORN_ENTRANCE": 23,    # as Route 45, whose mouth it is
    "MAP_ROUTE27": 18,
    "MAP_ROUTE26": 18,
    "MAP_TOHJO_FALLS": 26,
    "MAP_VICTORY_ROAD_JOHTO": 17,
    "MAP_DRAGONS_DEN_1F": 23,
    "MAP_DRAGONS_DEN_B1F": 23,
    "MAP_ICE_PATH_1F": 24,
    "MAP_ICE_PATH_B1F": 24,
    "MAP_ICE_PATH_B2F_MAHOGANY_SIDE": 24,
    "MAP_ICE_PATH_B2F_BLACKTHORN_SIDE": 24,
    "MAP_ICE_PATH_B3F": 24,
    "MAP_WHIRL_ISLANDS_NW": 20,
    "MAP_WHIRL_ISLANDS_NE": 20,
    "MAP_WHIRL_ISLANDS_SW": 20,
    "MAP_WHIRL_ISLANDS_SE": 20,
    "MAP_WHIRL_ISLANDS_CAVE": 20,
    "MAP_WHIRL_ISLANDS_B1F": 20,
    "MAP_WHIRL_ISLANDS_B2F": 20,
    "MAP_WHIRL_ISLANDS_LUGIA_CHAMBER": 20,
    **{f"MAP_TIN_TOWER_{n}F": 32 for n in range(2, 10)},    # after the Reclamation
    **{m: 22 for m in ("MAP_ROUTE28", "MAP_MT_SILVER_EXTERIOR", "MAP_MT_SILVER_1F", "MAP_MT_SILVER_2F", "MAP_MT_SILVER_3F", "MAP_MT_SILVER_ITEM_ROOMS")},
}
# Mt. Silver belongs to the Masters League: nothing wild below 60 or above 70 (docs/masters-league-plan.md)
LEVEL_RANGE = {m: (60, 70) for m in LEVEL_BONUS if m == "MAP_ROUTE28" or m.startswith("MAP_MT_SILVER_")}
# But these two there are one level short of evolving, so that they learn their later forms' moves on the way up:
# BELDUM at 60 became a METAGROSS without PSYCHIC or METEOR MASH (the project owner, 2026-12-27).
BABIES = {"BELDUM": 19, "LARVITAR": 29}


# Wild Pokemon in another's place: the Tin Tower's, evolved because the bonus takes them far past the level they
# evolve at; and BELDUM for LARVITAR in Mt. Silver's first two rooms (the project owner, 2026-12-26).
TIN_TOWER = {f"MAP_TIN_TOWER_{n}F" for n in range(2, 10)}
SWAPPED_WILD = {m: {"RATTATA": "RATICATE", "GASTLY": "HAUNTER"} for m in TIN_TOWER} | \
    {m: {"LARVITAR": "BELDUM"} for m in ("MAP_MT_SILVER_1F", "MAP_MT_SILVER_2F")}

# Highest fishing level on these maps: Crystal's Super Rod levels plus the bonus run far above the
# map's other wild Pokémon (the project owner's choice, 2026-12-07). Since 2026-12-14 the whole
# of Johto: about three levels above the strongest wild Pokémon of the map or its neighbours, so
# the rod the player keeps from Kanto is the best one without outclassing the party.
FISHING_CAP = {"MAP_NEW_BARK_TOWN": 7, "MAP_CHERRYGROVE_CITY": 9, "MAP_ROUTE30": 9, "MAP_ROUTE31": 11, "MAP_VIOLET_CITY": 11,   # 2026-12-22: the
               "MAP_ROUTE32": 17, "MAP_UNION_CAVE_1F": 17, "MAP_UNION_CAVE_B1F": 19, "MAP_UNION_CAVE_B2F": 33,                # early maps, by the
               "MAP_ILEX_FOREST": 18, "MAP_ROUTE34": 24, "MAP_ROUTE35": 25, "MAP_ECRUTEAK_CITY": 27,                         # same rule (grass + 3)
               "MAP_DARK_CAVE_VIOLET_ENTRANCE": 15, "MAP_ROUTE44": 48, "MAP_DARK_CAVE_BLACKTHORN_ENTRANCE": 48, "MAP_BLACKTHORN_CITY": 48, "MAP_DRAGONS_DEN_B1F": 48, "MAP_ROUTE45": 48,
               "MAP_ROUTE27": 48, "MAP_ROUTE26": 48, "MAP_TOHJO_FALLS": 48,
               "MAP_OLIVINE_CITY": 33, "MAP_MT_MORTAR_1F_OUTSIDE": 33, "MAP_MT_MORTAR_B1F": 35, "MAP_MT_MORTAR_2F": 53, "MAP_ROUTE40": 37, "MAP_ROUTE41": 37, "MAP_CIANWOOD_CITY": 37,
               "MAP_ROUTE42": 43, "MAP_ROUTE43": 43, "MAP_LAKE_OF_RAGE": 43,
               **{f"MAP_WHIRL_ISLANDS_{k}": 50 for k in ("NW", "NE", "SW", "SE", "CAVE", "B1F", "B2F", "LUGIA_CHAMBER")},
               **{f"MAP_ICE_PATH_{k}": 53 for k in ("1F", "B1F", "B2F_MAHOGANY_SIDE", "B2F_BLACKTHORN_SIDE", "B3F")}}

# Maps whose table is Crystal's morning/day table alone (no Gold/Silver, no night), as the
# project owner decided for these; the others average all three games and times of day.
CRYSTAL_DAY_ONLY = {"MAP_ILEX_FOREST"}


# Maps with no water: Crystal gives every map a fishing group, used or not.
NO_FISHING = {"MAP_BURNED_TOWER_1F", "MAP_ROUTE37", "MAP_ROUTE38", "MAP_ROUTE39"} | TIN_TOWER

# Wild Pokemon that are not there in Gold, Silver or Crystal (the project owner's notes, 2026-12-14):
# HOUNDOUR and MURKROW, Kanto-only in Crystal, and LARVITAR, only on Mt. Silver. Each takes one slot
# (its rate is FR_LAND_RATES[slot]) from a species that keeps another: (slot, species, min, max).
EXTRA_WILD = {
    "MAP_BURNED_TOWER_1F": (3, "HOUNDOUR", 22, 24),
    "MAP_ROUTE37": (4, "HOUNDOUR", 22, 24),
    "MAP_ROUTE38": (5, "MURKROW", 25, 26),
    "MAP_ROUTE39": (5, "MURKROW", 26, 27),
    "MAP_MT_MORTAR_1F_INSIDE": (6, "LARVITAR", 27, 28),
    "MAP_ROUTE45": (7, "LARVITAR", 43, 43),
}


def cmd_encounters(argv: Sequence[str] = ()) -> None:
    """Build a Johto map's wild encounter table from Gold, Silver and Crystal.

    Usage: tools/reclamation.py encounters <GSC_MAP_NAME> <FR_MAP_CONSTANT> <label>
    e.g. tools/reclamation.py encounters ROUTE_29 MAP_ROUTE29 sRoute29

    Grass (when the map has any), Crystal's water table and its fishing group (fishing_mons) when
    it has them. Each species' target rate is its average rate across the
    three games and the three times of day (there is no clock yet), every species
    gets at least one slot (when there are more species than slots the rarest
    are dropped and reported), and the table is written into
    game/src/data/wild_encounters.json for both builds, replacing any
    existing entry for the same map.
    """
    gsc_map, fr_map, label = argv[0:3]
    sources = [("pokecrystal", {"_CRYSTAL"}), ("pokegold", {"_GOLD"}), ("pokegold", {"_SILVER"})]
    if fr_map in CRYSTAL_DAY_ONLY:
        sources = sources[:1]
    tables = []
    for repo, defines in sources:
        # Routes 26 and 27 and Tohjo Falls are in Crystal's Kanto files
        t = wild_table("grass", 21, os.path.join(ROOT, repo, "data/wild/johto_grass.asm"), defines, gsc_map) or \
            wild_table("grass", 21, os.path.join(ROOT, repo, "data/wild/kanto_grass.asm"), defines, gsc_map)
        if t:
            percent, mons = t
            times = [mons[0:7], mons[7:14], mons[14:21]]
            if fr_map in CRYSTAL_DAY_ONLY:
                times = times[:2]  # morning and day
            tables.append((percent, times))
    bonus = LEVEL_BONUS.get(fr_map, 0)  # steeper level curve, see docs/adr/0004
    water = wild_table("water", 3, os.path.join(CRYSTAL, "data/wild/johto_water.asm"), {"_CRYSTAL"}, gsc_map) or \
        wild_table("water", 3, os.path.join(CRYSTAL, "data/wild/kanto_water.asm"), {"_CRYSTAL"}, gsc_map)
    fishing = None if fr_map in NO_FISHING else fishing_mons(gsc_map, bonus)
    if fishing and fr_map in FISHING_CAP:
        cap = FISHING_CAP[fr_map]
        for m in fishing["mons"]:
            m["min_level"], m["max_level"] = min(m["min_level"], cap), min(m["max_level"], cap)
    if not (tables or water or fishing):
        sys.exit(f"no wild Pokemon for {gsc_map}")
    target, levels = {}, {}
    n = sum(len(times) for _, times in tables)
    for percent, times in tables:
        for mons in times:
            for rate, (lvl, sp) in zip(GSC_GRASS_RATES, mons):
                target[sp] = target.get(sp, 0) + rate / n
                lo, hi = levels.get(sp, (lvl, lvl))
                levels[sp] = (min(lo, lvl), max(hi, lvl))
    water = water and water_mons(water, bonus)
    if fr_map in LEVEL_RANGE:
        low, high = LEVEL_RANGE[fr_map]
        levels = {sp: tuple(min(max(v, low - bonus), high - bonus) for v in lv) for sp, lv in levels.items()}
        for m in (water["mons"] if water else []) + (fishing["mons"] if fishing else []):
            m["min_level"], m["max_level"] = (min(max(v, low), high) for v in (m["min_level"], m["max_level"]))
    swapped = SWAPPED_WILD.get(fr_map, {})
    target = {swapped.get(sp, sp): rate for sp, rate in target.items()}
    levels = {swapped.get(sp, sp): (lo + bonus, hi + bonus) for sp, (lo, hi) in levels.items()}
    if fr_map in LEVEL_RANGE:
        levels |= {sp: (lv, lv) for sp, lv in BABIES.items() if sp in levels}
    dropped = []
    while len(target) > len(FR_LAND_RATES):  # more species than slots: drop the rarest
        sp = min(target, key=lambda x: (target[x], x))
        dropped.append((sp, round(target.pop(sp), 2)))
    if dropped:
        print(f"{fr_map}: no slot for {dropped} (rarest species; check they appear on a nearby map)")
    land = tables and {"encounter_rate": round(max(p for p, _ in tables) * 2.1),
                       "mons": fit(target, levels, FR_LAND_RATES)}
    if fr_map in EXTRA_WILD:
        slot, species, lo, hi = EXTRA_WILD[fr_map]
        was = land["mons"][slot]["species"]
        land["mons"][slot] = {"min_level": lo, "max_level": hi, "species": f"SPECIES_{species}"}
        assert any(m["species"] == was for m in land["mons"]), f"{fr_map}: {was} has no other slot"

    path = game("src", "data", "wild_encounters.json")
    data = json.load(open(path))
    enc = data["wild_encounter_groups"][0]["encounters"]
    at = next((i for i, e in enumerate(enc) if e["map"] == fr_map), len(enc))  # keep its place in the file
    enc[:] = [e for e in enc if e["map"] != fr_map]
    for version in ("FireRed", "LeafGreen"):
        entry = {"map": fr_map, "base_label": f"{label}_{version}"}
        if land:
            entry["land_mons"] = json.loads(json.dumps(land))
        if water:
            entry["water_mons"] = json.loads(json.dumps(water))
        if fishing:
            entry["fishing_mons"] = json.loads(json.dumps(fishing))
        enc.insert(at, entry)
        at += 1
    if water:
        print("  water:", [(m["species"][8:], m["min_level"]) for m in water["mons"]])
    if fishing:
        print("  fishing:", [(m["species"][8:], m["min_level"]) for m in fishing["mons"]])
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    if land:
        shown = {s: round(t, 1) for s, t in sorted(target.items(), key=lambda kv: -kv[1])}
        print(f"{fr_map}: rate {land['encounter_rate']}, target % {shown}")
        print("  slots:", [(m["species"][8:], m["min_level"], m["max_level"]) for m in land["mons"]])


# ---------------------------------------------------------------------------------------------
# render_map

NUM_TILES_IN_PRIMARY = 640
NUM_METATILES_IN_PRIMARY = 640
NUM_PALS_IN_PRIMARY = 7
NUM_PALS_TOTAL = 13


def tileset_dirs() -> dict[str, str]:
    """Map gTileset_X -> data dir, via src/data/tilesets/{headers,metatiles}.h."""
    hdr = open(os.path.join(GAME, 'src/data/tilesets/headers.h')).read()
    met = open(os.path.join(GAME, 'src/data/tilesets/metatiles.h')).read()
    sym2dir = {m.group(1): m.group(2) for m in
               re.finditer(r'(gMetatiles_\w+)\[\]\s*=\s*INCBIN_U16\("([^"]+)/metatiles\.bin"\)', met)}
    gfx = open(os.path.join(GAME, 'src/data/tilesets/graphics.h')).read()
    tiles2dir = {m.group(1): m.group(2) for m in
                 re.finditer(r'(gTilesetTiles_\w+)\[\]\s*=\s*INCBIN_U32\("([^"]+)/tiles\.4bpp', gfx)}
    out = {}
    for m in re.finditer(r'const struct Tileset (gTileset_\w+)\s*=\s*\{(.*?)\};', hdr, re.S):
        mm = re.search(r'\.metatiles\s*=\s*(\w+)', m.group(2))
        tt = re.search(r'\.tiles\s*=\s*(\w+)', m.group(2))
        if mm and mm.group(1) in sym2dir:
            out[m.group(1)] = sym2dir[mm.group(1)]
            # a tileset may borrow another's tiles and palettes (SilphCo uses Condominiums')
            if tt and tt.group(1) in tiles2dir and tiles2dir[tt.group(1)] != out[m.group(1)]:
                TILES_DIR[out[m.group(1)]] = tiles2dir[tt.group(1)]
    return out


TILES_DIR: dict[str, str] = {}   # metatile dir -> the dir of the tiles and palettes it uses


class Tileset:
    def __init__(self, d: str) -> None:
        self.dir = os.path.join(GAME, d)
        gfx = os.path.join(GAME, TILES_DIR.get(d, d))
        img = Image.open(os.path.join(gfx, 'tiles.png'))
        assert img.mode == 'P', 'tiles.png must be indexed'
        self.w, self.h = img.size
        self.px = img.load()
        self.ntiles = (self.w // 8) * (self.h // 8)
        data = open(os.path.join(self.dir, 'metatiles.bin'), 'rb').read()
        self.metatiles = struct.unpack('<%dH' % (len(data) // 2), data)
        data = open(os.path.join(self.dir, 'metatile_attributes.bin'), 'rb').read()
        self.attrs = struct.unpack('<%dI' % (len(data) // 4), data)
        self.pals = []
        for i in range(16):
            p = os.path.join(gfx, 'palettes', '%02d.pal' % i)
            cols = [(0, 0, 0)] * 16
            if os.path.exists(p):
                lines = open(p).read().split('\n')[3:19]
                cols = [tuple(int(v) for v in l.split()) for l in lines if l.strip()]
            self.pals.append(cols)

    def tile(self, n: int) -> list[list[int]]:
        """8x8 list of colour indices."""
        if n >= self.ntiles:
            return [[0] * 8 for _ in range(8)]
        tx, ty = (n % (self.w // 8)) * 8, (n // (self.w // 8)) * 8
        return [[self.px[tx + x, ty + y] & 15 for x in range(8)] for y in range(8)]


class Renderer:
    def __init__(self, primary: Tileset, secondary: Tileset) -> None:
        self.pri, self.sec = primary, secondary
        self.pals = [(self.pri if i < NUM_PALS_IN_PRIMARY else self.sec).pals[i] for i in range(NUM_PALS_TOTAL)]
        self.pals += [[(255, 0, 255)] * 16] * (16 - NUM_PALS_TOTAL)
        self.cache = {}

    def metatile(self, mid: int) -> Image.Image:
        if mid in self.cache:
            return self.cache[mid]
        ts, idx = (self.pri, mid) if mid < NUM_METATILES_IN_PRIMARY else (self.sec, mid - NUM_METATILES_IN_PRIMARY)
        img = Image.new('RGB', (16, 16), self.pals[0][0])
        px = img.load()
        ents = ts.metatiles[idx * 8: idx * 8 + 8]
        if len(ents) < 8:
            ents = [0] * 8
        for i, e in enumerate(ents):
            t, hf, vf, pal = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
            src = self.pri.tile(t) if t < NUM_TILES_IN_PRIMARY else self.sec.tile(t - NUM_TILES_IN_PRIMARY)
            ox, oy = (i % 2) * 8, ((i % 4) // 2) * 8
            for y in range(8):
                for x in range(8):
                    c = src[7 - y if vf else y][7 - x if hf else x]
                    if c == 0:
                        continue  # colour 0 is transparent on every BG layer
                    px[ox + x, oy + y] = self.pals[pal][c]
        self.cache[mid] = img
        return img

    def attr(self, mid: int) -> int:
        ts, idx = (self.pri, mid) if mid < NUM_METATILES_IN_PRIMARY else (self.sec, mid - NUM_METATILES_IN_PRIMARY)
        return ts.attrs[idx] if idx < len(ts.attrs) else 0


def find_layout(key: str) -> Json:
    """A layout by its id or name (LAYOUT_ROUTE29, Route29_Layout, Route29), else the layout of the
    map find_map() finds for key."""
    for l in layouts().values():
        if key in (l['id'], l['name'], l['name'].replace('_Layout', '')):
            return l
    return find_map(key, what='layout or map').layout


def read_blocks(path: str) -> tuple[int, ...]:
    data = open(os.path.join(GAME, path), 'rb').read()
    return struct.unpack('<%dH' % (len(data) // 2), data)


def cmd_render(argv: Sequence[str] = ()) -> None:
    """Render a game map layout to a PNG.

    Usage: tools/reclamation.py render <LAYOUT_ID | layout name | map name | MAP_ID> [-o out.png]
                           [--scale N] [--border N] [--grid] [--collision] [--ids]

    Block format (map.bin, u16 LE): bits 0-9 metatile id, 10-11 collision, 12-15 elevation.
    Metatile (metatiles.bin): 8 u16 tile entries (4 bottom layer, 4 top layer);
    each entry: bits 0-9 tile, 10 hflip, 11 vflip, 12-15 palette.
    Tiles 0-639 / metatiles 0-639 / palettes 0-6 come from the primary tileset,
    tiles 640-1023 / metatiles 640-1023 / palettes 7-12 from the secondary.
    """
    ap = argparse.ArgumentParser(prog='tools/reclamation.py render')
    ap.add_argument('layout')
    ap.add_argument('-o', '--out')
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--border', type=int, default=0, help='metatiles of border to draw around the map')
    ap.add_argument('--grid', action='store_true', help='draw grid with coordinates')
    ap.add_argument('--collision', action='store_true', help='tint impassable blocks red')
    ap.add_argument('--raw', nargs=3, metavar=('DIR', 'W', 'H'), help='render an unregistered layout: data/layouts/DIR with W x H, tilesets of the given layout argument')
    ap.add_argument('--ids', action='store_true', help='print the block grid (metatile ids in hex) to stdout')
    a = ap.parse_args(argv)

    L = find_layout(a.layout)
    dirs = tileset_dirs()
    r = Renderer(Tileset(dirs[L['primary_tileset']]), Tileset(dirs[L['secondary_tileset']]))
    if a.raw:
        L = dict(L, name=a.raw[0], width=int(a.raw[1]), height=int(a.raw[2]),
                 blockdata_filepath='data/layouts/%s/map.bin' % a.raw[0], border_filepath='data/layouts/%s/border.bin' % a.raw[0])
    w, h = L['width'], L['height']
    blocks = read_blocks(L['blockdata_filepath'])
    assert len(blocks) == w * h, 'map.bin size %d != %dx%d' % (len(blocks), w, h)
    bw, bh = L.get('border_width', 2), L.get('border_height', 2)
    border = read_blocks(L['border_filepath']) if bw and bh else ()
    B = a.border
    img = Image.new('RGB', ((w + 2 * B) * 16, (h + 2 * B) * 16))
    tint = Image.new('RGB', (16, 16), (255, 0, 0))
    for y in range(-B, h + B):
        for x in range(-B, w + B):
            if 0 <= x < w and 0 <= y < h:
                b = blocks[y * w + x]
            elif border:
                b = border[(y % bh) * bw + (x % bw)] | 0x400
            else:
                continue
            m = r.metatile(b & 0x3FF)
            if a.collision and (b & 0xC00):
                m = Image.blend(m, tint, 0.35)
            img.paste(m, ((x + B) * 16, (y + B) * 16))
    if a.scale != 1:
        img = img.resize((img.width * a.scale, img.height * a.scale), Image.NEAREST)
    if a.grid:
        d = ImageDraw.Draw(img)
        s = 16 * a.scale
        for x in range(w + 2 * B):
            for y in range(h + 2 * B):
                d.rectangle([x * s, y * s, x * s + s, y * s + s], outline=(0, 0, 0))
        for x in range(w):
            d.text(((x + B) * s + 2, B * s + 1), str(x), fill=(255, 255, 0))
        for y in range(h):
            d.text((B * s + 2, (y + B) * s + s // 2), str(y), fill=(255, 255, 0))
    if a.ids:
        for y in range(h):
            print(' '.join('%03X%s%X' % (blocks[y * w + x] & 0x3FF, '#' if blocks[y * w + x] & 0xC00 else '.', blocks[y * w + x] >> 12) for x in range(w)))
    out = a.out or render_path(L['name'].replace('_Layout', '') + '.png')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    print(os.path.abspath(out), img.size)


# ---------------------------------------------------------------------------------------------
# render_crystal


def render(name: str, w: int, h: int, ts: str, scale: int = 2) -> Image.Image:
    png = Image.open(os.path.join(CRYSTAL, 'gfx/tilesets', ts + '.png')).convert('L')
    tw = png.width // 8
    meta = open(os.path.join(CRYSTAL, 'data/tilesets', ts + '_metatiles.bin'), 'rb').read()
    blk = open(os.path.join(CRYSTAL, 'maps', name + '.blk'), 'rb').read()
    img = Image.new('L', (w * 32, h * 32), 255)
    for i, b in enumerate(blk[:w * h]):
        for j in range(16):
            t = meta[b * 16 + j]
            t = t - 0x20 if t >= 0x80 else t
            sx, sy = (t % tw) * 8, (t // tw) * 8
            if sy + 8 <= png.height:
                img.paste(png.crop((sx, sy, sx + 8, sy + 8)), ((i % w) * 32 + (j % 4) * 8, (i // w) * 32 + (j // 4) * 8))
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)

TERRAIN_LETTERS = {'walk': '.', 'grass': '"', 'water': '~', 'ledge': 'v', 'solid': '#'}


def crystal_collision(name: str) -> tuple[dict[tuple[int, int], str], str]:
    """Collision of a pokecrystal map, one entry per FireRed-sized cell (a Crystal block is 2x2 of
    them): the tileset's raw COLL_ name (FLOOR, WALL, UP_WALL, LADDER, HOP_RIGHT, ...), and the
    tileset name."""
    attrs = read(os.path.join(CRYSTAL, 'data/maps/attributes.asm'))
    m = re.search(rf'map_attributes {name}, (\w+),', attrs) or die(f'pokecrystal has no map {name}')
    w, h = map(int, re.search(rf'map_const {m.group(1)},\s+(\d+),\s+(\d+)',
                              read(os.path.join(CRYSTAL, 'constants/map_constants.asm'))).groups())
    ts = re.search(rf'^\s+map {name}, TILESET_(\w+),', read(os.path.join(CRYSTAL, 'data/maps/maps.asm')), re.M).group(1)
    coll = [l.split(';')[0].replace('tilecoll', '').strip().split(', ')
            for l in open(os.path.join(CRYSTAL, f'data/tilesets/{ts.lower()}_collision.asm'))
            if l.strip().startswith('tilecoll')]
    blk = open(os.path.join(CRYSTAL, 'maps', name + '.blk'), 'rb').read()
    return {(2 * (i % w) + k % 2, 2 * (i // w) + k // 2): coll[b][k] for i, b in enumerate(blk[:w * h]) for k in range(4)}, ts


def crystal_terrain(name: str) -> dict[tuple[int, int], str]:
    """Terrain of a pokecrystal map, one entry per FireRed-sized cell: walk, grass, water, ledge or
    solid, from the tileset's collision and Crystal's permission table."""
    values = {k: int(v, 16) for k, v in re.findall(r'DEF COLL_(\w+)\s+EQU \$(\w+)',
                                                     read(os.path.join(CRYSTAL, 'constants/collision_constants.asm')))}
    perm = re.findall(r'^\s+db (\w+)', read(os.path.join(CRYSTAL, 'data/collision/collision_permissions.asm')), re.M)
    def terrain(c: str) -> str:
        if 'HOP' in c:
            return 'ledge'
        if 'GRASS' in c:
            return 'grass'
        p = perm[values[c] if c in values else int(c, 16)]
        return {'WATER_TILE': 'water', 'WALL_TILE': 'solid'}.get(p, 'walk')
    return {p: terrain(c) for p, c in crystal_collision(name)[0].items()}


def firered_terrain(rec: MapRecord) -> dict[tuple[int, int], str]:
    g = Grid.of(rec)
    out = {}
    for p, b in zip(g.mb, (rec.own(x, y) for y in range(rec.h) for x in range(rec.w))):
        mb = g.mb[p]
        out[p] = ('ledge' if mb in MB_JUMPS else 'solid' if b & 0xC00 else
                  'water' if b >> 12 == 1 or 0x10 <= mb <= 0x17 else 'grass' if mb == 0x02 else 'walk')
    return out


def cmd_compare(a: argparse.Namespace) -> int:
    """Our map's terrain against Crystal's, cell by cell, with the mismatches marked on a render."""
    rec = find_map(a.map)
    ours, theirs = firered_terrain(rec), crystal_terrain(a.crystal or rec.name)
    if a.offset:
        dx, dy = a.offset
    else:                       # the shift that lines the two up best (our maps may be padded)
        def score(d: tuple[int, int]) -> tuple[int, int]:
            both = [(p, (p[0] + d[0], p[1] + d[1])) for p in theirs if (p[0] + d[0], p[1] + d[1]) in ours]
            return sum(theirs[p] == ours[q] for p, q in both), len(both)
        dx, dy = max(((x, y) for x in range(-8, 9) for y in range(-8, 9)), key=lambda d: score(d)[0])
    diffs = sorted((q, theirs[p], ours[q]) for p in theirs
                   if (q := (p[0] + dx, p[1] + dy)) in ours and theirs[p] != ours[q])
    overlap = sum((p[0] + dx, p[1] + dy) in ours for p in theirs)
    print(f'{rec.name} vs Crystal {a.crystal or rec.name}: Crystal (0,0) is our ({dx},{dy}); '
          f'{overlap - len(diffs)}/{overlap} cells agree')
    by_kind = collections.Counter((c, f) for _, c, f in diffs)
    for (c, f), n in by_kind.most_common():
        cells = [q for q, cc, ff in diffs if (cc, ff) == (c, f)]
        print(f'  Crystal {c:5} ours {f:5}  {n:3}  e.g. ' + ' '.join(f'({x},{y})' for x, y in cells[:8]))
    img = draw(rec, 0, 0, rec.w, rec.h)
    pen = ImageDraw.Draw(img)
    for (x, y), c, _ in diffs:
        pen.rectangle((x * 32, y * 32, x * 32 + 31, y * 32 + 31), outline=(255, 0, 0), width=2)
        pen.text((x * 32 + 11, y * 32 + 9), TERRAIN_LETTERS[c], fill=(255, 0, 0))
    out = a.out or render_path(f'{rec.name}_vs_crystal.png')
    img.save(out)
    print(f'{out}  (red: differs; the letter is Crystal\'s terrain: ' +
          ', '.join(f'{v} {k}' for k, v in TERRAIN_LETTERS.items()) + ')')
    return 0


def cmd_render_crystal(argv: Sequence[str] = ()) -> None:
    """Reference render of a pokecrystal map (greyscale tiles, no palettes) for side-by-side
    comparison only: tools/reclamation.py render-crystal MapName W H tileset out.png [scale]
    """
    a = ['render-crystal'] + list(argv)
    render(a[1], int(a[2]), int(a[3]), a[4], int(a[6]) if len(a) > 6 else 2).save(a[5])


# ---------------------------------------------------------------------------------------------
# metatile_sheet

def metatiles_sheet(pri: str, sec: str, out: str, S: int = 2, which: str = 'secondary') -> Image.Image:
    d = tileset_dirs()
    r = Renderer(Tileset(d[pri]), Tileset(d[sec]))
    if which == 'secondary':
        start, n = 640, len(r.sec.metatiles) // 8
    else:
        start, n = 0, len(r.pri.metatiles) // 8
    cell = 16 * S + 1
    rows = (n + 15) // 16
    img = Image.new('RGB', (16 * cell + 30, rows * cell), (40, 40, 40))
    dr = ImageDraw.Draw(img)
    for i in range(n):
        x, y = i % 16, i // 16
        img.paste(r.metatile(start + i).resize((16 * S, 16 * S), Image.NEAREST), (30 + x * cell, y * cell))
        if x == 0:
            dr.text((1, y * cell + 8), '%03X' % (start + i), fill=(255, 255, 0))
    img.save(out)
    return img

def cmd_metatiles(argv: Sequence[str] = ()) -> None:
    """Render a tileset's metatiles as a labelled sheet: tools/reclamation.py metatiles gTileset_General gTileset_X out.png [scale]"""
    metatiles_sheet(argv[0], argv[1], argv[2], int(argv[3]) if len(argv) > 3 else 2)


# ---------------------------------------------------------------------------------------------
# seam_view

MARGIN = 7
VIEW_X, VIEW_Y = 7, 5


def walk(b: int | None) -> bool:
    return b is not None and not b & 0xC00 and b >> 12 == 3


def b_origin(a: MapRecord, c: Json) -> tuple[MapRecord, tuple[int, int]]:
    """Origin of connected map b in a's local coordinates."""
    b = find_map(c['map'])
    d, off = c['direction'], c['offset']
    return b, {'left': (-b.w, off), 'right': (a.w, off), 'up': (off, -b.h), 'down': (off, a.h)}[d]


def draw(m: MapRecord, x0: int, y0: int, x1: int, y1: int, scale: int = 2) -> Image.Image:
    img = Image.new('RGB', ((x1 - x0) * 16, (y1 - y0) * 16))
    shade = Image.new('RGB', (16, 16), (0, 0, 0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            b, src = m.view(x, y)
            t = m.renderer.metatile(b & 0x3FF)
            if src == 'border':
                t = Image.blend(t, shade, 0.25)
            img.paste(t, ((x - x0) * 16, (y - y0) * 16))
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def check(a_name: str, b_name: str, suffix: str, quiet: bool = False) -> list[tuple[int, int, int, str, int, str]]:
    a_name, b_name = find_map(a_name).name, find_map(b_name).name
    a = find_map(a_name)
    conn = [c for c in a.conns if find_map(c['map']).name == b_name]
    assert conn, 'no connection %s -> %s' % (a_name, b_name)
    b, (ox, oy) = b_origin(a, conn[0])
    d = conn[0]['direction']
    back = [c for c in b.conns if find_map(c['map']).name == a_name]
    assert back, 'no reverse connection'
    _, (rx, ry) = b_origin(b, back[0])
    assert (rx, ry) == (-ox, -oy), ('offsets disagree', (ox, oy), (rx, ry))
    # crossing tiles (a-local coords of the a-side tile)
    cross = []
    if d in ('left', 'right'):
        ax, dx = (0, -1) if d == 'left' else (a.w - 1, 1)
        cross = [(ax, y, dx, 0) for y in range(a.h) if walk(a.own(ax, y)) and walk(b.own(ax + dx - ox, y - oy))]
    else:
        ay, dy = (0, -1) if d == 'up' else (a.h - 1, 1)
        cross = [(x, ay, 0, dy) for x in range(a.w) if walk(a.own(x, ay)) and walk(b.own(x - ox, ay + dy - oy))]
    # Screen window is 7 blocks left/right and 5 up/down of the player. A world position can
    # only "change" at the crossing if it is on screen both just before (player on a's tile,
    # drawn by a) and just after (player on b's tile, drawn by b). 'cells' is the union of the
    # two windows (what gets rendered); 'both' is their intersection (what gets diffed).
    cells, both = set(), set()
    win = lambda px, py: {(x, y) for y in range(py - VIEW_Y, py + VIEW_Y + 1) for x in range(px - VIEW_X, px + VIEW_X + 1)}
    for cx, cy, dx, dy in cross:
        wa, wb = win(cx, cy), win(cx + dx, cy + dy)
        cells |= wa | wb
        both |= wa & wb
    mism = []
    for x, y in sorted(both, key=lambda p: (p[1], p[0])):
        (ba, sa), (bb, sb) = a.view(x, y), b.view(x - ox, y - oy)
        if ba & 0x3FF != bb & 0x3FF:
            mism.append((x, y, ba & 0x3FF, sa, bb & 0x3FF, sb))
    x0, x1 = min(c[0] for c in cells), max(c[0] for c in cells) + 1
    y0, y1 = min(c[1] for c in cells), max(c[1] for c in cells) + 1
    ia, ib = draw(a, x0, y0, x1, y1), draw(b, x0 - ox, y0 - oy, x1 - ox, y1 - oy)
    for img in (ia, ib):
        dr = ImageDraw.Draw(img)
        for x, y, *_ in mism:
            dr.rectangle([(x - x0) * 32, (y - y0) * 32, (x - x0) * 32 + 31, (y - y0) * 32 + 31], outline=(255, 0, 0), width=2)
        for cx, cy, dx, dy in cross:
            for px, py in ((cx, cy), (cx + dx, cy + dy)):
                dr.rectangle([(px - x0) * 32 + 12, (py - y0) * 32 + 12, (px - x0) * 32 + 19, (py - y0) * 32 + 19], outline=(255, 255, 0))
    out = Image.new('RGB', (ia.width * 2 + 16, ia.height + 14), (255, 255, 255))
    out.paste(ia, (0, 14)); out.paste(ib, (ia.width + 16, 14))
    dr = ImageDraw.Draw(out)
    dr.text((2, 1), 'drawn from %s (darker = border)' % a.name, fill=(0, 0, 0))
    dr.text((ia.width + 18, 1), 'drawn from %s' % b.name, fill=(0, 0, 0))
    p = render_path('seam_%s_%s_%s.png' % (a.name, b.name, suffix))
    out.save(p)
    print('%s <-> %s (%s, %s origin in %s coords = %d,%d): crossing tiles %s; %d mismatches -> %s' % (
        a.name, b.name, d, b.name, a.name, ox, oy, [(c[0], c[1]) for c in cross], len(mism), p))
    if not quiet:
        for x, y, ba, sa, bb, sb in mism:
            print('   %s(%d,%d) = %s(%d,%d): %s shows %03X [%s], %s shows %03X [%s]' % (
                a.name, x, y, b.name, x - ox, y - oy, a.name, ba, sa, b.name, bb, sb))
    return mism


def edge(name: str, direction: str, suffix: str = 'edge') -> None:
    name = find_map(name).name
    m = find_map(name)
    if direction == 'up':
        xs = [x for x in range(m.w) if walk(m.own(x, 0))]; pts = [(x, 0) for x in xs]
    elif direction == 'down':
        pts = [(x, m.h - 1) for x in range(m.w) if walk(m.own(x, m.h - 1))]
    elif direction == 'left':
        pts = [(0, y) for y in range(m.h) if walk(m.own(0, y))]
    else:
        pts = [(m.w - 1, y) for y in range(m.h) if walk(m.own(m.w - 1, y))]
    x0, x1 = min(p[0] for p in pts) - VIEW_X, max(p[0] for p in pts) + VIEW_X + 1
    y0, y1 = min(p[1] for p in pts) - VIEW_Y, max(p[1] for p in pts) + VIEW_Y + 1
    p = render_path('edge_%s_%s_%s.png' % (name, direction, suffix))
    draw(m, x0, y0, x1, y1).save(p)
    print('edge %s %s: walkable edge tiles %s -> %s' % (name, direction, pts, p))


SEAMS = [('NewBarkTown', 'Route29'), ('Route29', 'CherrygroveCity'), ('CherrygroveCity', 'Route30')]

def cmd_seams(argv: Sequence[str] = ()) -> None:
    """Player's-view seam checker.

    Reproduces how src/fieldmap.c composes what is drawn around a map:
    * the map's own blocks;
    * for each connection, a strip of the neighbour copied into the 7-block margin
    (8 columns on the east side), clipped to the margin, at the connection offset;
    * everywhere else (margin not covered by a connection, corners, and anything
    further out) the map's border block, tiled by local coordinate modulo border size.
    For each connection it compares, tile by tile, what map A draws and what map B draws
    for the same world positions inside the screen window around every crossing tile
    (7 blocks left/right, 5 up/down, +1 for scrolling), and writes a side-by-side PNG.

    Usage: tools/reclamation.py seams [-o SUFFIX] [MapA MapB ...]   (default: all Johto seams)
       tools/reclamation.py seams --edge Map DIR                 (view of an unconnected edge)
    """
    args = list(argv)
    suffix = 'view'
    if args[:1] == ['-o']:
        suffix, args = args[1], args[2:]
    if args[:1] == ['--edge']:
        edge(args[1], args[2], suffix)
    else:
        pairs = list(zip(args[0::2], args[1::2])) or SEAMS
        for a, b in pairs:
            check(a, b, suffix)


# ---------------------------------------------------------------------------------------------
# Command tables (after every function they name)

# Subcommands that hand their arguments straight to a tool function, with the fewest arguments
# each needs: given fewer, or -h, the function's docstring is printed. None: it parses its own.
PASSTHROUGH = {
    'encounters': (cmd_encounters, 3),
    'render': (cmd_render, None),
    'render-crystal': (cmd_render_crystal, 5),
    'metatiles': (cmd_metatiles, 3),
    'seams': (cmd_seams, None),
    'music': (lambda argv: importlib.import_module('crystal_music').cmd_music(argv), None),
}

# `gen NAME` generators, in `gen all` order: tilesets first, then maps, then art. Each is the
# function gen_NAME in tools/gen/AREA.py; delete an area's file when its maps are finished (ADR 0005).
GENERATORS = {
    'ruins_tiles': 'ruins',
    'ruins_of_alph': 'ruins',
    'ilex_forest': 'ilex',
    'route34': 'route34',
    'route35': 'route35',
    'route36': 'route36',
    'route37': 'route37',
    'union_cave': 'unioncave',
    'whirl_islands': 'whirlislands',
    'mt_mortar': 'mtmortar',
    'dark_cave': 'darkcave',
    'ice_path': 'icepath',
    'route44': 'mahogany',
    'route45': 'route45',
    'route46': 'route45',
    'route27': 'route27',
    'route26': 'route27',
    'tohjo_falls': 'route27',
    'victory_road_gate': 'victoryroad',
    'kanto_league_gate': 'victoryroad',
    'victory_road_johto': 'victoryroad',
    'plateau_mouth': 'victoryroad',
    'route28': 'mtsilver',
    'mt_silver': 'mtsilver',
    'mt_silver_caves': 'mtsilver',
    'mt_silver_summit': 'mtsilver',
    'johto_league': 'johtoleague',
    'blackthorn': 'blackthorn',
    'blackthorn_gym_tiles': 'blackthorn',
    'blackthorn_gym': 'blackthorn',
    'clair_sprite': 'blackthorn',
    'castaway_sprites': 'castaway',
    'dratini_sprite': 'blackthorn',
    'dragons_den': 'dragonsden',
    'ecruteak': 'ecruteak',
    'ecruteak_interiors': 'ecruteak',
    'tin_tower_tiles': 'tintower',
    'tin_tower': 'tintower',
    'rainbow_wing_icon': 'tintower',
    'silver_wing_icon': 'tintower',
    'gs_ball_icon': 'ilex',
    'masters_trainers': 'mastersleague',
    'eusine_sprite': 'ecruteak',
    'morty_sprite': 'ecruteak',
    'jasmine_sprite': 'olivine_sprite',
    'miltank_sprite': 'olivine_sprite',
    'butterfree_sprite': 'olivine_sprite',
    'ampharos_sprite': 'olivine_sprite',
    'red_gyarados_sprite': 'olivine_sprite',
    'dragonite_sprite': 'olivine_sprite',
    'lance_sprite': 'olivine_sprite',
    'pryce_sprite': 'mahogany_sprite',
    'electrode_sprite': 'mahogany_sprite',
    'trainer_pics': 'trainer_pics',
    'max_pic': 'max_sprites',
    'max_sprite': 'max_sprites',
    'ash_pic': 'ash',
    'ash_sprite': 'ash',
    'route38': 'olivine',
    'route39': 'olivine',
    'olivine': 'olivine',
    'lighthouse_tiles': 'olivine',
    'olivine_interiors': 'olivine',
    'route40': 'cianwood',
    'route41': 'cianwood',
    'cianwood': 'cianwood',
    'cianwood_gym': 'cianwood',
    'route42': 'mahogany',
    'mahogany': 'mahogany',
    'route43': 'mahogany',
    'lake_of_rage': 'mahogany',
    'mahogany_gym': 'mahogany',
    'mahogany_mart_tiles': 'mahogany',
    'rocket_base_b1f': 'hideout',
    'rocket_base_b2f': 'hideout',
    'rocket_base_b3f': 'hideout',
    'radio_tower_tiles': 'radiotower',
    'radio_tower_1f': 'radiotower',
    'radio_tower_2f': 'radiotower',
    'radio_tower_3f': 'radiotower',
    'radio_tower_4f': 'radiotower',
    'radio_tower_5f': 'radiotower',
    'goldenrod_underground': 'radiotower',
    'goldenrod_switch_rooms': 'radiotower',
    'goldenrod_warehouse': 'radiotower',
    'sudowoodo_sprite': 'route36',
    'national_park': 'park',
    'townmap': 'townmap',
    'title_screen': 'titlescreen',
    'startup_credit': 'startupcredit',
    'trainer_card': 'trainercard',
    'magnet_train': 'magnettrain',
    'magnet_train_ride': 'magnettrain',
    'goldenrod': 'goldenrod',
    'goldenrod_gym': 'goldenrod',
    'goldenrod_game_corner': 'goldenrod',
    'whitney_sprite': 'goldenrod',
    'unown_puzzle_art': 'ruins',
    'unown_puzzle_ui': 'ruins',
    'hidden_items': 'hiddenitems', # after the maps it adds to are drawn
    'tree_edges': 'treeedges',     # last: it mends what the others drew
}
GEN_ALL_ARGS = {'ruins_of_alph': ['--events']}

if __name__ != '__main__':
    raise ImportError('tools/reclamation.py is a program, not a module (inside `reclamation.py py`, `import reclamation` works)')
sys.exit(main(sys.argv[1:]))
