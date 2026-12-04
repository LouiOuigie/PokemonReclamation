#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = ["pillow==13.0.0"]
# ///
"""tbd: the PokemonTBD project tool. One program, many subcommands.

    tools/tbd.py -h                 list every subcommand
    tools/tbd.py <command> -h       help for one

Needs uv (brew install uv). The script header pins Python 3.15 and Pillow 13.0.0; uv fetches both.

Building
    build [--quiet] [make args]     build the ROM (takes the shared build lock)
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

Editing
    sub FILE OLD NEW [-n COUNT]     replace text that must occur exactly COUNT times
    py [-c CODE | FILE] [args]      run Python with `import tbd` giving this file's functions

Playing
    play ROM [--keep-save]          open a ROM in the mGBA app (clean save and screenshots)
    shot ROM [OUT] [--last N] [--crop X,Y,W,H]   enlarge or tile the newest mGBA screenshots
    emu ...                         headless emulator: run inputs, screenshots, memory, save states
                                    (tools/tbd.py emu -h)
    check ilex|ruins [--build]      emulator smoke tests on a fresh game (need mgba-src): Ilex Forest;
                                    the Kabuto puzzle solved by game input, its flag, the fall, Unown A-K

ROM names: a path, `release` (pokeTBD/pokefirered.gba) or a debug start name
(summons, sendoff, starter, mrpokemon, violetcity, azaleatown, ilexforest, route34 -> pokefirered-debug-NAME.gba).
"""
import argparse, collections, difflib, glob, hashlib, json, math, os, random, re, shutil, struct
import subprocess, sys, tempfile, time

# A plain `python3 tools/tbd.py` may be an older Python without the pinned Pillow.
if sys.version_info < (3, 15):
    sys.exit('tbd.py needs Python 3.15: run it as tools/tbd.py (uv reads the header above)')

from collections.abc import Callable, Iterable, Iterator, Sequence
from typing import IO, TYPE_CHECKING, Any, NoReturn
if TYPE_CHECKING:  # Pillow is imported inside the functions that draw, so other commands start fast.
    from PIL import Image, ImageDraw

# JSON documents (map.json, layouts.json, wild_encounters.json, music profiles, emu session files)
# are indexed several levels deep. Typing them as object would need an isinstance check at every
# step, so they are Any. The few other uses of Any are mixed-value records read by key; each
# carries a `# Any:` comment saying why.
Json = Any

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
GAME = os.path.join(ROOT, 'pokeTBD')
RENDERS = os.path.join(ROOT, 'renders')         # previews (git-ignored)
STATE_DIR = os.path.join(ROOT, '.tbd')          # git-ignored: logs, emulator sessions
MGBA_SRC = os.path.join(ROOT, 'mgba-src')
BUILD_LOCK = '/tmp/pokemontbd-build.lock'        # shared with any other build in this tree
ENV = dict(os.environ, PATH='/opt/homebrew/bin:' + os.environ.get('PATH', ''))

DEBUG_STARTS = [('SUMMONS', 'summons'), ('SENDOFF', 'sendoff'), ('STARTER', 'starter'),
                ('MR_POKEMON', 'mrpokemon'), ('VIOLET_CITY', 'violetcity'), ('AZALEA_TOWN', 'azaleatown'),
                ('ILEX_FOREST', 'ilexforest'), ('ROUTE_34', 'route34')]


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


def game(*p: str) -> str:
    return os.path.join(GAME, *p)


def gen_names() -> list[str]:
    return sorted(GENERATORS)


def cmd_gen(argv: list[str]) -> int:
    if not argv or argv[0] in ('-h', '--help', 'list'):
        print('usage: tbd.py gen NAME [args] | gen all | gen check [--keep]\n\ngenerators:')
        for n in gen_names():
            doc = (GENERATORS[n].__doc__ or '').strip()
            print(f'  {n:18} {doc.splitlines()[0] if doc else ""}')
        return 0
    if argv[0] == 'check':
        return cmd_gen_check(argv[1:])
    if argv[0] == 'all':
        for n, generate in GENERATORS.items():
            print(f'== gen {n}', flush=True)
            rc = generate(GEN_ALL_ARGS.get(n, []))
            if rc:
                return rc
        return 0
    name = argv[0]
    if name not in GENERATORS:
        die(f'no generator {name!r}; `tbd.py gen list` shows them')
    return GENERATORS[name](argv[1:]) or 0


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
    tmp = tempfile.mkdtemp(prefix='tbd-gen-check-')
    try:
        shutil.copytree(TOOLS, os.path.join(tmp, 'tools'), ignore=shutil.ignore_patterns('__pycache__'))
        # APFS clone (instant, no extra space); plain copy elsewhere
        if subprocess.run(['cp', '-cR', GAME, os.path.join(tmp, 'pokeTBD')], stderr=subprocess.DEVNULL).returncode:
            shutil.rmtree(os.path.join(tmp, 'pokeTBD'), ignore_errors=True)
            shutil.copytree(GAME, os.path.join(tmp, 'pokeTBD'), symlinks=True,
                            ignore=shutil.ignore_patterns('build', '*.o'))
        for ref in ('pokecrystal', 'pokegold'):         # read-only references
            os.symlink(os.path.join(ROOT, ref), os.path.join(tmp, ref))
        os.makedirs(os.path.join(tmp, '.tbd'))
        game_copy = os.path.join(tmp, 'pokeTBD')     # renders/ and other previews are not compared
        runs = [_tree_hashes(game_copy)]
        for i in (1, 2):
            print(f'== gen all in the copy (run {i} of 2)', flush=True)
            log = os.path.join(tmp, '.tbd', f'gen-all-{i}.log')
            with open(log, 'w') as fh:
                rc = subprocess.run([sys.executable, os.path.join(tmp, 'tools', 'tbd.py'), 'gen', 'all'],
                                    cwd=tmp, stdout=fh, stderr=subprocess.STDOUT, env=ENV).returncode
            if rc:
                print(f'FAILED  gen all exited {rc}; last lines of the log:')
                print(''.join(open(log).readlines()[-15:]), end='')
                keep = True
                return 1
            runs.append(_tree_hashes(game_copy))
        drift = ['pokeTBD/' + f for f in _diff_hashes(runs[0], runs[1])]
        unstable = ['pokeTBD/' + f for f in _diff_hashes(runs[1], runs[2])]
        for f in drift:
            rel = f.removeprefix('pokeTBD/')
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
            print(f'copy kept at {tmp} (compare with: diff -r {tmp}/pokeTBD pokeTBD)')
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
    if os.path.exists(os.path.join(ROOT, name + '.gba')):
        return os.path.join(ROOT, name + '.gba')
    if name == 'release':
        return game('pokefirered.gba')
    for _, n in DEBUG_STARTS:
        if name == n:
            return os.path.join(ROOT, f'pokefirered-debug-{n}.gba')
    die(f'no ROM {name!r} (a path, release, or one of {", ".join(n for _, n in DEBUG_STARTS)})')


def write_syms(dest: str) -> None:
    """Symbol table of the ROM just built, for the emulator (debug ROMs move code around)."""
    out = subprocess.run(['arm-none-eabi-nm', game('pokefirered.elf')], env=ENV,
                         capture_output=True, text=True).stdout
    write(dest, out)


RELEASE_FILES = ('pokefirered.gba', 'pokefirered.elf', 'pokefirered.map', 'pokefirered.sym')


def keep_release() -> tuple[str, list[str]]:
    """Every build writes pokeTBD/pokefirered.gba (where `release` points). Set the release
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


def cmd_rebuild_all(a: argparse.Namespace) -> int:
    config = game('include', 'config.h')
    original = read(config)
    wanted = [(d, n) for d, n in DEBUG_STARTS if not a.names or n in a.names]
    if a.names and len(wanted) != len(a.names):
        die(f'unknown debug start in {a.names}; names are {[n for _, n in DEBUG_STARTS]}')
    on = [d for d, _ in DEBUG_STARTS if re.search(rf'^#define DEBUG_START_AT_{d}\s*$', original, re.M)]
    if on:
        die(f'config.h has {on} switched on; comment it out first so the normal ROM is right')
    failed = 0
    built = []
    keep, had = keep_release()
    try:
        for define, name in wanted:
            off = f'//#define DEBUG_START_AT_{define}\n'
            if original.count(off) != 1:
                die(f'config.h should contain exactly one line {off.strip()!r}')
            write(config, original.replace(off, off[2:]))
            rc, log = make(quiet=True, log_name=f'build-{name}.log')
            if rc == 0:
                shutil.copy(game('pokefirered.gba'), os.path.join(ROOT, f'pokefirered-debug-{name}.gba'))
                write_syms(os.path.join(ROOT, f'pokefirered-debug-{name}.sym'))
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
        write(config, original)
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
            print('ok      pokeTBD/pokefirered.gba (normal ROM)')
        else:
            failed += 1
            print(f'FAILED  normal ROM (log: {os.path.relpath(log, ROOT)})')
            for line in summarize_log(log, 8):
                print('        ' + line)
    if not release_ok and wanted:
        restore_release(keep, had)
        print('kept    pokeTBD/pokefirered.gba (the normal ROM from before)' if 'pokefirered.gba' in had
              else 'note    no normal ROM built (run without --no-release to build one)')
    shutil.rmtree(keep, ignore_errors=True)
    if a.fresh_saves:                       # only the ROMs rebuilt just now
        for name in built:
            sav = os.path.join(ROOT, f'pokefirered-debug-{name}.sav')
            if os.path.exists(sav):
                os.remove(sav)
                print(f'cleared pokefirered-debug-{name}.sav')
    return 1 if failed else 0


def cmd_test(a: argparse.Namespace) -> int:
    tests = sorted(glob.glob(os.path.join(TOOLS, 'tests', '*.c')))
    failed = 0
    for src in tests:
        exe = os.path.join(tempfile.gettempdir(), 'tbd-' + os.path.basename(src)[:-2])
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
# The mGBA app

def cmd_play(a: argparse.Namespace) -> int:
    rom = rom_path(a.rom)
    base = rom[:-4]
    subprocess.call(['pkill', '-x', 'mGBA'])
    time.sleep(1)
    if not a.keep_save and os.path.exists(base + '.sav'):
        os.remove(base + '.sav')
    for png in glob.glob(base + '-*.png'):
        os.remove(png)
    subprocess.check_call(['open', '-g', '-a', 'mGBA', rom])
    print(f'opened {os.path.relpath(rom, ROOT)} in mGBA' + ('' if a.keep_save else ' (fresh save)'))
    return 0


def mgba_shots(rom: str) -> list[str]:
    base = rom_path(rom)[:-4]
    shots = glob.glob(base + '-*.png')
    return sorted(shots, key=lambda f: int(re.findall(r'-(\d+)\.png$', f)[0]) if re.findall(r'-(\d+)\.png$', f) else 0)


def cmd_shot(a: argparse.Namespace) -> int:
    from PIL import Image
    shots = mgba_shots(a.rom)
    if not shots:
        die('no mGBA screenshot for that ROM yet (Audio/Video > Take screenshot in mGBA)')
    shots = shots[-a.last:]
    ims = [Image.open(f).convert('RGB') for f in shots]
    if a.crop:
        x, y, w, h = map(int, a.crop.split(','))
        ims = [im.crop((x, y, x + w, y + h)) for im in ims]
    w, h = ims[0].size
    sheet = Image.new('RGB', (w * len(ims) + 4 * (len(ims) - 1), h), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * (w + 4), 0))
    sheet = sheet.resize((sheet.width * a.scale, sheet.height * a.scale), Image.NEAREST)
    out = a.out or os.path.join(ROOT, 'renders', '_shot.png')
    sheet.save(out)
    print(out)
    for f in shots:
        print('  from ' + os.path.relpath(f, ROOT))
    return 0


# ---------------------------------------------------------------------------------------------
# C constants

_DEFINE_RE = re.compile(r'^[ \t]*#define[ \t]+(\w+)[ \t]+([^\n]*?)[ \t]*(?://.*)?$', re.M)


def defines(*rel_paths: str) -> dict[str, int | None]:
    """#define NAME VALUE from the given game headers, with values evaluated where possible."""
    raw = {}
    for rel in rel_paths:
        for name, value in _DEFINE_RE.findall(read(game(rel))):
            raw.setdefault(name, re.sub(r'/\*.*?\*/', '', value).strip())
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
    number the game uses, as in MAP_* constants and warps) and its map.json, read when first used."""

    def __init__(self, name: str, group: int | None, num: int | None) -> None:
        self.name, self.group, self.num = name, group, num
        self._json = None

    @property
    def json(self) -> Json:
        if self._json is None:
            self._json = json.load(open(game('data', 'maps', self.name, 'map.json')))
        return self._json

    @property
    def id(self) -> str | None:
        return self.json.get('id')

    def __repr__(self) -> str:
        return f'<map {self.name} {self.group}.{self.num}>'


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
    sys.modules.setdefault('tbd', sys.modules['__main__'])
    if argv and argv[0] == '-c':
        g = {'__name__': '__main__', '__builtins__': __builtins__}
        sys.argv = ['-c'] + argv[2:]
        exec(compile(argv[1], '<tbd py -c>', 'exec'), g)
        return 0
    if not argv:
        die('usage: tbd.py py -c CODE | FILE [args]')
    sys.argv = list(argv)
    g = {'__name__': '__main__', '__file__': os.path.abspath(argv[0]), '__builtins__': __builtins__}
    exec(compile(read(argv[0]), argv[0], 'exec'), g)
    return 0


# ---------------------------------------------------------------------------------------------
# Struct layout, as the game is compiled: agbcc itself, so the answer matches the ROM
# (the modern ARM compiler lays some structs out differently, e.g. SaveBlock2.encryptionKey).

def offsetof(type_name: str, fields: Sequence[str] = ()) -> dict[str, int]:
    """{'sizeof': n, field: offset, ...} for a game type, computed by agbcc."""
    lines = ['#include "global.h"', '#include "global.fieldmap.h"', '#include "main.h"',
             f'char tbd_sizeof[sizeof({type_name}) + 1];']
    for i, f in enumerate(fields):
        lines.append(f'char tbd_f{i}[(int)&(({type_name} *)0)->{f} + 1];')
    cpp = subprocess.run(['arm-none-eabi-cpp', '-iquote', 'include', '-Wno-trigraphs', '-DFIRERED', '-DREVISION=0',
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
    if 'tbd_sizeof' not in sizes or len(sizes) != len(fields) + 1:
        die('agbcc: ' + (cc.stderr.strip() or 'no answer (unknown type or field?)'))
    out = {'sizeof': sizes['tbd_sizeof']}
    for i, f in enumerate(fields):
        out[f] = sizes[f'tbd_f{i}']
    return out


def cmd_offsetof(a: argparse.Namespace) -> int:
    for k, v in offsetof(a.type, a.fields).items():
        print(f'{k:24} {v:6}  0x{v:X}')
    return 0


# ---------------------------------------------------------------------------------------------
# Headless emulator: tbd-emu, a small C program on mGBA's core library (source: tools/tbd-emu.c)

EMU_DIR = os.path.join(MGBA_SRC, 'build')
EMU_BIN = os.path.join(EMU_DIR, 'tbd-emu')
EMU_SRC = os.path.join(TOOLS, 'tbd-emu.c')               # the runner's C source (tracked)
EMU_SESSIONS = os.path.join(STATE_DIR, 'emu')
MGBA_CMAKE = ['-DCMAKE_BUILD_TYPE=Release', '-DBUILD_QT=OFF', '-DBUILD_SDL=OFF', '-DBUILD_STATIC=ON',
              '-DBUILD_SHARED=OFF', '-DBUILD_GL=OFF', '-DBUILD_GLES2=OFF', '-DBUILD_GLES3=OFF', '-DUSE_FFMPEG=OFF',
              '-DUSE_LUA=OFF', '-DUSE_SQLITE3=OFF', '-DUSE_ELF=OFF', '-DUSE_LIBZIP=OFF', '-DUSE_MINIZIP=OFF',
              '-DUSE_EDITLINE=OFF', '-DUSE_DISCORD_RPC=OFF', '-DM_CORE_GB=OFF', '-DUSE_EPOXY=OFF',
              '-DUSE_DEBUGGERS=OFF', '-DUSE_GDB_STUB=OFF', '-DUSE_PNG=ON', '-DUSE_ZLIB=ON', '-DENABLE_SCRIPTING=OFF',
              '-DCMAKE_POLICY_VERSION_MINIMUM=3.5', '-DPNG_PNG_INCLUDE_DIR=/opt/homebrew/include']


def emu_build(force: bool = False, quiet: bool = False) -> str:
    lib = os.path.join(EMU_DIR, 'libmgba.a')
    if not os.path.exists(lib):
        if not os.path.isdir(MGBA_SRC):
            die('mGBA source is missing: it goes in PokemonTBD/mgba-src (mGBA 0.10.5 from '
                'github.com/mgba-emu/mgba, git-ignored). Then run `tbd.py emu build`.')
        os.makedirs(EMU_DIR, exist_ok=True)
        print('building libmgba (one time, about a minute)...', file=sys.stderr)
        subprocess.check_call(['cmake', '..'] + MGBA_CMAKE, cwd=EMU_DIR, env=ENV, stdout=subprocess.DEVNULL)
        subprocess.check_call(['make', '-j8', 'mgba'], cwd=EMU_DIR, env=ENV, stdout=subprocess.DEVNULL)
    with open(EMU_SRC, 'rb') as f:              # rebuild whenever tools/tbd-emu.c changes
        digest = hashlib.sha1(f.read()).hexdigest()
    stamp = EMU_BIN + '.sha1'
    if not force and os.path.exists(EMU_BIN) and os.path.exists(stamp) and read(stamp) == digest:
        return EMU_BIN
    subprocess.check_call(['clang', '-O2', '-Wall', '-I', os.path.join(MGBA_SRC, 'include'), '-I', os.path.join(EMU_DIR, 'include'),
                           '-I/opt/homebrew/include', EMU_SRC, lib, '-L/opt/homebrew/lib', '-lpng', '-lz',
                           '-framework', 'CoreFoundation', '-framework', 'Foundation', '-o', EMU_BIN], env=ENV)
    write(stamp, digest)
    if not quiet:
        print(f'built {os.path.relpath(EMU_BIN, ROOT)}')
    return EMU_BIN


class EmuError(ToolError):
    pass


def rom_symbols(rom: str) -> dict[str, int]:
    """name -> address for a ROM: its .sym beside it (written by rebuild-all), else the last build's ELF."""
    sym = rom[:-4] + '.sym'
    if not os.path.exists(sym):
        if os.path.abspath(rom) == game('pokefirered.gba') or not os.path.exists(game('pokefirered.elf')):
            write_syms(sym) if os.path.exists(game('pokefirered.elf')) else None
        else:
            print(f'note: no {os.path.basename(sym)}; using the last build\'s symbols (RAM addresses match, '
                  'ROM code addresses may not). `tbd.py rebuild-all` writes one per ROM.', file=sys.stderr)
            sym = game('pokefirered.sym')
            if not os.path.exists(sym):
                write_syms(sym)
    table = {}
    for line in read(sym).splitlines():
        parts = line.split()
        if len(parts) == 3:
            table[parts[2]] = int(parts[0], 16)
    return table


# Offsets inside the game's structures (from `tbd.py offsetof`; re-check if global.h changes).
SB1_POS, SB1_LOCATION, SB1_MONEY, SB1_FLAGS, SB1_VARS = 0x0, 0x4, 0x290, 0xEE0, 0x1000
SB2_ENCRYPTION_KEY = 0xF20
MON_SIZE, MON_LEVEL, MON_HP = 100, 84, 86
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
    """One running tbd-emu process. cmd() sends a protocol line and returns the reply after 'ok'."""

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
        if self.syms is None:
            self.syms = rom_symbols(self.rom)
        if m.group(1) not in self.syms:
            die(f'unknown symbol {m.group(1)}')
        return self.syms[m.group(1)] + (int(m.group(2), 0) if m.group(2) else 0)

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
            b = self.read(base + i * MON_SIZE, MON_SIZE)
            pid, otid = struct.unpack('<II', b[:8])
            key = pid ^ otid
            sec = b''.join(struct.pack('<I', struct.unpack('<I', b[32 + j:36 + j])[0] ^ key) for j in range(0, 48, 4))
            order = SUBSTRUCT_ORDERS[pid % 24]
            g = sec[order.index('G') * 12:][:12]
            at = sec[order.index('A') * 12:][:12]
            species, item = struct.unpack('<HH', g[:4])
            moves = struct.unpack('<HHHH', at[:8])
            level, hp, maxhp = b[MON_LEVEL], *struct.unpack('<HH', b[MON_HP:MON_HP + 4])
            mons.append({'personality': pid, 'nickname': decode_text(b[8:18]), 'species': species, 'level': level,
                         'hp': hp, 'max_hp': maxhp, 'item': item, 'moves': [m for m in moves if m]})
        return mons


def _names(header: str, prefix: str) -> dict[int, str]:
    out = {}
    for k, v in defines(header).items():
        if k.startswith(prefix) and v is not None and v not in out:
            out[v] = k[len(prefix):]
    return out


def game_state(emu: Emu, flags: Iterable[str] = (), vars_: Iterable[str] = (), var_match: str | None = None) -> dict[str, Any]:  # Any: mixed-type state record (ints, strs, lists, dicts) read by key and dumped as JSON
    fl = defines('include/constants/flags.h')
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
                            'item': items.get(m['item'], m['item']) if m['item'] else None,
                            'moves': [moves.get(v, v) for v in m['moves']]})
    st['kanto_badges'] = [i for i in range(1, 9) if fl.get(f'FLAG_BADGE0{i}_GET') is not None and emu.flag(fl[f'FLAG_BADGE0{i}_GET'])]
    st['johto_badges'] = [i for i in range(1, 9) if fl.get(f'FLAG_JOHTO_BADGE0{i}_GET') is not None and emu.flag(fl[f'FLAG_JOHTO_BADGE0{i}_GET'])]
    st['flags'] = {}
    for f in flags:
        if fl.get(f) is None:
            die(f'unknown flag {f}')
        st['flags'][f] = emu.flag(fl[f])
    st['vars'] = {}
    names = list(vars_)
    if var_match:
        names += sorted(k for k, v in vr.items() if re.search(var_match, k) and v is not None and 0x4000 <= v < 0x8000)
    for v in names:
        if vr.get(v) is None or not 0x4000 <= vr[v] < 0x8000:
            die(f'unknown or non-saved var {v}')
        st['vars'][v] = emu.var(vr[v])
    return st


def print_state(st: dict[str, Any]) -> None:  # Any: mixed-type state record (ints, strs, lists, dicts) read by key and dumped as JSON
    print(f"frame {st['frame']}  {'overworld' if st['overworld'] else 'not in the overworld (menu, battle or script screen)'}")
    print(f"map {st['map']} ({st['map_group']}.{st['map_num']})  x {st['x']} y {st['y']}  money {st['money']}")
    print(f"badges: Kanto {st['kanto_badges'] or 'none'}  Johto {st['johto_badges'] or 'none'}")
    print(f"party ({len(st['party'])}):")
    for m in st['party']:
        print(f"  {m['species']:12} lv{m['level']:>3}  hp {m['hp']:9} {('@' + m['item']) if m['item'] else ''}  "
              f"{', '.join(m['moves'])}" + (f"  \"{m['nickname']}\"" if m['nickname'].upper() != str(m['species']).replace('_', ' ') else ''))
    for k, v in st['flags'].items():
        print(f'  {k} = {v}')
    for k, v in st['vars'].items():
        print(f'  {k} = {v}')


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
  shot [PATH]                screenshot (default .tbd/shots/<session>-<frame>.png)
  read ADDR LEN | r8/r16/r32 ADDR | w8/w16/w32 ADDR VALUE   memory; ADDR may be a symbol (gPlayerParty+4)
  state                      decoded game state (map, position, party, money, badges)
  flag NAME | var NAME       one flag or var from flags.h / vars.h
  savestate PATH | loadstate PATH | savedata PATH | reset | frame
"""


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
        print_state(game_state(emu))
        return None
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
        print(f'session {a.name} ready: tools/tbd.py emu run {a.name} "press A" ...')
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
            for line in lines:
                if line.strip() and not line.strip().startswith('#') and not a.quiet:
                    print(f'> {line.strip()}')
                out = emu_run_line(emu, line, label)
                if out is not None and not a.quiet:
                    print(f'  {out}')
            if a.save:
                emu.raw(f'savestate {os.path.abspath(a.save)}')
            if a.shot:
                print(emu_run_line(emu, 'shot', label))
        elif a.emu_cmd == 'shot':
            print(emu_run_line(emu, 'shot ' + (a.out or ''), label))
        elif a.emu_cmd == 'mem':
            print(emu_run_line(emu, f'read {a.addr} {a.length}' if a.length else f'r32 {a.addr}', label))
        elif a.emu_cmd == 'state':
            st = game_state(emu, a.flag, a.var, a.vars)
            print(json.dumps(st, indent=1) if a.json else '', end='\n' if a.json else '')
            if not a.json:
                print_state(st)
        if session and a.emu_cmd == 'run' and not a.no_save:
            emu.raw(f"savestate {os.path.join(session_dir(session), 'state.ss')}")
    finally:
        emu.close()
    return 0


# ---------------------------------------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog='tools/tbd.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', metavar='COMMAND')

    b = s.add_parser('build', help='build the ROM under the shared lock')
    b.add_argument('-q', '--quiet', action='store_true', help='log to .tbd/build.log; print exit code, errors, undefined labels')
    b.add_argument('make_args', nargs='*')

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

    pl = s.add_parser('play', help='open a ROM in the mGBA app')
    pl.add_argument('rom')
    pl.add_argument('--keep-save', action='store_true')

    sh = s.add_parser('shot', help='enlarge or tile the newest mGBA app screenshots')
    sh.add_argument('rom')
    sh.add_argument('out', nargs='?')
    sh.add_argument('--last', type=int, default=1)
    sh.add_argument('--crop', help='X,Y,W,H in GBA pixels')
    sh.add_argument('--scale', type=int, default=2)

    m = s.add_parser('mapinfo', help="a map's events and any undefined script labels")
    m.add_argument('map')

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
    es.add_parser('build', help='(re)build tbd-emu')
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

    for name, fn in PASSTHROUGH.items():
        s.add_parser(name, help=f'({fn.__name__}; arguments pass through)', add_help=False)
    s.add_parser('gen', help='run a generator: gen list | gen NAME [args] | gen all', add_help=False)
    s.add_parser('py', help='run Python with `import tbd` giving this file\'s functions', add_help=False)
    return p


def emu_run_args(eu: argparse.ArgumentParser) -> None:
    eu.add_argument('target')
    eu.add_argument('commands', nargs='*')
    eu.add_argument('-s', '--script', help='file of commands, one per line')
    eu.add_argument('--sav')
    eu.add_argument('--load', help='load this save state first')
    eu.add_argument('--save', help='save a state here at the end')
    eu.add_argument('--shot', action='store_true', help='screenshot at the end')
    eu.add_argument('--no-save', action='store_true', help="don't update the session's state")
    eu.add_argument('-q', '--quiet', action='store_true')


def main(argv: list[str]) -> int:
    try:
        if argv and argv[0] in PASSTHROUGH:
            return PASSTHROUGH[argv[0]](argv[1:]) or 0
        if argv and argv[0] == 'gen':
            return cmd_gen(argv[1:])
        if argv and argv[0] == 'py':
            return cmd_py(argv[1:])
        if argv[:2] == ['emu', 'run']:
            # commands and options may come in any order
            rp = argparse.ArgumentParser(prog='tools/tbd.py emu run')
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
        return {'build': cmd_build, 'rebuild-all': cmd_rebuild_all, 'test': cmd_test, 'play': cmd_play,
                'shot': cmd_shot, 'mapinfo': cmd_mapinfo, 'free-ids': cmd_free_ids, 'offsetof': cmd_offsetof,
                'sub': cmd_sub, 'emu': cmd_emu, 'check': cmd_check}[a.cmd](a)
    except ToolError as e:
        print(f'tbd: {e}', file=sys.stderr)
        return 1


# ---------------------------------------------------------------------------------------------
# Checks: repeatable emulator smoke tests (tbd.py check NAME)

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
    letters, problem = [], None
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
        letters.append('ABCDEFGHIJKLMNOPQRSTUVWXYZ!?'[unown_letter(mon['personality'])])
    if not problem and any(c > 'K' for c in letters):
        problem = f"letters {''.join(letters)}: Kabuto alone unlocks only A-K"
    yield f"wild Unown after Kabuto are A-K ({''.join(letters) or 'none'})", problem


CHECKS = {'ilex': ('ilexforest', ILEX_SOURCES, check_ilex),
          'ruins': ('violetcity', RUINS_SOURCES, check_ruins)}


def cmd_check(a: argparse.Namespace) -> int:
    rom_name, sources, run = CHECKS[a.what]
    if a.build:
        rc = cmd_rebuild_all(argparse.Namespace(names=[rom_name], no_release=True, keep_going=False,
                                                fresh_saves=False))
        if rc:
            return rc
    rom = os.path.join(ROOT, f'pokefirered-debug-{rom_name}.gba')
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


# =============================================================================================
# Generators and tools (formerly separate scripts): ordinary functions. Entry points are
# gen_NAME(argv) for `tbd.py gen NAME` and cmd_NAME(argv) for the commands in PASSTHROUGH.
# =============================================================================================


# ---------------------------------------------------------------------------------------------
# jmap

WALK = 3 << 12
SOLID = 1 << 10
WATER = 1 << 12
T, G, P, R = 'T', '.', ':', '"'   # plan letters: tree, grass, town ground, tall grass


def load(layout_dir: str, w: int) -> list[list[int]]:
    d = open(os.path.join(GAME, 'data/layouts', layout_dir, 'map.bin'), 'rb').read()
    b = struct.unpack('<%dH' % (len(d) // 2), d)
    return [list(b[i:i + w]) for i in range(0, len(b), w)]


# Border of most Johto outdoor maps: FireRed's tree block, impassable.
TREE_BORDER = (0x01C | SOLID, 0x01D | SOLID, 0x014 | SOLID, 0x015 | SOLID)


def write_layout_bins(name: str, rows: list[list[int]], border: str | Sequence[int]) -> str:
    """Write data/layouts/NAME/map.bin and border.bin, the one place FireRed's packing lives.

    rows: the block grid, each block a u16 (bits 0-9 metatile, 10-11 collision, 12-15 elevation),
    written little-endian row by row. border: four block values (2x2, row by row), or the name of
    an existing layout whose border.bin is copied. Returns the layout directory."""
    out = os.path.join(GAME, 'data/layouts', name)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'map.bin'), 'wb') as fh:
        for row in rows:
            fh.write(struct.pack('<%dH' % len(row), *row))
    if isinstance(border, str):
        shutil.copyfile(os.path.join(GAME, 'data/layouts', border, 'border.bin'), os.path.join(out, 'border.bin'))
    else:
        with open(os.path.join(out, 'border.bin'), 'wb') as fh:
            fh.write(struct.pack('<4H', *border))
    return out


def layouts_json_upsert(entries: Iterable[dict[str, str | int]]) -> None:
    """Put layouts.json entries for new layouts in place (same id replaced, else appended)."""
    lj_path = os.path.join(GAME, 'data/layouts/layouts.json')
    lj = json.load(open(lj_path))
    for entry in entries:
        have = [i for i, l in enumerate(lj['layouts']) if l and l.get('id') == entry['id']]
        if have:
            lj['layouts'][have[0]] = entry
        else:
            lj['layouts'].append(entry)
    with open(lj_path, 'w') as fh:
        json.dump(lj, fh, indent=2)
        fh.write('\n')


def layout_entry(name: str, lid: str, rows: list[list[int]], pri: str, sec: str) -> dict[str, str | int]:
    """The layouts.json entry for a generated 2x2-border layout."""
    return {"id": lid, "name": name + '_Layout', "width": len(rows[0]), "height": len(rows),
            "border_width": 2, "border_height": 2, "primary_tileset": pri, "secondary_tileset": sec,
            "border_filepath": "data/layouts/%s/border.bin" % name,
            "blockdata_filepath": "data/layouts/%s/map.bin" % name}


# ':' ground styles: tile for (edge/corner case) -> metatile id
GROUND = {
    # Pallet Town's light ground (secondary gTileset_PalletTown)
    # (w is 0x2AE, as beside trees: 0x295 is the inner edge of a grass patch inside the ground,
    # its border three quarters across, and left a notch under the nw/sw corners)
    'pallet': dict(nw=0x2A6, ne=0x28F, sw=0x2B6, se=0x29F, n=0x28E, s=0x29E, w=0x2AE, w_tree=0x2AE, e=0x297,
                   d_nw=0x2BE, d_ne=0x2BF, d_sw=0x2C6, d_se=0x2C7, full=0x296),
    # grey pavement of the General tileset (as in Viridian City)
    'pavement': dict(nw=0x165, ne=0x167, sw=0x175, se=0x177, n=0x166, s=0x176, w=0x16D, w_tree=0x16D, e=0x16F,
                     d_nw=0x195, d_ne=0x196, d_sw=0x19D, d_se=0x19E, full=0x16E),
    # light sand patch on grass of the General tileset (as on Route 4); ids learned from FireRed's maps
    'sand': dict(nw=0x0D3, ne=0x0D5, sw=0x0E3, se=0x0E5, n=0x0D4, s=0x0E4, w=0x0DB, w_tree=0x0DB, e=0x0DD,
                 d_nw=0x102, d_ne=0x103, d_sw=0x104, d_se=0x105, full=0x0DC),
}


class Map:
    def __init__(self, plan: list[str], ground: str = 'pallet') -> None:
        self.g = GROUND[ground]
        self.plan = plan
        self.W, self.H = len(plan[0]), len(plan)
        for i, r in enumerate(plan):
            assert len(r) == self.W, ('row length', i, len(r))
        self.pathlike = set()
        self.warnings = []
        self.m = None

    def at(self, x: int, y: int, outside: str = 'T') -> str:
        if not (0 <= x < self.W and 0 <= y < self.H):
            return outside
        return self.plan[y][x]

    # --- trees -----------------------------------------------------------
    def is_tree(self, x: int, y: int) -> bool:
        return self.at(x, y) == 'T'

    def tree(self, x: int, y: int) -> int:
        bx, by = x & ~1, y & ~1
        assert all(self.at(bx + i, by + j) == 'T' for i in (0, 1) for j in (0, 1)), ('misaligned tree', x, y)
        above, below = self.is_tree(x, by - 1), self.is_tree(x, by + 2)
        lopen, ropen = not self.is_tree(bx - 1, y), not self.is_tree(bx + 2, y)
        if y % 2 == 0:
            if not above:
                return 0x00E if x % 2 == 0 else 0x00F
            return (0x01E if lopen else 0x01C) if x % 2 == 0 else (0x01F if ropen else 0x01D)
        if below:
            return (0x016 if lopen else 0x014) if x % 2 == 0 else (0x017 if ropen else 0x015)
        return (0x026 if lopen else 0x024) if x % 2 == 0 else (0x027 if ropen else 0x025)

    # --- light town ground -------------------------------------------------
    def is_path(self, x: int, y: int) -> bool:
        return self.at(x, y, '#') == ':' or (x, y) in self.pathlike

    def path(self, x: int, y: int) -> int:
        P = self.is_path
        n, s, w, e = not P(x, y - 1), not P(x, y + 1), not P(x - 1, y), not P(x + 1, y)
        if (n and s) or (w and e):
            self.warnings.append(('1-wide path', x, y))
        g = self.g
        if n and w: return g['nw']
        if n and e: return g['ne']
        if s and w: return g['sw']
        if s and e: return g['se']
        if n: return g['n']
        if s: return g['s']
        if w: return g['w_tree'] if self.at(x - 1, y) == 'T' else g['w']
        if e: return g['e']
        d = [g[t] for t, (dx, dy) in (('d_nw', (-1, -1)), ('d_ne', (1, -1)), ('d_sw', (-1, 1)), ('d_se', (1, 1)))
             if not P(x + dx, y + dy)]
        if len(d) > 1:
            self.warnings.append(('two inner corners', x, y))
        return d[0] if d else g['full']

    # --- water ---------------------------------------------------------------
    def land(self, x: int, y: int) -> bool:
        return self.at(x, y, '~') != '~'

    def water(self, x: int, y: int) -> int:
        L = self.land
        n, w, e = L(x, y - 1), L(x - 1, y), L(x + 1, y)
        if L(x, y + 1) and self.at(x, y + 1) != '.':
            self.warnings.append(('water above non-grass', x, y))
        if w and e:
            self.warnings.append(('1-wide water', x, y))
        if n and w: return 0x122
        if n and e: return 0x121
        if n: return 0x123
        # a west/east shore whose land tile is itself a south shore (water above it) turns
        # the corner here, beside that land tile, as in FireRed's Safari Zone and Route 12
        if w: return 0x12A if L(x - 1, y - 1) else 0x129
        if e: return 0x12C if L(x + 1, y - 1) else 0x128
        if L(x - 1, y - 1): return 0x131
        if L(x + 1, y - 1): return 0x130
        return 0x12B

    # --- everything ------------------------------------------------------------
    def cell(self, x: int, y: int) -> int:
        c, at = self.at(x, y), self.at
        if c == 'T':
            return self.tree(x, y) | SOLID
        if c == '.':
            if at(x, y - 1, '#') == '~':
                return 0x133 | WALK          # shore lip below water
            return ((0x008, 0x009), (0x010, 0x011))[y % 2][x % 2] | WALK
        if c == '"':
            return 0x00D | WALK
        if c == ':':
            return self.path(x, y) | WALK
        if c == '~':
            return self.water(x, y) | WATER
        if c == 'v':
            l, r = at(x - 1, y), at(x + 1, y)
            if l not in 'vw' and r in 've':
                return 0x0B0 | SOLID
            if l in 'vw' and r not in 've':
                return 0x0B1 | SOLID
            assert l in 'vw' and r in 've', ('single ledge', x, y)
            return 0x087 | SOLID
        if c == '>':
            return (0x086 if at(x, y - 1) == '>' else 0x084) | SOLID
        if c == '<':
            return (0x085 if at(x, y - 1) == '<' else 0x083) | SOLID
        if c == 'e':
            return 0x08E | SOLID
        if c == 'w':
            return 0x08D | SOLID
        if c == 'S':
            return 0x002 | SOLID
        if c == 'F':
            return 0x005 | SOLID
        raise ValueError(c)

    def build(self) -> list[list[int]]:
        self.m = [[self.cell(x, y) for x in range(self.W)] for y in range(self.H)]
        return self.m

    def stamp(self, src: list[list[int]], sx: int, sy: int, w: int, h: int, x: int, y: int) -> None:
        for j in range(h):
            for i in range(w):
                self.m[y + j][x + i] = src[sy + j][sx + i]

    def write(self, name: str) -> None:
        out = write_layout_bins(name, self.m, TREE_BORDER)
        for w in self.warnings:
            print('WARNING', w)
        print('wrote', out, self.W, 'x', self.H)


_pallet = None
_viridian = None


def pallet() -> list[list[int]]:
    global _pallet
    _pallet = _pallet or load('PalletTown', 24)
    return _pallet


def viridian() -> list[list[int]]:
    global _viridian
    _viridian = _viridian or load('ViridianCity', 48)
    return _viridian


def house(mp: Map, x: int, y: int) -> None:
    """Pallet house + mailbox with its path ring, 8x6. Door at (x+3, y+4), mailbox (x+1, y+4)."""
    mp.stamp(pallet(), 3, 3, 8, 6, x, y)


def center(mp: Map, x: int, y: int) -> None:
    """Pokemon Center exterior 5x5 on grass. Door at (x+2, y+4)."""
    for i, t in enumerate((0x17B, 0x17C, 0x17D, 0x17E, 0x17F)):
        mp.m[y][x + i] = t | WALK
    mp.stamp(viridian(), 24, 23, 5, 4, x, y + 1)


def mart(mp: Map, x: int, y: int) -> None:
    """Poke Mart exterior 4x4 on grass. Door at (x+2, y+3)."""
    mp.stamp(viridian(), 34, 16, 4, 4, x, y)


def fence_sign(mp: Map, x: int, y: int) -> None:
    """Sign with fence ends on a grass lip (as below Oak's lab); sign block at (x, y)."""
    for i, t in enumerate((0x2C7, 0x29E, 0x2C6)):
        mp.m[y - 1][x - 1 + i] = t | WALK
    p = pallet()
    mp.m[y][x - 1], mp.m[y][x], mp.m[y][x + 1] = p[16][12], p[16][16], p[16][19]


def house_v(mp: Map, x: int, y: int) -> None:
    """Viridian-style house on grass, 6x4 (left column is hedge/gap). Door at (x+2, y+3)."""
    v = viridian()
    mp.stamp(v, 24, 15, 5, 1, x + 1, y)     # roof-top row of the school: same roof, grass behind it
    mp.stamp(v, 23, 9, 6, 3, x, y + 1)


def school_v(mp: Map, x: int, y: int) -> None:
    """Viridian's school building on grass, 6x5 (last row is its flower bed). Door at (x+2, y+3)."""
    mp.stamp(viridian(), 23, 15, 6, 5, x, y)


def gym_v(mp: Map, x: int, y: int) -> None:
    """Viridian's Gym on grass, 6x5. Door at (x+3, y+4); Gym sign block at (x-1, y+4)."""
    v = viridian()
    mp.stamp(v, 33, 6, 6, 5, x, y)
    mp.stamp(v, 32, 9, 1, 2, x - 1, y + 3)


def gate_ew(mp: Map, x: int, y: int) -> None:
    """East-west gate building from Route 8, 8x6 (last row is the fence). The side entrance
    tiles are (x, y+3) on the west face and (x+7, y+3) on the east face."""
    mp.stamp(load('Route8', 72), 0, 7, 8, 6, x, y)


def tall_building(mp: Map, x: int, y: int) -> None:
    """The big striped-roof building from Route 22 (League gate), 9x7; the roof has no top
    edge, so it must run off the top of the map. Door at (x+4, y+5); row y+6 is the steps."""
    mp.stamp(load('Route22', 48), 4, 0, 9, 7, x, y)


def cave_mound(mp: Map, x: int, y: int, enterable: bool = False) -> None:
    """5x3 rock mound with a cave mouth at (x+2, y+2); solid unless enterable (then it needs a warp)."""
    rows = ((0x068, 0x069, 0x069, 0x069, 0x06A), (0x070, 0x071, 0x071, 0x071, 0x072), (0x078, 0x079, 0x0A9, 0x079, 0x07A))
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            mp.m[y + j][x + i] = t | SOLID
    if enterable:
        mp.m[y + 2][x + 2] = 0x0A9 | WALK


def seg(*parts: str | tuple[str, int]) -> str:
    """Build a plan row from (char, count) pairs / strings."""
    return ''.join(p if isinstance(p, str) else p[0] * p[1] for p in parts)


def reach(m: list[list[int]], start: tuple[int, int], jumps: bool = True
          ) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    """Flood fill over walkable (elevation 3, no collision) cells, hopping ledges."""
    W, H = len(m[0]), len(m)
    J = {0x87: (0, 1), 0xB0: (0, 1), 0xB1: (0, 1), 0x86: (1, 0), 0x84: (1, 0), 0x85: (-1, 0), 0x83: (-1, 0)}
    walk = lambda x, y: 0 <= x < W and 0 <= y < H and not m[y][x] & 0xC00 and m[y][x] >> 12 == 3
    assert walk(*start), ('start not walkable', start)
    seen, q = {start}, [start]
    while q:
        x, y = q.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if walk(nx, ny):
                n = (nx, ny)
            elif jumps and 0 <= nx < W and 0 <= ny < H and J.get(m[ny][nx] & 0x3FF) == (dx, dy):
                n = (nx + dx, ny + dy)
                assert walk(*n), ('bad ledge landing', n)
            else:
                continue
            if n not in seen:
                seen.add(n); q.append(n)
    allw = {(x, y) for x in range(W) for y in range(H) if walk(x, y)}
    return seen, allw


# ---------------------------------------------------------------------------------------------
# cave_tiles

SOURCES = (('MtMoon_1F', 48), ('MtMoon_B1F', 49), ('MtMoon_B2F', 48))
N8 = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))
EXT = N8 + ((0, 2), (-1, 2), (1, 2), (0, -2))
_tab = None


def _cls(v: int) -> str:
    return '.' if (not v & 0xC00 and v >> 12 == 3) else '#'


def table() -> tuple[collections.defaultdict[str, collections.Counter[int]], collections.defaultdict[str, collections.Counter[int]],
                     collections.Counter[int], collections.Counter[int]]:
    global _tab
    if _tab:
        return _tab
    full, small, floor = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter()
    roof = collections.Counter()
    for name, w in SOURCES:
        m = load(name, w)
        h = len(m)
        at = lambda x, y: _cls(m[y][x]) if 0 <= x < w and 0 <= y < h else '#'
        for y in range(h):
            for x in range(w):
                v = m[y][x]
                if _cls(v) == '.':
                    floor[v] += 1
                    continue
                if v >> 12 != 0:        # skip water / odd elevations
                    continue
                full[''.join(at(x + dx, y + dy) for dx, dy in EXT)][v] += 1
                k8 = ''.join(at(x + dx, y + dy) for dx, dy in N8)
                small[k8][v] += 1
                if k8 == '########' and any(at(x + dx, y + dy) == '.' for dx in range(-2, 3) for dy in range(-2, 3)):
                    roof[v] += 1            # top of a rock mass, close to floor (not the outer void)
    _tab = (full, small, floor, roof)
    return _tab


def cave_build(plan: list[str]) -> tuple[list[list[int]], int]:
    full, small, floor, roof = table()
    W, H = len(plan[0]), len(plan)
    at = lambda x, y: plan[y][x] if 0 <= x < W and 0 <= y < H else '#'
    fl = floor.most_common(1)[0][0]
    solid = small['########'].most_common(1)[0][0]
    out, miss = [], 0
    for y in range(H):
        row = []
        for x in range(W):
            if at(x, y) == '.':
                row.append(fl)
                continue
            k = ''.join(at(x + dx, y + dy) for dx, dy in EXT)
            if k in full:
                row.append(full[k].most_common(1)[0][0])
            elif k[:8] in small:
                row.append(small[k[:8]].most_common(1)[0][0])
            else:
                # ignore diagonals that are not next to an open side
                best = None
                for kk, c in small.items():
                    d = sum(a != b for a, b in zip(kk, k[:8]))
                    if all(kk[i] == k[i] for i in (1, 3, 4, 6)) and (best is None or d < best[0]):
                        best = (d, c.most_common(1)[0][0])
                row.append(best[1] if best else solid)
                miss += 1
        out.append(row)
    # Solid rock away from any floor: Mt. Moon leaves the far outside black; inside a room that
    # reads as a hole, so every such cell gets the light rock-top tile instead.
    TOP = 0x06A3
    voids = {solid & 0x3FF, 0x2F2}
    nearfloor = lambda x, y: any(at(x + dx, y + dy) == '.' for dx in (-1, 0, 1) for dy in (-1, 0, 1))
    for y in range(H):
        for x in range(W):
            if at(x, y) != '#' or out[y][x] & 0x3FF not in voids:
                continue
            if nearfloor(x, y):
                side = [dx for dx in (-1, 1) if at(x + dx, y) == '.']
                for dy in (1, -1, 2, -2):
                    if 0 <= y + dy < H and at(x, y + dy) == '#' and out[y + dy][x] & 0x3FF not in voids and \
                            all(at(x + dx, y + dy) == '.' for dx in side):
                        out[y][x] = out[y + dy][x]
                        break
            else:
                out[y][x] = TOP
    return out, miss


# ---------------------------------------------------------------------------------------------
# Appending our own tiles to a FireRed secondary tileset (Sprout Tower, Ruins of Alph, Ilex Forest)

def append_tileset(ts_dir: str, orig_tiles: int, orig_metatiles: int, tiles: list[list[list[int]]],
                   metas: list[int], attrs: list[int]) -> None:
    """Rewrite a secondary tileset as its first ORIG_TILES tiles and ORIG_METATILES metatiles
    (the game's own, never changed) followed by ours, so a rerun replaces what the last run added.

    tiles: 8x8 grids of colour indices, appended to tiles.png from tile ORIG_TILES on.
    metas: metatile entries (u16, 8 per metatile: 4 bottom then 4 top) for metatiles.bin.
    attrs: one u32 per new metatile for metatile_attributes.bin."""
    from PIL import Image
    png = Image.open(os.path.join(ts_dir, 'tiles.png'))
    assert png.mode == 'P' and png.width == 128 and orig_tiles % 16 == 0 and png.height >= orig_tiles // 2, png.size
    out = Image.new('P', (128, (orig_tiles + len(tiles) + 15) // 16 * 8), 0)
    out.putpalette(png.getpalette())
    out.paste(png.crop((0, 0, 128, orig_tiles // 2)), (0, 0))
    px = out.load()
    for k, g in enumerate(tiles):
        t = orig_tiles + k
        for y in range(8):
            for x in range(8):
                px[(t % 16) * 8 + x, (t // 16) * 8 + y] = g[y][x]
    out.save(os.path.join(ts_dir, 'tiles.png'), bits=4)
    for fn, fmt, per, new in (('metatiles.bin', 'H', 8, metas), ('metatile_attributes.bin', 'I', 1, attrs)):
        path = os.path.join(ts_dir, fn)
        size = struct.calcsize('<' + fmt)
        d = open(path, 'rb').read()[:orig_metatiles * per * size]
        assert len(d) == orig_metatiles * per * size
        open(path, 'wb').write(d + struct.pack('<%d%s' % (len(new), fmt), *new))


def plain_metatiles(specs: Iterable[tuple[str, int, list[list[int]], int]], first_tile: int
                    ) -> tuple[list[list[list[int]]], list[int], list[int]]:
    """(name, palette, 16x16 pixels, attributes) specs -> append_tileset's tiles, metas, attrs:
    each metatile is four fresh tiles on its bottom layer and an empty top layer."""
    tiles, metas, attrs = [], [], []
    for name, pal, g, attr in specs:
        for q in range(4):
            qx, qy = (q % 2) * 8, (q // 2) * 8
            metas.append((640 + first_tile + len(tiles)) | (pal << 12))
            tiles.append([row[qx:qx + 8] for row in g[qy:qy + 8]])
        metas += [0, 0, 0, 0]
        attrs.append(attr)
    return tiles, metas, attrs


# ---------------------------------------------------------------------------------------------
# gen_tower_tiles

tower_tiles_TS = os.path.join(GAME, 'data/tilesets/secondary/pewter_gym')
tower_tiles_ORIG_TILES, tower_tiles_ORIG_METATILES = 208, 101
FIRST_TILE = 640 + tower_tiles_ORIG_TILES
tower_tiles_FIRST_METATILE = 640 + tower_tiles_ORIG_METATILES          # 0x2E5

# ---- palettes (index 0 is transparent) -------------------------------------------------
WOOD = [(0, 0, 0), (36, 24, 20), (96, 64, 44), (128, 90, 60), (156, 116, 80), (72, 48, 34), (70, 44, 30),
        (112, 74, 46), (160, 116, 76), (200, 160, 112), (30, 22, 26), (50, 38, 42), (56, 30, 26),
        (92, 50, 38), (216, 184, 96), (248, 240, 216)]
SKY = [(0, 0, 0), (8, 8, 16), (160, 208, 248), (224, 240, 255), (255, 255, 255), (88, 152, 232),
       (64, 112, 192), (48, 36, 28), (120, 84, 52), (168, 124, 76), (208, 168, 112), (232, 204, 152),
       (96, 64, 40), (150, 150, 164), (204, 204, 212), (96, 96, 116)]
PAL_WOOD, PAL_SKY = 10, 11


def tower_tiles_blank(c: int) -> list[list[int]]:
    return [[c] * 16 for _ in range(16)]


def planks(body: int = 3, light: int = 4, seam: int = 5, dark: int = 2) -> list[list[int]]:
    g = tower_tiles_blank(body)
    for y in range(16):
        band = y // 8
        for x in range(16):
            if y % 8 == 7:
                g[y][x] = seam
            elif y % 8 == 0:
                g[y][x] = light
            elif x == (5 if band == 0 else 12):
                g[y][x] = seam
    for x, y in ((2, 3), (9, 5), (14, 2), (6, 11), (1, 13), (10, 12)):
        g[y][x] = dark
    return g


def posts() -> list[list[int]]:
    """Palisade wall: two rounded log posts side by side."""
    g = tower_tiles_blank(10)
    shade = [1, 6, 7, 8, 9, 8, 7, 1]
    for y in range(16):
        for x in range(16):
            px = x % 8
            c = shade[px]
            if y == 0:
                c = 1 if 2 <= px <= 5 else 10
            elif y == 1:
                c = 1 if px in (1, 6) else (9 if 2 <= px <= 5 else 10)
            elif y == 2 and 2 <= px <= 5:
                c = 9
            elif y == 15:
                c = 1
            elif y == 14 and px not in (0, 7):
                c = 6
            g[y][x] = c
    return g


def void() -> list[list[int]]:
    g = tower_tiles_blank(10)
    for y in range(16):
        for x in range(16):
            if y % 4 == 3 or (x + (4 if (y // 4) % 2 else 0)) % 8 == 7:
                g[y][x] = 11
    return g


def pillar(left: bool, top: bool = False, bottom: bool = False) -> list[list[int]]:
    """Half of the big central pillar (2 blocks wide)."""
    ramp = [1, 12, 12, 13, 13, 13, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9]     # edge -> centre
    g = tower_tiles_blank(13)
    for y in range(16):
        for x in range(16):
            c = ramp[x] if left else ramp[15 - x]
            if (y % 8 == 3) and c not in (1,):
                c = 12 if c in (12, 13) else 13 if c == 7 else 7 if c == 8 else 8
            if top and y == 0:
                c = 1
            if top and y == 1 and c != 1:
                c = 9
            if bottom and y >= 13:
                c = 1 if y == 15 else 6
            g[y][x] = c
    return g


def ladder() -> list[list[int]]:
    g = planks()
    for y in range(1, 15):
        for x in (3, 12):
            g[y][x] = 1
        for x in (4, 11):
            g[y][x] = 9
        if y % 3 == 1:
            for x in range(5, 11):
                g[y][x] = 8
        elif y % 3 == 2:
            for x in range(5, 11):
                g[y][x] = 1
        else:
            for x in range(5, 11):
                g[y][x] = 10       # dark opening between the rungs
    return g


def mat(g: list[list[int]], c1: int, c2: int, outline: int) -> list[list[int]]:
    for y in range(4, 15):
        for x in range(1, 15):
            g[y][x] = outline if y in (4, 14) or x in (1, 14) else (c2 if y in (5, 13) or x in (2, 13) else c1)
    return g


def tower_tiles_statue(g: list[list[int]], stone: int, light: int, dark: int, outline: int) -> list[list[int]]:
    """A sprout-shaped statue on a pedestal."""
    for y in range(11, 16):                     # pedestal
        for x in range(3, 13):
            g[y][x] = outline if y in (11, 15) or x in (3, 12) else (light if y == 12 else stone)
    for y in range(6, 11):                      # stem
        g[y][7] = stone; g[y][8] = dark; g[y][6] = outline; g[y][9] = outline
    for (x0, x1, y) in ((6, 9, 0), (5, 10, 1), (4, 11, 2), (4, 11, 3), (4, 11, 4), (5, 10, 5), (6, 9, 6)):   # bulb head
        for x in range(x0, x1 + 1):
            g[y][x] = outline if x in (x0, x1) or y == 0 else (light if x < 8 and y < 4 else stone)
    for x, y in ((3, 8), (2, 7), (12, 8), (13, 7)):     # leaves
        g[y][x] = stone
    for x, y in ((4, 9), (5, 9), (10, 9), (11, 9), (3, 9), (12, 9)):
        g[y][x] = outline
    return g


def sky(variant: int) -> list[list[int]]:
    """The open drop around the walkways: plain black, as in Crystal's gym."""
    return tower_tiles_blank(1)


def sky_shadow() -> list[list[int]]:
    """Void directly below a walkway: the walkway's lit front edge, then black."""
    g = sky(2)
    for x in range(16):
        g[0][x] = 11
        g[1][x] = 10
        g[2][x] = 9 if x % 8 != 5 else 12
        g[3][x] = 8
        g[4][x] = 12
        g[5][x] = 7
    return g


def walkway() -> list[list[int]]:
    g = planks(body=9, light=10, seam=12, dark=8)
    return g


def stone_wall() -> list[list[int]]:
    g = tower_tiles_blank(13)
    for y in range(16):
        for x in range(16):
            if y % 8 == 7 or (x + (4 if (y // 8) % 2 else 0)) % 8 == 7:
                g[y][x] = 15
            elif y % 8 == 0:
                g[y][x] = 14
    return g


# name, palette, pixel drawing (called by write), attributes (behaviour | encounter<<24 | layer<<29)
ENC_FLOOR = 0x0100000B        # MB_INDOOR_ENCOUNTER + land encounters (whole floor is an encounter area)
tower_tiles_SPECS = [
    ('TOWER_FLOOR', PAL_WOOD, lambda: planks(), ENC_FLOOR),
    ('TOWER_DAIS', PAL_WOOD, lambda: planks(body=4, light=9, seam=3, dark=3), ENC_FLOOR),
    ('TOWER_POSTS', PAL_WOOD, lambda: posts(), 0),
    ('TOWER_VOID', PAL_WOOD, lambda: void(), 0),
    ('TOWER_PILLAR_TL', PAL_WOOD, lambda: pillar(True, top=True), 0),
    ('TOWER_PILLAR_TR', PAL_WOOD, lambda: pillar(False, top=True), 0),
    ('TOWER_PILLAR_L', PAL_WOOD, lambda: pillar(True), 0),
    ('TOWER_PILLAR_R', PAL_WOOD, lambda: pillar(False), 0),
    ('TOWER_PILLAR_BL', PAL_WOOD, lambda: pillar(True, bottom=True), 0),
    ('TOWER_PILLAR_BR', PAL_WOOD, lambda: pillar(False, bottom=True), 0),
    ('TOWER_LADDER', PAL_WOOD, lambda: ladder(), 0x61),                       # MB_LADDER
    ('TOWER_STATUE', PAL_WOOD, lambda: tower_tiles_statue(planks(), 14, 15, 7, 1), 0),
    ('TOWER_MAT', PAL_WOOD, lambda: mat(planks(), 13, 14, 1), 0x65),          # MB_SOUTH_ARROW_WARP
    ('GYM_SKY_A', PAL_SKY, lambda: sky(0), 0),
    ('GYM_SKY_B', PAL_SKY, lambda: sky(1), 0),
    ('GYM_SKY_PLAIN', PAL_SKY, lambda: sky(2), 0),
    ('GYM_SKY_SHADOW', PAL_SKY, lambda: sky_shadow(), 0),
    ('GYM_WALKWAY', PAL_SKY, lambda: walkway(), 0),
    ('GYM_WALL', PAL_SKY, lambda: stone_wall(), 0),
    ('GYM_STATUE', PAL_SKY, lambda: tower_tiles_statue(walkway(), 13, 14, 15, 7), 0),
    ('GYM_MAT', PAL_SKY, lambda: mat(walkway(), 5, 2, 7), 0x65),
]
tower_tiles_METATILE = {name: tower_tiles_FIRST_METATILE + i for i, (name, *_rest) in enumerate(tower_tiles_SPECS)}


def tower_tiles_write() -> None:
    specs = [(name, pal, draw(), attr) for name, pal, draw, attr in tower_tiles_SPECS]   # draw the art first
    # palettes
    for n, pal in ((PAL_WOOD, WOOD), (PAL_SKY, SKY)):
        with open(os.path.join(tower_tiles_TS, 'palettes/%02d.pal' % n), 'w', newline='') as f:
            f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in pal))
    # tiles, metatiles and their attributes
    ntiles = len(tower_tiles_SPECS) * 4
    append_tileset(tower_tiles_TS, tower_tiles_ORIG_TILES, tower_tiles_ORIG_METATILES,
                   *plain_metatiles(specs, tower_tiles_ORIG_TILES))
    print('pewter_gym tileset: %d tiles, %d metatiles (%s..%s new)' % (
        tower_tiles_ORIG_TILES + ntiles, tower_tiles_ORIG_METATILES + len(tower_tiles_SPECS), hex(tower_tiles_FIRST_METATILE), hex(tower_tiles_FIRST_METATILE + len(tower_tiles_SPECS) - 1)))


def gen_tower_tiles(argv: Sequence[str] = ()) -> None:
    """Adds our own FireRed-style tiles for Sprout Tower's interior and Violet Gym to the
    dojo tileset (data/tilesets/secondary/pewter_gym, shared by Pewter Gym and the Saffron Dojo).

    Nothing existing is changed: the original 208 tiles and 101 metatiles stay as they are; new
    tiles and metatiles are appended, and the two palette slots that tileset leaves unused
    (10 and 11) get a dark-wood palette and the gym palette (black void, walkway wood, stone). Re-running regenerates everything
    after the original data. All art here is drawn by this script (no ripped graphics).

    Import METATILE (name -> metatile id) from here in the layout generators.
    """
    tower_tiles_write()


# ---------------------------------------------------------------------------------------------
# gen_ruins_tiles

ruins_tiles_TS = os.path.join(GAME, 'data/tilesets/secondary/tanoby_ruins')
ruins_tiles_ORIG_TILES, ruins_tiles_ORIG_METATILES = 80, 94
ruins_tiles_FIRST_METATILE = 640 + ruins_tiles_ORIG_METATILES          # 0x2DE
PAL_STONE, PAL_SAND, PAL_DOOR = 7, 8, 11


def _orig() -> tuple[Any, tuple[int, ...]]:  # Any: Pillow's PixelAccess type exists only in its stubs, not at runtime
    from PIL import Image
    png = Image.open(os.path.join(ruins_tiles_TS, 'tiles.png'))
    px = png.load()
    m = open(os.path.join(ruins_tiles_TS, 'metatiles.bin'), 'rb').read()[:ruins_tiles_ORIG_METATILES * 16]
    return px, struct.unpack('<%dH' % (len(m) // 2), m)


def grid_of(mid: int) -> list[list[int]]:
    """16x16 colour-index grid of an original metatile's bottom layer (secondary tiles only)."""
    px, v = _orig()
    e = v[(mid - 0x280) * 8:(mid - 0x280) * 8 + 4]
    g = [[0] * 16 for _ in range(16)]
    for q, ent in enumerate(e):
        t, hf, vf = (ent & 0x3FF) - 640, (ent >> 10) & 1, (ent >> 11) & 1
        for y in range(8):
            for x in range(8):
                sx, sy = (7 - x if hf else x), (7 - y if vf else y)
                g[(q // 2) * 8 + y][(q % 2) * 8 + x] = px[(t % 16) * 8 + sx, (t // 16) * 8 + sy]
    return g


def floor() -> list[list[int]]:
    return grid_of(0x288)          # palette 7 sandy floor


def ruins_tiles_statue() -> list[list[int]]:
    """Small stone idol (an Unown-like eye) on a pedestal, on floor."""
    g = floor()
    for y in range(11, 16):
        for x in range(3, 13):
            g[y][x] = 1 if y in (11, 15) or x in (3, 12) else (4 if y == 12 else 2)
    for y in range(9, 11):
        for x in range(6, 10):
            g[y][x] = 1 if x in (6, 9) else 11
    for y in range(1, 10):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 5) ** 2
            if d <= 16:
                g[y][x] = 1 if d > 11 else (5 if (x < 7 and y < 4) else 4)
    for y in range(4, 7):
        for x in range(6, 10):
            g[y][x] = 1 if (y in (4, 6) or x in (6, 9)) else 8
    for x, y in ((5, 9), (10, 9), (5, 1), (10, 1)):
        g[y][x] = 1
    return g


def panel() -> list[list[int]]:
    """The sliding-tile puzzle: a raised slab with a 4x4 grid of small tiles."""
    g = floor()
    for y in range(1, 15):
        for x in range(1, 15):
            g[y][x] = 1 if y in (1, 14) or x in (1, 14) else 3
    for i in range(4):
        for j in range(4):
            for y in range(3 + j * 3, 5 + j * 3):
                for x in range(3 + i * 3, 5 + i * 3):
                    g[y][x] = 5 if (i + j) % 2 else 8
    for x in range(2, 15):
        g[15][x] = 7
    return g


def tablet() -> list[list[int]]:
    """The description sign: a stone tablet with lines of writing."""
    g = floor()
    for y in range(1, 15):
        for x in range(2, 14):
            g[y][x] = 1 if y in (1, 14) or x in (2, 13) else 4
    for y in (4, 7, 10):
        for x in range(4, 12):
            if (x * 3 + y) % 4:
                g[y][x] = 6
    for x in range(3, 14):
        g[15][x] = 7
    return g


def hole() -> list[list[int]]:
    """Collapsed floor: a dark pit (MB_FALL_WARP)."""
    g = floor()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 7.0) ** 2 + ((y - 8) / 6.5) ** 2
            if d <= 1.0:
                g[y][x] = 11 if d > 0.8 else (7 if d > 0.6 else 1)
    return g


def door_open() -> list[list[int]]:
    """The sealed gem door of Tanoby's wall with its panel gone: a dark doorway."""
    g = grid_of(0x28C)
    for y in range(2, 16):
        for x in range(4, 12):
            g[y][x] = 1
    for x in range(4, 12):
        g[2][x] = 13
    return g


def stairs() -> list[list[int]]:
    """Stone steps going up into the dark (MB_CAVE_DOOR), sandstone palette."""
    g = [[8] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if x in (0, 15):
                g[y][x] = 1
            elif x in (1, 14):
                g[y][x] = 3
            elif y < 4:
                g[y][x] = 1
            else:
                band = (y - 4) % 3
                g[y][x] = (13 if y < 7 else 3) if band == 0 else (6 if y < 10 else 2 if band == 1 else 9)
    return g


GLYPHS = (
    ('.##.', '#..#', '#.##', '#..#', '.##.'),
    ('#..#', '.##.', '..#.', '.#..', '#...'),
    ('###.', '..#.', '.##.', '..#.', '###.'),
    ('#.#.', '#.#.', '.#..', '.#..', '###.'),
)


def glyph_wall(n: int) -> list[list[int]]:
    """Tanoby's sandstone wall face with Unown-like writing carved into it."""
    g = grid_of(0x287)
    for row in (0, 1):
        gl = GLYPHS[(n + row) % len(GLYPHS)]
        for i, line in enumerate(gl):
            for j, c in enumerate(line):
                if c == '#':
                    for ox in (0, 1):
                        x, y = (2 + row * 7) + j + ox, 3 + i * 2
                        if y < 13:
                            g[y][x] = 13
    return g


# name, palette, pixel drawing (called by write), attributes (behaviour | encounter<<24 | layer<<29)
ruins_tiles_SPECS = [
    ('RUINS_STATUE', PAL_STONE, lambda: ruins_tiles_statue(), 0),
    ('RUINS_PANEL', PAL_STONE, lambda: panel(), 0),
    ('RUINS_TABLET', PAL_STONE, lambda: tablet(), 0),
    ('RUINS_HOLE', PAL_STONE, lambda: hole(), 0x66),            # MB_FALL_WARP
    ('RUINS_DOOR_OPEN', PAL_DOOR, lambda: door_open(), 0x60),   # MB_CAVE_DOOR
    ('RUINS_STAIRS', PAL_SAND, lambda: stairs(), 0x60),         # MB_CAVE_DOOR
] + [('RUINS_GLYPH_WALL_%d' % n, PAL_SAND, (lambda n=n: glyph_wall(n)), 0) for n in range(4)]
ruins_tiles_METATILE = {name: ruins_tiles_FIRST_METATILE + i for i, (name, *_rest) in enumerate(ruins_tiles_SPECS)}


def ruins_tiles_write() -> None:
    specs = [(name, pal, draw(), attr) for name, pal, draw, attr in ruins_tiles_SPECS]   # draw the art first
    ntiles = len(ruins_tiles_SPECS) * 4
    append_tileset(ruins_tiles_TS, ruins_tiles_ORIG_TILES, ruins_tiles_ORIG_METATILES,
                   *plain_metatiles(specs, ruins_tiles_ORIG_TILES))
    print('tanoby_ruins tileset: %d tiles, %d metatiles (%s..%s new)' % (
        ruins_tiles_ORIG_TILES + ntiles, ruins_tiles_ORIG_METATILES + len(ruins_tiles_SPECS), hex(ruins_tiles_FIRST_METATILE), hex(ruins_tiles_FIRST_METATILE + len(ruins_tiles_SPECS) - 1)))


def gen_ruins_tiles(argv: Sequence[str] = ()) -> None:
    """Adds our own FireRed-style tiles for the Ruins of Alph interiors to the Tanoby Ruins
    tileset (data/tilesets/secondary/tanoby_ruins, used by the seven Tanoby chambers).

    Nothing existing is changed: the original 80 tiles and 94 metatiles stay as they are; new
    tiles and metatiles are appended and drawn only with the tileset's own palettes (7 stone,
    8 sandstone, 11 grey-gem door). Re-running regenerates everything after the original data.
    Pixels are drawn here or recoloured from Tanoby's own tiles (no Crystal graphics).

    Import METATILE (name -> metatile id) from here in the layout generators.
    """
    ruins_tiles_write()


# ---------------------------------------------------------------------------------------------
# gen_new_bark_town

def gen_new_bark_town(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/NewBarkTown/{map,border}.bin.

    The town is assembled from rectangles copied out of Pallet Town's map.bin
    (same tilesets: gTileset_General + gTileset_PalletTown), so every block keeps
    Pallet Town's metatile id, collision and elevation bits.
    Arrangement follows Crystal's New Bark Town: Elm's lab upper left, player's
    house upper right, two houses below, water on the east, Route 29 exit west.
    """
    PW, PH = 24, 20
    d = open(os.path.join(GAME, 'data/layouts/PalletTown/map.bin'), 'rb').read()
    PAL = struct.unpack('<%dH' % (PW * PH), d)
    W, H = 26, 20

    WALK = 3 << 12          # passable, elevation 3
    SOLID = 1 << 10         # impassable, elevation 0
    WATER = 1 << 12         # passable (surf), elevation 1
    m = [[0x296 | WALK] * W for _ in range(H)]


    def put(x: int, y: int, mid: int, bits: int = WALK) -> None:
        m[y][x] = mid | bits


    def copy(px: int, py: int, w: int, h: int, x: int, y: int) -> None:
        """Copy a w*h rectangle from Pallet Town (px,py) to (x,y), bits included."""
        for j in range(h):
            for i in range(w):
                m[y + j][x + i] = PAL[(py + j) * PW + px + i]


    def tree(x: int, y: int, left_open: bool = False, right_open: bool = False) -> None:
        """One half-tree block; parity of (x,y) picks the quarter, like the border."""
        top, lefthalf = y % 2 == 0, x % 2 == 0
        if top:
            mid = (0x01E if left_open else 0x01C) if lefthalf else (0x01F if right_open else 0x01D)
        else:
            mid = (0x016 if left_open else 0x014) if lefthalf else (0x017 if right_open else 0x015)
        put(x, y, mid, SOLID)


    # --- light ground area x 2..19, y 2..17 with Pallet's edge tiles -------------
    for x in range(3, 19):
        put(x, 2, 0x28E)
        put(x, 17, 0x29E)
    for y in range(3, 17):
        put(2, y, 0x2AE)
        put(19, y, 0x297)
    put(2, 2, 0x2A6); put(19, 2, 0x28F); put(2, 17, 0x2B6); put(19, 17, 0x29F)

    # --- trees ------------------------------------------------------------------
    for y in range(H):
        for x in range(W):
            if y < 2 or y >= 18 or x < 2 or x >= 24 or (x >= 20 and y < 8):
                tree(x, y)
    # west wall: open ground to the right
    for y in range(2, 18):
        tree(1, y, right_open=True)
    # east wall beside the pond / NE block beside the town: open ground to the left
    for y in range(8, 18):
        tree(24, y, left_open=True)
    for y in range(2, 8):
        tree(20, y, left_open=True)
    # bottom halves facing open ground (top tree row)
    for x in range(2, 20):
        put(x, 1, 0x024 if x % 2 == 0 else 0x025, SOLID)
    put(1, 1, 0x017, SOLID)
    # NE block bottom row facing the pond
    for x in range(20, 24):
        put(x, 7, 0x024 if x % 2 == 0 else 0x025, SOLID)
    put(20, 7, 0x026, SOLID)
    # top halves of the bottom tree row (grass behind them)
    for x in range(2, 24):
        put(x, 18, 0x00E if x % 2 == 0 else 0x00F, SOLID)

    # --- west exit to Route 29 (y 8..9) -----------------------------------------
    put(0, 7, 0x024, SOLID); put(1, 7, 0x027, SOLID)
    put(0, 10, 0x00E, SOLID); put(1, 10, 0x00F, SOLID)
    # plain grass between the trees, same tiles and parity as Route 29's lane (no path stub)
    put(0, 8, 0x008); put(1, 8, 0x009)
    put(0, 9, 0x010); put(1, 9, 0x011)

    # --- buildings (rectangles from Pallet Town) --------------------------------
    copy(12, 9, 9, 6, 2, 3)      # Oak's lab + margins -> Elm's lab, door at (6,7)
    copy(3, 3, 8, 6, 11, 3)      # house + mailbox -> player's house, door (14,7)
    copy(3, 3, 8, 6, 3, 11)      # neighbour's house, door (6,15)
    copy(3, 3, 8, 6, 11, 11)     # Elm's house, door (14,15)
    # the lab sits one column closer to the trees than in Pallet: fix its left margin
    put(2, 3, 0x2AE); put(2, 4, 0x2B6)
    for y in (5, 6, 7):
        put(2, y, 0x011)
    put(2, 8, 0x2A6)     # corner of the town ground: grass above (lab margin) and to the west (exit lane)
    put(2, 9, 0x2AE)
    put(10, 8, 0x2BE)

    # --- signs: fence-sign-fence on a grass lip (as below Oak's lab) -------------
    def sign(x: int, y: int) -> None:
        put(x - 1, y - 1, 0x2C7); put(x, y - 1, 0x29E); put(x + 1, y - 1, 0x2C6)
        m[y][x - 1] = PAL[16 * PW + 12]   # 290 fence left end
        m[y][x] = PAL[16 * PW + 16]       # 002 sign
        m[y][x + 1] = PAL[16 * PW + 19]   # 288 fence right end

    sign(4, 10)    # ELM POKEMON LAB
    sign(10, 10)   # town sign

    # --- pond on the east side: x 20..23, y 8..16 -------------------------------
    put(20, 8, 0x122, WATER); put(21, 8, 0x123, WATER); put(22, 8, 0x123, WATER); put(23, 8, 0x121, WATER)
    for y in range(9, 16):
        put(20, y, 0x12A, WATER); put(21, y, 0x12B, WATER); put(22, y, 0x12B, WATER); put(23, y, 0x12C, WATER)
    for x in range(20, 24):
        put(x, 16, 0x133)
        put(x, 17, 0x011 if x % 2 == 0 else 0x008)

    out = write_layout_bins('NewBarkTown', m, 'PalletTown')
    print('wrote', out, W, 'x', H)


# ---------------------------------------------------------------------------------------------
# gen_route29

route29_PLAN = [
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 0
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 1
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 2
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 3
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 4
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 5
    'TTTTTTTTTT..F..>....TTTTGGGGGGTTTTTTTT""""""""..TTTTTTTTTTTT',  # 6
    'TTTTTTTTTT.....>....TTTTGGGGGGTTTTTTTT""""""""..TTTTTTTTTTTT',  # 7
    'TT....TTTT.....>""""....GGGGGGTTTT""..""""""TTTTTTTTTTTTTTTT',  # 8
    'TT.S..TTTT.vvvve""""..........TTTT""..""""""TTTTTTTTTTTTTTTT',  # 9
    '........<.""""""""TTTT..........""""""TT..TTTTTT......TTTTTT',  # 10
    '........<.""""""""TTTT..........""""""TT..TTTTTT...S..TTTTTT',  # 11
    'TTTT....<.....TTTTTTTTTT....TT..TTTT""TT"".>................',  # 12
    'TTTT....wvv.vvTTTTTTTTTTvvvvTTvvTTTT""TT"".>................',  # 13
    'TTTT""..............TT......<..........."".>""""......TTTTTT',  # 14
    'TTTT""..............TT......<..........."".>""""......TTTTTT',  # 15
    'TTTT""""""TT......TTTT......<.....TTTT.....>""""""""""TTTTTT',  # 16
    'TTTT""""""TT..vvvvTTTT......wvv.vvTTTTvvvvve""""""""""TTTTTT',  # 17
    'TTTT""""TTTTTT....................TTTT""""""""""TTTTTTTTTTTT',  # 18
    'TTTT""""TTTTTT....................TTTT""""""""""TTTTTTTTTTTT',  # 19
    'TTTTTTTTTTTTTTTTTTTTTTTT................""""TTTTTTTTTTTTTTTT',  # 20
    'TTTTTTTTTTTTTTTTTTTTTTTT................""""TTTTTTTTTTTTTTTT',  # 21
    'T' * 60,  # 22  trees closing the south edge (nothing walkable touches the map edge)
    'T' * 60,  # 23
]

route29_W, route29_H = len(route29_PLAN[0]), len(route29_PLAN)
assert all(len(r) == route29_W for r in route29_PLAN)
GATE_X, GATE_W, GATE_H = 24, 6, 9       # Route 6 rect (10,0) 6x9: building, steps, sand path


def route29_at(x: int, y: int) -> str:
    if not (0 <= x < route29_W and 0 <= y < route29_H):
        return 'T'
    return route29_PLAN[y][x]


def route29_is_tree(x: int, y: int) -> bool:
    c = route29_at(x, y)
    return c == 'T' or (c == 'G' and y < 4)   # roof of the gate sits inside the forest


def route29_tree(x: int, y: int) -> int:
    bx, by = x & ~1, y & ~1
    assert all(route29_at(bx + i, by + j) == 'T' for i in (0, 1) for j in (0, 1)), ('misaligned tree', x, y)
    above, below = route29_is_tree(x, by - 1), route29_is_tree(x, by + 2)
    lopen, ropen = not route29_is_tree(bx - 1, y), not route29_is_tree(bx + 2, y)
    if y % 2 == 0:
        if not above:
            return 0x00E if x % 2 == 0 else 0x00F
        return (0x01E if lopen else 0x01C) if x % 2 == 0 else (0x01F if ropen else 0x01D)
    if below:
        return (0x016 if lopen else 0x014) if x % 2 == 0 else (0x017 if ropen else 0x015)
    return (0x026 if lopen else 0x024) if x % 2 == 0 else (0x027 if ropen else 0x025)


def cell(x: int, y: int) -> int:
    c = route29_at(x, y)
    if c == 'T':
        return route29_tree(x, y) | SOLID
    if c == '.':
        return ((0x008, 0x009), (0x010, 0x011))[y % 2][x % 2] | WALK
    if c == '"':
        return 0x00D | WALK
    if c == 'v':
        l, r = route29_at(x - 1, y), route29_at(x + 1, y)
        if l not in 'vw' and r in 've':
            return 0x0B0 | SOLID
        if l in 'vw' and r not in 've':
            return 0x0B1 | SOLID
        assert l in 'vw' and r in 've', ('single ledge', x, y)
        return 0x087 | SOLID
    if c == '>':
        return (0x086 if route29_at(x, y - 1) == '>' else 0x084) | SOLID
    if c == '<':
        return (0x085 if route29_at(x, y - 1) == '<' else 0x083) | SOLID
    if c == 'e':
        return 0x08E | SOLID
    if c == 'w':
        return 0x08D | SOLID
    if c == 'S':
        return 0x002 | SOLID
    if c == 'F':
        return 0x005 | SOLID
    if c == 'G':
        return 0
    raise ValueError(c)


def route29_build() -> list[list[int]]:
    m = [[cell(x, y) for x in range(route29_W)] for y in range(route29_H)]
    d = open(os.path.join(GAME, 'data/layouts/Route6/map.bin'), 'rb').read()
    r6 = struct.unpack('<%dH' % (len(d) // 2), d)
    for j in range(GATE_H):
        for i in range(GATE_W):
            m[j][GATE_X + i] = r6[j * 24 + 10 + i]
    # doorway tiles (26,5) (27,5) keep Route 6's bits; Route29/map.json has the warps
    return m


def gen_route29(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route29/{map,border}.bin from an ASCII plan.

    Legend:  T tree (aligned 2x2 blocks)   . grass   " tall grass
         v south ledge (jump down over it)   > east ledge   < west ledge
         e / w  bottom corner of an east / west ledge column
         S sign   F fruit tree (bush)   G Route 46 gate (copied from Route 6)
    Rows are Crystal's Route 29 rows shifted down by 4 (room for the gate).
    """
    m = route29_build()
    out = write_layout_bins('Route29', m, TREE_BORDER)
    print('wrote', out, route29_W, 'x', route29_H)


# ---------------------------------------------------------------------------------------------
# gen_route30

route30_PLAN = [
    'TTTTTT....TTTTTTTTTTTTTTTT',  # 0   north end (Route 31), lane x6-9
    'TTTTTT....TTTTTTTTTTTTTTTT',  # 1
    'TTTTTT....TTTT::::::::::TT',  # 2   Mr. Pokemon's yard x14-23, y2-9
    'TTTTTTvv..TTTT::::::::::TT',  # 3
    'TTTT......TT..::::::::::TT',  # 4
    'TTTT......TTF.::::::::::TT',  # 5
    'TT""......TT..::::::::::TT',  # 6
    'TT""......TT..::::::::::TT',  # 7
    'TT""......TT..::::::::::TT',  # 8
    'TT""......TT..::::::::::TT',  # 9
    'TT""....TTTTTT......TTTTTT',  # 10
    'TT""vvvvTTTTTT......TTTTTT',  # 11
    'TT""....TTTTTT..""""TTTTTT',  # 12
    'TT""....TTTTTT..""""TTTTTT',  # 13
    'TT..""....TTTT""TT""""TTTT',  # 14
    'TT..""....TTTT""TT""""TTTT',  # 15
    'TTTT""....TT....TTTT""TTTT',  # 16
    'TTTT""vvvvTT....TTTT""TTTT',  # 17
    'TTTT""....TT""TTTT""""TTTT',  # 18
    'TTTT""....TT""TTTT""""TTTT',  # 19
    'TTTT......TT""TT....TTTTTT',  # 20
    'TTTT.S....TT""TT....TTTTTT',  # 21
    'TTTT....TTTT..""""TTTTTTTT',  # 22
    'TTTT....TTTT..""""TTTTTTTT',  # 23
    'TTTT....TTTTTT""..TTTTTTTT',  # 24
    'TTTTvvv.TTTTTT""..TTTTTTTT',  # 25
    'TTTT....""TTTTTT..TTTTTTTT',  # 26
    'TTTT....""TTTTTT..TTTTTTTT',  # 27
    'TTTT....""""TT....TTTTTTTT',  # 28
    'TTTT....""""TT.S..TTTTTTTT',  # 29
    'TTTT................TTTTTT',  # 30
    'TTTT................TTTTTT',  # 31
    'TTTT............""""TTTTTT',  # 32
    'TTTT............""""TTTTTT',  # 33
    'TTTT..TTTT..""""""TTTTTTTT',  # 34
    'TTTT..TTTT..""""""TTTTTTTT',  # 35
    'TTTT..TTTTTTTT""""TTTTTTTT',  # 36
    'TTTTvvTTTTTTTT""""TTTTTTTT',  # 37
    'TTTT::::::::::""..~~~~TTTT',  # 38  berry house yard x4-13, y38-45
    'TTTT::::::::::""..~~~~TTTT',  # 39
    'TTTT::::::::::""..~~~~TTTT',  # 40
    'TTTT::::::::::""..~~~~TTTT',  # 41
    'TTTT::::::::::.F..~~~~TTTT',  # 42
    'TTTT::::::::::....~~~~TTTT',  # 43
    'TTTT::::::::::........TTTT',  # 44
    'TTTT::::::::::..S.....TTTT',  # 45
    'TTTTTTTT........TTTTTTTTTT',  # 46
    'TTTTTTTT........TTTTTTTTTT',  # 47
    'TTTTTTTT......""TTTTTTTTTT',  # 48
    'TTTTTTTTvvvvvv""TTTTTTTTTT',  # 49
    'TTTTTTTT..""""""TTTTTTTTTT',  # 50
    'TTTTTTTT..""""""TTTTTTTTTT',  # 51
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 52  south end (Cherrygrove City)
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 53
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 54
    'TTTTTTTT..TTTTTTTTTTTTTTTT',  # 55
]
MR_POKEMON = (15, 3)    # door (18,7), mailbox (16,7)
BERRY = (5, 39)         # door (8,43), mailbox (6,43)


def route30_build() -> Map:
    mp = Map(route30_PLAN)
    mp.build()
    house(mp, *MR_POKEMON)
    house(mp, *BERRY)
    return mp


def gen_route30(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route30. See the jmap helpers in tools/tbd.py for the legend.
    Crystal's Route 30 with 2 tree columns added on the west (so nothing walkable touches the
    map edge), 4 extra columns on the east and room for FireRed-size houses.
    """
    route30_build().write('Route30')


# ---------------------------------------------------------------------------------------------
# gen_route31

route31_W = '~'
route31_PLAN = [
    T * 42,                                                                          # 0
    T * 42,                                                                          # 1
    seg((T, 18), (route31_W, 6), (T, 10), (G, 6), 'TT'),                                     # 2
    seg((T, 18), (route31_W, 6), (T, 10), (G, 6), 'TT'),                                     # 3   cave mound x34-38, y3-5
    seg((G, 8), (G, 10), (route31_W, 10), 'TT', (G, 4), (G, 6), 'TT'),                       # 4   gate x0-7, y4-9
    seg((G, 8), '.S', (G, 8), (route31_W, 10), 'TT', '...S', (G, 6), 'TT'),                  # 5
    seg((G, 8), (G, 7), '>', (G, 6), (route31_W, 6), 'TT', (G, 10), 'TT'),                   # 6
    seg((G, 8), (G, 7), '>', '..F...', (route31_W, 6), 'TT', (G, 10), 'TT'),                 # 7   gate entrance tile (7,7)
    seg((G, 8), (G, 7), '>', (G, 24), 'TT'),                                         # 8
    seg((G, 8), 'vvv.vvve', (G, 24), 'TT'),                                          # 9
    seg((T, 8), (R, 8), 'TT', (G, 6), (T, 10), (R, 2), (G, 4), 'TT'),                # 10
    seg((T, 8), (R, 8), 'TT', 'vvv.vv', (T, 10), (R, 2), (G, 4), 'TT'),              # 11
    seg((T, 10), (R, 6), '..', (R, 2), (G, 4), 'TT', (G, 4), (T, 4), (R, 4), (T, 4)),  # 12
    seg((T, 10), (R, 6), '..', (R, 2), (G, 4), 'TT', (G, 4), (T, 4), (R, 4), (T, 4)),  # 13
    seg((T, 12), (R, 2), '..', (R, 2), (G, 6), 'TT', (G, 4), (R, 6), (T, 6)),        # 14
    seg((T, 12), (R, 2), '..', (R, 2), (G, 6), 'TT', (G, 4), (R, 6), (T, 6)),        # 15
    seg((T, 26), (G, 4), (T, 12)),                                                   # 16  south lane x26-29 (Route 30)
    seg((T, 26), (G, 4), (T, 12)),                                                   # 17
]
route31_GATE = (0, 4)       # east-face entrance tile (7,7)
route31_CAVE = (34, 3)      # mouth (36,5)


def route31_build() -> Map:
    mp = Map(route31_PLAN)
    mp.build()
    gate_ew(mp, *route31_GATE)
    cave_mound(mp, *route31_CAVE)
    return mp


def gen_route31(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route31. See the jmap helpers in tools/tbd.py for the legend.
    Crystal's Route 31 shifted 2 columns east of x=5 to make room for the FireRed gate (x0-7).
    """
    route31_build().write('Route31')


# ---------------------------------------------------------------------------------------------
# gen_route32

route32_W = '~'
field = seg((T, 4), (G, 16), (T, 4))
route32_PLAN = (
    [seg((T, 12), '..', (T, 10))] * 2 +                    # 0-1   lane from Violet City x12-13
    [field] * 6 +                                          # 2-7   Ruins of Alph gate x0-7 y2-7
    [seg((T, 10), '..', (T, 12))] * 2 +                    # 8-9   choke point x10-11 (the blocker)
    [seg((T, 4), (R, 6), (G, 4), (R, 6), (T, 4))] * 2 +    # 10-11
    [field] * 2 +                                          # 12-13
    [seg((T, 4), 'vvvvvv....vvvvvv', (T, 4))] +            # 14
    [field] +                                              # 15
    [seg((T, 4), (R, 4), (G, 8), (R, 4), (T, 4))] * 4 +    # 16-19
    [field] * 2 +                                          # 20-21 north bank
    [seg('TT', (route32_W, 20), 'TT')] * 16 +                      # 22-37 bay; boardwalk x11-13
    [seg('TT', (G, 20), 'TT')] * 2 +                       # 38-39 south bank
    [field] * 6 +                                          # 40-45 Pokemon Center x14-18, door (16,45)
    [seg((T, 4), (R, 6), (G, 10), (T, 4))] * 2 +           # 46-47
    [field] * 6 +                                          # 48-53 cave mound x5-9, mouth (7,50)
    [T * 24] * 2                                           # 54-55
)
PIER_X, PIER_Y = (11, 12, 13), range(22, 38)
route32_CENTER = (14, 41)
route32_CAVE = (5, 48)
route32_SIGNS = [(15, 3), (10, 50)]
route32_GATE = (0, 2)        # Route 8's gate; east-face entrance (7,5) leads to Route32_RuinsOfAlphGate


def route32_build() -> Map:
    rows = [list(r) for r in route32_PLAN]
    for x, y in route32_SIGNS:
        rows[y][x] = 'S'
    mp = Map([''.join(r) for r in rows])
    mp.build()
    r12 = load('Route12', 24)
    for y in PIER_Y:                                   # vertical boardwalk, as on Route 12
        for i, x in enumerate(PIER_X):
            mp.m[y][x] = r12[24][13 + i]
    for x in PIER_X:                                   # no shore lip where the boardwalk lands
        mp.m[38][x] = ((0x008, 0x009), (0x010, 0x011))[38 % 2][x % 2] | WALK
    center(mp, *route32_CENTER)
    gate_ew(mp, *route32_GATE)
    cave_mound(mp, *route32_CAVE, enterable=True)
    return mp


def gen_route32(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route32 (General + LavenderTown tilesets, for the
    boardwalk). A shortened Route 32 in Crystal's order: lane from Violet City, grass fields,
    the fishing pier across the bay, the Pokemon Center, Union Cave's mouth. The Ruins of Alph
    gate and Crystal's southern strip towards Route 33 are left out. Legend: the jmap helpers in tools/tbd.py.
    """
    route32_build().write('Route32')


# ---------------------------------------------------------------------------------------------
# gen_route33

route33_PLAN = (
    [T * 22] * 2 +
    [seg((T, 8), (G, 10), (T, 4))] * 4 +          # 2-5   cave mound x10-14, mouth (12,4)
    [seg((T, 4), (G, 14), (T, 4))] * 2 +          # 6-7
    [seg((G, 18), (T, 4))] * 2 +                  # 8-9   lane row, west exit to Azalea Town at x0-1
    [seg((T, 4), (R, 6), (G, 8), (T, 4))] * 2 +   # 10-11
    [T * 22] * 2
)
route33_CAVE = (10, 2)
route33_SIGNS = [(15, 5)]
route33_FRUIT = (16, 10)


def route33_build() -> Map:
    rows = [list(r) for r in route33_PLAN]
    for x, y in route33_SIGNS:
        rows[y][x] = 'S'
    rows[route33_FRUIT[1]][route33_FRUIT[0]] = 'F'
    mp = Map([''.join(r) for r in rows])
    mp.build()
    cave_mound(mp, *route33_CAVE, enterable=True)
    return mp


def gen_route33(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route33 (the part south of Union Cave's exit).
    The west lane to Azalea Town is x0-1, y8-9.
    """
    route33_build().write('Route33')


# ---------------------------------------------------------------------------------------------
# gen_route46

route46_PLAN = [
    'TTTTTTTTTTTTTTTTTTTT',  # 0   north end closed with trees until Route 45 exists
    'TTTTTTTTTTTTTTTTTTTT',  # 1
    'TT................TT',  # 2
    'TT................TT',  # 3
    'TT..TTTTTTTTTT....TT',  # 4
    'TT..TTTTTTTTTT....TT',  # 5
    'TT..TT.FF.........TT',  # 6
    'TT..TT............TT',  # 7
    'TT..TT............TT',  # 8
    'TT..TTvvvvvvvv....TT',  # 9
    'TT................TT',  # 10
    'TT................TT',  # 11
    'TTTTTTTTTTTTvvvvvvTT',  # 12
    'TTTTTTTTTTTT......TT',  # 13
    'TT......<.........TT',  # 14
    'TT......<.........TT',  # 15
    'TT....TTwvvvvvTTTTTT',  # 16
    'TT....TT......TTTTTT',  # 17
    'TT..TTTT......TTTTTT',  # 18
    'TT..TTTT......TTTTTT',  # 19
    'TT..TTTT......TTTTTT',  # 20
    'TTvvTTTT......TTTTTT',  # 21
    'TT""""<.......TTTTTT',  # 22
    'TT""""<.......TTTTTT',  # 23
    'TT""""<.......TTTTTT',  # 24
    'TT""""wvvvvvvvTTTTTT',  # 25
    'TTTT""""""""""TTTTTT',  # 26  lower area (reachable from the gate)
    'TTTT""""""""""TTTTTT',  # 27
    'TTTT""....""""TTTTTT',  # 28
    'TTTT""...S""""TTTTTT',  # 29
    'TTTT........""TTTTTT',  # 30
    'TTTT........""TTTTTT',  # 31
    'TTTTTT......TTTTTTTT',  # 32
    'TTTTTT......TTTTTTTT',  # 33
] + ['TTTTTT......TTTTTTTT'] * 8      # 34-41 gate, stamped below
route46_GATE = (6, 34)   # entry tiles (8,34) (9,34)


def route46_build() -> Map:
    mp = Map(route46_PLAN)
    mp.build()
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, *route46_GATE)
    return mp


def gen_route46(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/Route46. See the jmap helpers in tools/tbd.py for the legend.
    Crystal's Route 46, simplified: the gate at the south end only reaches the lower area;
    every way north is a one-way ledge. G = north face of the Route 29 gate (from Route 5).
    """
    route46_build().write('Route46')


# ---------------------------------------------------------------------------------------------
# gen_cherrygrove

T4, S8 = 'TTTT', '~' * 8
cherrygrove_PLAN = (
    ['T' * 16 + '..' + 'T' * 24] * 2 +                              # 0-1   north exit lane (Route 30), grass like the route
    ['T' * 10 + ':' * 28 + T4] * 2 +                                # 2-3
    ['T' * 10 + ':' * 9 + '.' * 14 + ':' * 5 + T4] * 4 +            # 4-7   lawn of the Mart and Center
    [S8 + '..' + ':' * 9 + '.' * 14 + ':' * 5 + T4] +               # 8
    [S8 + '..' + ':' * 28 + T4] * 5 +                               # 9-13
    [S8 + '..' + ':' * 28 + '....'] * 2 +                           # 14-15 east exit lane (Route 29), grass like the route
    [S8 + '..' + ':' * 28 + T4] * 2 +                               # 16-17
    [S8 + '.' * 30 + T4] * 2 +                                      # 18-19 shore
    ['~' * 38 + T4] * 6                                             # 20-25 sea
)

cherrygrove_MART = (20, 5)       # door (22,8)
cherrygrove_CENTER = (26, 4)     # door (28,8)
HOUSES = [(11, 11), (19, 11), (27, 11)]   # doors (14,15) (22,15) (30,15); mailboxes (12,15) (20,15) (28,15)
TOWN_SIGN = (14, 7)


def cherrygrove_build() -> Map:
    mp = Map(cherrygrove_PLAN)
    for bx, by, w in ((cherrygrove_MART[0], cherrygrove_MART[1] + 3, 4), (cherrygrove_CENTER[0], cherrygrove_CENTER[1] + 4, 5)):
        door = bx + 2
        mp.pathlike |= {(door - 1, by), (door, by), (door + 1, by)}
    mp.build()
    mart(mp, *cherrygrove_MART)
    center(mp, *cherrygrove_CENTER)
    for h in HOUSES:
        house(mp, *h)
    fence_sign(mp, *TOWN_SIGN)
    return mp


def gen_cherrygrove(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/CherrygroveCity. See the jmap helpers in tools/tbd.py for the legend."""
    cherrygrove_build().write('CherrygroveCity')


# ---------------------------------------------------------------------------------------------
# gen_violet

violet_W = '~'
top = seg((T, 8), (violet_W, 12), G, (G, 9), '..', (violet_W, 8), (T, 4))                 # ponds either side of the tower
violet_body = seg((T, 2), (G, 38), (T, 4))
street = seg((T, 2), '..', (P, 34), '..', (T, 4))
violet_PLAN = (
    [seg((T, 20), G, (G, 9), '..', (T, 12))] * 2 +                           # 0-1   Sprout Tower roof runs off the top
    [top] * 5 +                                                              # 2-6   tower x21-29, door (25,5)
    [seg((T, 8), (violet_W, 12), (G, 12), (violet_W, 8), (T, 4))] * 2 +                    # 7-8   the tower's island
    [seg((T, 8), (violet_W, 12), (violet_W, 5), '..', (violet_W, 5), (violet_W, 8), (T, 4))] +           # 9     moat, causeway at x25-26
    [seg((T, 8), (violet_W, 12), (G, 20), (T, 4))] * 4 +                            # 10-13
    [violet_body] * 7 +                                                             # 14-20 houses, Mart, Gym, academy (doors on y19)
    [street] * 4 +                                                           # 21-24 main street
    [violet_body] +                                                                 # 25
    [seg((T, 2), (G, 34), (G, 8))] * 2 +                                     # 26-27 east gate x36-43, y26-31
    [seg((T, 10), (G, 26), (G, 8))] * 4 +                                    # 28-31
    [seg((T, 10), (G, 26), (T, 8))] * 4 +                                    # 32-35
    [seg((T, 14), '..', (T, 28))] * 4                                        # 36-39 south exit lane x14-15 (Route 32)
)
# Closed exits (trees for now). To reopen: west lane (Route 36) = x0-1, y14-15;
# south lane (Route 32) = x14-15: y36-37 is already open, extend it through y38-39.
TOWER = (22, 0)        # pagoda x22-28, door (25,5)
NICKNAME = (3, 16)     # door (5,19)
violet_MART = (11, 16)        # door (13,19)
violet_GYM = (18, 15)         # door (21,19), Gym sign (17,19)
ACADEMY = (27, 16)     # door (29,19)
violet_CENTER = (29, 26)      # door (31,30)
KYLE = (18, 27)        # door (20,30)
violet_GATE = (36, 26)        # west-face entrance tile (36,29)
violet_SIGNS = [(28, 8), (24, 20), (33, 19), (13, 35)]   # Sprout Tower, city, academy, south exit
SOUTH_PATH_X = (14, 15)   # y25-37; the fruit bush that stood at (14,33) is gone
HEDGE_X = (20, 21, 29, 30, 31)
# Sprout Tower: a three-tier pagoda built from the striped roof / eave / wall rows of the
# Route 22 League gate building (Viridian tileset). Tiers are 3, 5 and 7 blocks wide,
# centred on the door column x25; the stepped gaps beside the upper tiers are hedge.
PAGODA = [
    (0, 24, 'roof', 3), (1, 23, 'roof', 5), (2, 23, 'eave', 5),
    (3, 22, 'roof', 7), (4, 22, 'arch', 7), (5, 22, 'door', 7), (6, 22, 'steps', 7),
]
PAGODA_GAPS = [(22, 0), (23, 0), (27, 0), (28, 0), (22, 1), (28, 1), (22, 2), (28, 2)]


def pagoda(mp: Map) -> None:
    r22 = load('Route22', 48)
    src = lambda col, row: r22[row][4 + col]          # League gate rect starts at (4,0), 9 wide
    for y, x0, kind, w in PAGODA:
        mid = w - 2
        if kind == 'roof':
            cells = [src(0, 0)] + [src(1, 0)] * mid + [src(8, 0)]
        elif kind == 'eave':
            cells = [src(0, 3)] + [src(1, 3)] * mid + [src(8, 3)]
        elif kind == 'arch':
            cells = [src(0, 3), src(1, 3), src(3, 3), src(4, 3), src(5, 3), src(7, 3), src(8, 3)]
        elif kind == 'door':
            cells = [src(0, 5), src(1, 5), src(3, 5), src(4, 5), src(5, 5), src(7, 5), src(8, 5)]
        else:
            cells = [src(1, 6), src(2, 6), src(3, 6), src(4, 6), src(5, 6), src(6, 6), src(7, 6)]
        for i, c in enumerate(cells):
            mp.m[y][x0 + i] = c


def violet_build() -> Map:
    rows = [list(r) for r in violet_PLAN]
    for x, y in violet_SIGNS:
        rows[y][x] = 'S'
    # paved branch from the main street down to the south exit lane, 2 wide
    for y in range(25, 38):       # stops two rows short of the edge; the last lane rows are grass like Route 32
        for x in SOUTH_PATH_X:
            rows[y][x] = ':'
    # Hedges close the strips beside the tower (x20 and x30-31, y0-6): nobody can walk up to
    # the top edge there and see the border trees cut against the roof.
    for y in range(0, 7):
        for x in HEDGE_X:
            rows[y][x] = 'F'
    for x, y in PAGODA_GAPS:
        rows[y][x] = 'F'
    mp = Map([''.join(r) for r in rows], ground='pavement')
    mp.build()
    pagoda(mp)
    house_v(mp, *NICKNAME)
    mart(mp, *violet_MART)
    gym_v(mp, *violet_GYM)
    school_v(mp, *ACADEMY)
    center(mp, *violet_CENTER)
    house_v(mp, *KYLE)
    gate_ew(mp, *violet_GATE)
    return mp


def gen_violet(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/VioletCity (General + ViridianCity tilesets).
    See the jmap helpers in tools/tbd.py for the legend. ':' is grey pavement here.
    """
    violet_build().write('VioletCity')


# ---------------------------------------------------------------------------------------------
# gen_violet_gym

violet_gym_PLAN = [
    '##########',
    '..........',
    '..##..##..',
    '..........',
    '..........',
    '####..####',
    '##......##',
    '##..######',
    '##......##',
    '######..##',
    '##......##',
    '####..####',
    '##.#..#.##',
    '...S..S...',
    '##......##',
    '....DD....',
    '##########',
]
violet_gym_W, violet_gym_H = 10, 17


def violet_gym_build(PLAN: list[str] = violet_gym_PLAN) -> list[list[int]]:
    W, H = len(PLAN[0]), len(PLAN)
    at = lambda x, y: PLAN[y][x] if 0 <= x < W and 0 <= y < H else '#'
    m = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = at(x, y)
            if c == '.':
                v = tower_tiles_METATILE['GYM_WALKWAY'] | WALK
            elif c == 'D':
                v = tower_tiles_METATILE['GYM_MAT'] | WALK
            elif c == 'S':
                v = tower_tiles_METATILE['GYM_STATUE'] | SOLID
            elif y == 0 or (y == 1 and all(ch == '#' for ch in PLAN[1])):
                v = tower_tiles_METATILE['GYM_WALL'] | SOLID
            elif at(x, y - 1) in '.DS' and y > 0:
                v = tower_tiles_METATILE['GYM_SKY_SHADOW'] | SOLID
            else:
                v = tower_tiles_METATILE[('GYM_SKY_A', 'GYM_SKY_PLAIN', 'GYM_SKY_B', 'GYM_SKY_PLAIN')[(x * 3 + y * 5) % 4]] | SOLID
            m[y][x] = v
    return m


def violet_gym_write(name: str, plan: list[str]) -> None:
    out = write_layout_bins(name, violet_gym_build(plan), [tower_tiles_METATILE['GYM_SKY_PLAIN'] | SOLID] * 4)
    print('wrote', out, len(plan[0]), 'x', len(plan))


def gen_violet_gym(argv: Sequence[str] = ()) -> None:
    """Generate Violet Gym on Crystal's floor plan (10x16 plus one sky row): a narrow wooden
    walkway zig-zagging over open sky up to Falkner. Coordinates are Crystal's.
    Tiles are ours (tools/tbd.py gen tower_tiles). Legend: # sky (row 0: wall)  . walkway
    D exit mat   S statue
    """
    violet_gym_write('VioletCity_Gym', violet_gym_PLAN)


# ---------------------------------------------------------------------------------------------
# gen_azalea

azalea_body = seg((T, 4), (G, 36), (T, 4))
azalea_PLAN = (
    [T * 44] * 2 +
    [azalea_body] * 8 +                                           # 2-9   Kurt's house, Mart, the well
    [seg((G, 4), '..', (P, 32), '..', (T, 4))] * 2 +       # 10-11 main street; gate x0-2 y10-15
    [seg((G, 40), (T, 4))] * 2 +                           # 12-13 west lane, gate door (2,13)
    [seg((G, 40), (T, 4))] * 2 +                           # 14-15
    [azalea_body] * 2 +                                           # 16-17 Center, kiln, Gym
    [seg((T, 4), (G, 40))] * 2 +                           # 18-19 east exit lane (Route 33)
    [azalea_body] * 4 +                                           # 20-23
    [T * 44] * 2
)
KURT = (6, 4)        # door (8,7)
azalea_MART = (20, 4)       # door (22,7)
WELL = (32, 3)       # mouth (34,5)
azalea_GYM = (6, 16)        # door (9,20), Gym sign (5,20)
azalea_CENTER = (16, 14)    # door (18,18)
KILN = (26, 15)      # door (28,18)
ILEX_GATE = (0, 10)  # east end of an east-west gate, door (2,13) (warp 6 -> IlexForestAzaleaGate)
azalea_SIGNS = [(20, 9), (11, 7), (33, 18), (5, 11), (31, 6)]   # town, Kurt's house, kiln, Ilex Forest, well
azalea_FRUIT = (12, 3)


def azalea_build() -> Map:
    rows = [list(r) for r in azalea_PLAN]
    for x, y in azalea_SIGNS:
        rows[y][x] = 'S'
    rows[azalea_FRUIT[1]][azalea_FRUIT[0]] = 'F'
    mp = Map([''.join(r) for r in rows], ground='pavement')
    mp.build()
    house_v(mp, *KURT)
    mart(mp, *azalea_MART)
    cave_mound(mp, *WELL, enterable=True)
    gym_v(mp, *azalea_GYM)
    center(mp, *azalea_CENTER)
    house_v(mp, *KILN)
    mp.stamp(load('Route8', 72), 5, 7, 3, 6, *ILEX_GATE)   # gate_ew's last 3 columns
    gx, gy = ILEX_GATE
    for y in (gy + 1, gy + 4):                                   # the wing's ends stay drawn but solid
        mp.m[y][gx + 2] = (mp.m[y][gx + 2] & 0x3FF) | SOLID
    return mp


def gen_azalea(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/AzaleaTown (General + ViridianCity tilesets, as Violet
    City). Legend: the jmap helpers in tools/tbd.py; ':' is grey pavement. The west exit is the
    east end of Route 8's gate building (x0-2, y10-15), cut by the map edge as Crystal draws it:
    its arrow door (2,13) leads to IlexForestAzaleaGate. The gate's side wing (2,11)-(2,14) is
    walkable only at y12-13 (its ends are made solid), so the way in passes Silver's trigger tiles
    (3,12) or (3,13).
    """
    azalea_build().write('AzaleaTown')


# ---------------------------------------------------------------------------------------------
# gen_azalea_gym

azalea_gym_PLAN = [
    '##########',
    '##########',
    '..........',
    '..........',
    '..##..##..',
    '..#....#..',
    '.#..##..#.',
    '.#......#.',
    '..#....#..',
    '..##..##..',
    '..........',
    '..........',
    '##.#..#.##',
    '##.S..S.##',
    '###.....##',
    '###.DD..##',
    '##########',
]

def gen_azalea_gym(argv: Sequence[str] = ()) -> None:
    """Generate Azalea Gym on Crystal's floor plan (10x16 plus one void row), drawn like
    Violet Gym: plank walkways over a black drop. Coordinates are Crystal's.
    """
    violet_gym_write('AzaleaTown_Gym', azalea_gym_PLAN)


# ---------------------------------------------------------------------------------------------
# gen_sprout_tower

PLANS = {
    1: [
        '####################',
        '##................##',
        '##..############..##',
        '##..#..........#.L##',
        '##..#.L........#..##',
        '##..#..........#..##',
        '##L.#....PP....#..##',
        '##..#....PP....#..##',
        '#####....PP....#####',
        '##..#..........#..##',
        '##..#..........#..##',
        '##..#..........#..##',
        '##..#..........#..##',
        '##..####....####..##',
        '##.....#....#.....##',
        '##.....S.DD.S.....##',
    ],
    2: [
        '####################',
        '##..#..........#..##',
        '##..#.........##..##',
        '##..#............L##',
        '##..#.L.####......##',
        '##..#...####......##',
        '##L.#.##.PP.##....##',
        '##..#.##.PP.##....##',
        '##..####.PP.########',
        '##..#.##....##.#..##',
        '##..#...####...#..##',
        '##..#...####...#..##',
        '##..#..........#..##',
        '##..############..##',
        '##........L.#.....##',
        '##..........S.....##',
    ],
    3: [
        '####################',
        '#####...SddS...#####',
        '#####...dddd...#####',
        '#####...dddd...#####',
        '#####..........#####',
        '#####..........#####',
        '########.PP.########',
        '####...#.PP.#...####',
        '######.#.PP.#.######',
        '######.#....#.######',
        '######.#....#.######',
        '######.#....#.######',
        '####...#....#...####',
        '########....########',
        '####.S....L...S.####',
        '####.#........#.####',
    ],
}
sprout_tower_W, sprout_tower_H = 20, 17


def sprout_tower_build(floor: int) -> list[list[int]]:
    plan = PLANS[floor] + ['#' * sprout_tower_W]
    assert all(len(r) == sprout_tower_W for r in plan) and len(plan) == sprout_tower_H
    at = lambda x, y: plan[y][x] if 0 <= x < sprout_tower_W and 0 <= y < sprout_tower_H else '#'
    is_floor = lambda x, y: at(x, y) in '.LDd'
    m = [[0] * sprout_tower_W for _ in range(sprout_tower_H)]
    for y in range(sprout_tower_H):
        for x in range(sprout_tower_W):
            c = at(x, y)
            if c == '.':
                v = tower_tiles_METATILE['TOWER_FLOOR'] | WALK
            elif c == 'd':
                v = tower_tiles_METATILE['TOWER_DAIS'] | WALK
            elif c == 'L':
                v = tower_tiles_METATILE['TOWER_LADDER'] | WALK
            elif c == 'D':
                v = tower_tiles_METATILE['TOWER_MAT'] | WALK
            elif c == 'S':
                v = tower_tiles_METATILE['TOWER_STATUE'] | SOLID
            elif c == 'P':
                row = 'T' if at(x, y - 1) != 'P' else ('B' if at(x, y + 1) != 'P' else '')
                v = tower_tiles_METATILE['TOWER_PILLAR_' + row + ('L' if at(x - 1, y) != 'P' else 'R')] | SOLID
            else:
                near = any(is_floor(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                v = (tower_tiles_METATILE['TOWER_POSTS'] if near else tower_tiles_METATILE['TOWER_VOID']) | SOLID
            m[y][x] = v
    return m


def gen_sprout_tower(argv: Sequence[str] = ()) -> None:
    """Generate the three Sprout Tower floors on Crystal's own floor plans (20x16, plus one
    void row at the bottom so the exit mat is not on the map edge). Coordinates are Crystal's.
    Tiles are ours, added to the dojo tileset by tools/tbd.py gen tower_tiles.
    Legend: # wall (log palisade where it borders floor, dark void otherwise)   . floor
        L ladder   D exit mat   P central pillar   S statue   d dais floor
    """
    for f in (1, 2, 3):
        m = sprout_tower_build(f)
        out = write_layout_bins('VioletCity_SproutTower_%dF' % f, m, [tower_tiles_METATILE['TOWER_VOID'] | SOLID] * 4)
        print('wrote', out, sprout_tower_W, 'x', sprout_tower_H)


# ---------------------------------------------------------------------------------------------
# gen_slowpoke_well

slowpoke_well_PLAN = (
    ['#' * 26] * 3 +
    ['###' + '.' * 20 + '###'] * 5 +                 # 3-7   long hall; the boss is at its west end
    ['#' * 17 + '......###'] * 5 +                   # 8-12  east passage x17-22
    ['#' * 11 + '.' * 12 + '###'] * 5 +              # 13-17 entrance room x11-22
    ['#' * 19 + '...####'] * 2 +                     # 18-19 notch to the exit mat (20,19)
    ['#' * 26] * 4
)
slowpoke_well_W, slowpoke_well_H = 26, len(slowpoke_well_PLAN)
EXIT = (20, 19)


def slowpoke_well_build() -> tuple[list[list[int]], int]:
    m, miss = cave_build(slowpoke_well_PLAN)
    mm = load('MtMoon_1F', 48)
    x, y = EXIT
    for j in range(4):
        for i in range(7):
            m[y - 1 + j][x - 3 + i] = mm[36 + j][15 + i]
    return m, miss


def gen_slowpoke_well(argv: Sequence[str] = ()) -> None:
    """Generate Slowpoke Well B1F: Crystal's route (in at the south-east, north along the east
    passage, west through the long hall to the boss) with thick FireRed-style rock, auto-tiled
    from Mt. Moon (cave_build in tools/tbd.py). Crystal's water and the boulder way to B2F are left out.
    """
    m, miss = slowpoke_well_build()
    out = write_layout_bins('SlowpokeWell_B1F', m, 'MtMoon_1F')
    print('wrote', out, slowpoke_well_W, 'x', slowpoke_well_H, 'fallback cells', miss)


# ---------------------------------------------------------------------------------------------
# gen_union_cave

union_cave_WATER = 0x12B | WATER
LADDER_DOWN, LADDER_UP, HOLE_DOWN = 0x3285, 0x3296, 0x32AF
ROCK = 0x0682                                    # Mt. Moon's small rock on the floor (solid)

FLOORS = {
    'UnionCave_1F': dict(
        plan=(['#' * 26] * 3 +
              ['###' + '.' * 20 + '###'] * 4 +                 # 3-6   north hall
              ['###....' + '#' * 10 + '......###'] * 3 +       # 7-9   west passage, east alcove
              ['###....' + '#' * 12 + '...####'] * 2 +         # 10-11 notch to the Route 32 exit, mat (20,11)
              ['###....' + '#' * 19] * 5 +                     # 12-16
              ['###' + '.' * 20 + '###'] * 5 +                 # 17-21 south hall
              ['#' * 19 + '...####'] * 2 +                     # 22-23 notch to the Route 33 exit, mat (20,23)
              ['#' * 26] * 4),
        exits=[(20, 11), (20, 23)],
        tiles={(4, 4): LADDER_DOWN, (4, 20): LADDER_DOWN},
        water=[(x, y) for x in range(14, 18) for y in (4, 5)]),
    'UnionCave_B1F': dict(
        plan=(['#' * 26] * 3 +
              ['###' + '.' * 9 + '###' + '.' * 8 + '###'] * 8 +   # 3-10 west room (Ruins side) | east room (way down)
              ['#' * 26] * 3),
        exits=[],
        # The two Ruins of Alph ladders are boxed in by rocks on three sides, so they are only ever
        # stepped on walking down: the Ruins' cave mouths are non-animated doors, and arriving
        # through one walks the player a step the way they faced (down, out of the mouth).
        tiles={(4, 4): LADDER_UP, (17, 4): LADDER_UP, (4, 9): LADDER_UP, (10, 9): LADDER_UP, (21, 4): HOLE_DOWN,
               (3, 9): ROCK, (5, 9): ROCK, (4, 10): ROCK, (9, 9): ROCK, (11, 9): ROCK, (10, 10): ROCK},
        water=[]),
    'UnionCave_B2F': dict(
        plan=(['#' * 26] * 3 + ['###' + '.' * 20 + '###'] * 12 + ['#' * 26] * 3),
        exits=[],
        tiles={(21, 4): LADDER_UP},
        water=[(x, y) for x in range(8, 20) for y in range(6, 12)]),
}


def union_cave_build(name: str) -> list[list[int]]:
    f = FLOORS[name]
    m, miss = cave_build(f['plan'])
    mm = load('MtMoon_1F', 48)
    for x, y in f['exits']:                 # Mt. Moon's exit: mat row and the wall rows around it
        for j in range(4):
            for i in range(7):
                m[y - 1 + j][x - 3 + i] = mm[36 + j][15 + i]
    for (x, y), t in f['tiles'].items():
        m[y][x] = t
    for x, y in f['water']:
        m[y][x] = union_cave_WATER
    return m


def gen_union_cave(argv: Sequence[str] = ()) -> None:
    """Generate Union Cave 1F, B1F and B2F: simplified through-routes with thick FireRed-style
    rock masses, auto-tiled from Mt. Moon (cave_build in tools/tbd.py); they follow Crystal's order of
    rooms, not its tiles. Ladders are Mt. Moon's (down 0x285 / hole 0x2AF, up 0x296); water is
    the General tileset's plain surf water (it has no cave shoreline).
    """
    for name, f in FLOORS.items():
        m = union_cave_build(name)
        out = write_layout_bins(name, m, 'MtMoon_1F')
        print('wrote', out, len(m[0]), 'x', len(m))


# ---------------------------------------------------------------------------------------------
# gen_ruins_of_alph

# --- the outside ------------------------------------------------------------------------
OW, OH = 24, 36
OPLAN = (
    [T * 24] * 2 +                                              # 0-1   closed north exit (Route 36)
    [seg('TT', (G, 10), (P, 8), 'TTTT')] * 2 +                  # 2-3   Kabuto mound x14-18 y3-7
    [seg('TT', (G, 2), 'TT', (G, 4), 'TT', (P, 8), 'TTTT')] * 2 +   # 4-5
    [seg('TT', (G, 2), 'TT', (G, 2), (P, 12), 'TTTT')] * 2 +    # 6-7
    [seg('TT', (G, 6), (P, 14), 'TT')] * 6 +                    # 8-13  Inner mound x10-14 y9-13, lab x17-21 y8-11
    [seg('TT', (P, 20), 'TT')] * 6 +                            # 14-19 Ho-Oh mound x2-6 y13-17, cave (8,19)
    [seg('TT', (R, 2), (P, 18), 'TT')] * 6 +                    # 20-25 tall grass x2-3, gate x14-21 y17-22
    [seg('TT', (P, 20), 'TT')] * 4 +                            # 26-29 Omanyte mound x2-6 y25-29, cave (8,27)
    [seg('TT', (P, 12), (G, 2), (P, 6), 'TT')] * 2 +            # 30-31
    [seg('TT', (P, 10), 'TT', (G, 2), (P, 6), 'TT')] * 2 +      # 32-33 Aerodactyl mound x16-20 y28-32
    [T * 24] * 2                                                # 34-35
)
MOUNDS = {                       # Tanoby ruin mound 5x5, door at (x+2, y+4)
    'HoOh': (2, 13), 'Kabuto': (14, 3), 'Omanyte': (2, 25), 'Aerodactyl': (16, 28), 'Inner': (10, 9)}
CAVES = [(8, 19), (8, 27)]       # Union Cave B1F mouths
LAB = (17, 8)                    # Seven Island's building 5x4, door (18,11)
ruins_of_alph_GATE = (14, 17)                  # Route 8 gate, west entrance (14,20)
OSIGNS = [(14, 8), (14, 16), (20, 12)]   # mystery chamber, ruins, research center


def outside() -> list[list[int]]:
    rows = [list(r) for r in OPLAN]
    mp = Map([''.join(r) for r in rows], ground='sand')
    mp.build()
    tan = load('SevenIsland_TanobyRuins', 144)
    for x, y in MOUNDS.values():
        mp.stamp(tan, 42, 7, 5, 4, x, y)
        mp.stamp(tan, 43, 11, 3, 1, x + 1, y + 4)
    for x, y in CAVES:
        for i, t in enumerate((0x098, 0x099, 0x09A)):
            mp.m[y - 1][x - 1 + i] = t | SOLID
        for i, t in enumerate((0x0A8, 0x0A9, 0x0AA)):
            mp.m[y][x - 1 + i] = t | SOLID
        mp.m[y][x] = 0x0A9 | WALK
    mp.stamp(load('SevenIsland', 24), 10, 6, 5, 4, *LAB)
    gate_ew(mp, *ruins_of_alph_GATE)
    for x, y in OSIGNS:
        mp.m[y][x] = 0x002 | SOLID
    for w in mp.warnings:
        print('WARNING', w)
    return mp.m


# --- interiors --------------------------------------------------------------------------
COLOUR = {'Kabuto': 1, 'HoOh': 2, 'Aerodactyl': 3, 'Inner': 4, 'Omanyte': 5}   # Tanoby gem colours
FLOOR = 0x288 | WALK
MAT = 0x2C1 | WALK


def room(W: int, H: int, c: int, doors: Sequence[int] = (), mats: Sequence[int] = (),
         glyphs: bool = False) -> list[list[int]]:
    """Tanoby-style room. doors: x of gem door slots in the wall; mats: x of exit mats."""
    m = [[FLOOR] * W for _ in range(H)]
    for y in range(H):
        m[y][0], m[y][W - 1] = 0x2AC | SOLID, 0x2AF | SOLID
        m[y][1] = 0x290 | WALK
    m[0][0], m[0][W - 1] = 0x2C0 | SOLID, 0x28F | SOLID
    m[0][1], m[0][W - 2] = (0x290 + c) | SOLID, (0x298 + c) | SOLID
    m[1][1], m[1][W - 2] = 0x296 | SOLID, 0x297 | SOLID
    m[2][1], m[2][W - 2] = 0x29E | WALK, 0x29F | WALK
    for x in range(2, W - 2):
        m[0][x] = (0x280 + c) | SOLID
        m[1][x] = (ruins_tiles_METATILE['RUINS_GLYPH_WALL_%d' % ((x * 7 + c) % 4)] if glyphs else 0x287) | SOLID
        m[2][x] = 0x2DC | WALK
    for x in doors:
        m[0][x], m[1][x], m[2][x] = 0x286 | SOLID, (0x288 + c) | SOLID, 0x28E | WALK
        if x + 1 < W - 2:
            m[2][x + 1] = 0x2DD | WALK
    m[H - 1] = [0x2B5 | SOLID] * W
    m[H - 1][0], m[H - 1][1], m[H - 1][W - 1] = 0x2B4 | SOLID, 0x298 | SOLID, 0x2B7 | SOLID
    for x in mats:
        m[H - 2][x] = MAT
        m[H - 1][x] = 0x2B6 | SOLID
    return m


def chamber(name: str) -> list[list[int]]:
    m = room(12, 12, COLOUR[name], doors=(3, 6, 8), mats=(5, 6))
    m[3][5], m[3][6] = ruins_tiles_METATILE['RUINS_PANEL'] | SOLID, ruins_tiles_METATILE['RUINS_TABLET'] | SOLID
    m[3][3] = m[3][8] = ruins_tiles_METATILE['RUINS_STATUE'] | SOLID
    return m


def item_room(name: str) -> list[list[int]]:
    m = room(12, 12, COLOUR[name], doors=(5, 6), mats=(5, 6))
    m[1][5] = m[1][6] = ruins_tiles_METATILE['RUINS_DOOR_OPEN'] | WALK
    m[3][3] = m[3][8] = ruins_tiles_METATILE['RUINS_STATUE'] | SOLID
    return m


def word_room(name: str) -> list[list[int]]:
    m = room(22, 12, COLOUR[name], doors=(17,), mats=(9, 10), glyphs=True)
    m[1][17] = ruins_tiles_METATILE['RUINS_DOOR_OPEN'] | WALK
    for x in (4, 14):                                  # carved stone blocks along the hall
        for y in (5, 6):
            m[y][x] = m[y][x + 1] = ruins_tiles_METATILE['RUINS_GLYPH_WALL_%d' % ((x + y) % 4)] | SOLID
    return m


INNER_STAIRS = {'Kabuto': [(16, 4), (17, 4)], 'HoOh': [(4, 16), (5, 16)],
                'Omanyte': [(4, 22), (5, 22)], 'Aerodactyl': [(16, 25), (17, 25)]}
INNER_STATUES = ([(x, 4) for x in (3, 6, 9, 12)] + [(x, 9) for x in (3, 6, 9, 12, 15, 18)] +
                 [(3, 14), (18, 14)] + [(x, 19) for x in (3, 6, 9, 12, 15, 18)] +
                 [(x, 25) for x in (3, 6, 9, 12)])


def inner() -> list[list[int]]:
    m = room(22, 30, COLOUR['Inner'], doors=(4, 10, 11, 17), mats=(10, 11))
    for x, y in INNER_STATUES:
        m[y][x] = ruins_tiles_METATILE['RUINS_STATUE'] | SOLID
    for st in INNER_STAIRS.values():
        for x, y in st:
            m[y][x] = ruins_tiles_METATILE['RUINS_STAIRS'] | WALK
    return m


CHAMBERS = ('HoOh', 'Kabuto', 'Omanyte', 'Aerodactyl')


def ruins_layouts() -> dict[str, tuple[Callable[[], list[list[int]]], str, str]]:
    """layout name -> (builder, primary tileset, secondary tileset)"""
    layouts = {'RuinsOfAlph_Outside': (outside, 'gTileset_General', 'gTileset_SeviiIslands67')}
    for n in CHAMBERS:
        layouts['RuinsOfAlph_%sChamber' % n] = ((lambda n=n: chamber(n)), 'gTileset_Building', 'gTileset_TanobyRuins')
        layouts['RuinsOfAlph_%sItemRoom' % n] = ((lambda n=n: item_room(n)), 'gTileset_Building', 'gTileset_TanobyRuins')
        layouts['RuinsOfAlph_%sWordRoom' % n] = ((lambda n=n: word_room(n)), 'gTileset_Building', 'gTileset_TanobyRuins')
    layouts['RuinsOfAlph_InnerChamber'] = (inner, 'gTileset_Building', 'gTileset_TanobyRuins')
    return layouts


LAYOUTS = ruins_layouts()


def snake(name: str) -> str:
    import re
    return re.sub(r'(?<=[a-z])([A-Z])', r'_\1', name).upper()


def layout_id(name: str) -> str:
    return 'LAYOUT_' + snake(name)


def write_layouts() -> None:
    entries = []
    for name, (fn, pri, sec) in LAYOUTS.items():
        m = fn()
        # outside: the tree border; the chambers: Tanoby's dark rock
        out = write_layout_bins(name, m, TREE_BORDER if name == 'RuinsOfAlph_Outside'
                                else 'SevenIsland_TanobyRuins_MoneanChamber')
        entries.append(layout_entry(name, layout_id(name), m, pri, sec))
        print('wrote', out, len(m[0]), 'x', len(m))
    layouts_json_upsert(entries)


def gen_ruins_of_alph(argv: Sequence[str] = ()) -> None:
    """Generate the Ruins of Alph: the outside (General + SeviiIslands67 tilesets, Tanoby's
    ruin mounds on sand), and every interior on Building + TanobyRuins with our own tiles from
    tools/tbd.py gen ruins_tiles (run that first). Crystal's plan and order of rooms, FireRed tiles.

    tools/tbd.py gen ruins_of_alph            layouts (map.bin/border.bin) + layouts.json
    tools/tbd.py gen ruins_of_alph --events   also (re)writes every Ruins map.json and map_groups.json

    Interiors (x0 / x(W-1) side walls, rows 0-1 wall, row 2 wall foot, last row the exit lip):
    chamber 12x12   wall door (6,1)  panel (5,3)  sign (6,3)  statues (3,3) (8,3)
                  collapsing floor (5,4) (6,4)  exit mats (5,10) (6,10)
    item room 12x12 doorways (5,1) (6,1) to the word room, exit mats (5,10) (6,10)
    word room 22x12 exit doorway (17,1) to the Inner Chamber, entry mats (9,10) (10,10)
    inner chamber 22x30  stairs up: Kabuto (16,4)(17,4) Ho-Oh (4,16)(5,16)
                       Omanyte (4,22)(5,22) Aerodactyl (16,25)(17,25), exit mats (10,28) (11,28)
    """
    write_layouts()
    if '--events' in argv:
        ruins_events_write()


# ---------------------------------------------------------------------------------------------
# ruins_of_alph_events

GROUP = 'gMapGroup_JohtoRoutes'
MAPSEC = 'MAPSEC_RUINS_OF_ALPH'
OUT_WARP = {'HoOh': 0, 'Kabuto': 1, 'Omanyte': 2, 'Aerodactyl': 3}     # outside warp id of each chamber door
INNER_WARP = {'HoOh': 2, 'Kabuto': 4, 'Omanyte': 6, 'Aerodactyl': 8}  # first inner-chamber stair warp
ITEMS = {
    'Kabuto': ('OranBerry', 'PechaBerry', 'HealPowder', 'EnergyPowder'),
    'Omanyte': ('LeppaBerry', 'MysticWater', 'Stardust', 'StarPiece'),
    'Aerodactyl': ('SitrusBerry', 'MoonStone', 'HealPowder', 'EnergyRoot'),
    'HoOh': ('SitrusBerry', 'LeppaBerry', 'RevivalHerb', 'Charcoal'),
}
ITEM_SPOTS = [(3, 6), (8, 6), (3, 8), (8, 8)]


def mid(name: str) -> str:
    return 'MAP_' + snake(name)


def warp(x: int, y: int, dest: str, wid: int, elev: int = 3) -> dict[str, int | str]:
    return {"x": x, "y": y, "elevation": elev, "dest_map": mid(dest), "dest_warp_id": str(wid)}


def obj(gfx: str, x: int, y: int, script: str, move: str = 'MOVEMENT_TYPE_FACE_DOWN', rx: int = 0, ry: int = 0,
        flag: str = '0', local: str | None = None,
        trainer: int | None = None) -> dict[str, int | str]:
    o = {}
    if local:
        o["local_id"] = local
    o.update({"type": "object", "graphics_id": gfx, "x": x, "y": y, "elevation": 3, "movement_type": move,
              "movement_range_x": rx, "movement_range_y": ry,
              "trainer_type": "TRAINER_TYPE_NORMAL" if trainer else "TRAINER_TYPE_NONE",
              "trainer_sight_or_berry_tree_id": str(trainer or 0), "script": script, "flag": flag})
    return o


def sign(x: int, y: int, script: str, facing: str = 'BG_EVENT_PLAYER_FACING_ANY') -> dict[str, int | str]:
    return {"type": "sign", "x": x, "y": y, "elevation": 0, "player_facing_dir": facing, "script": script}


def header(name: str, layout: str, music: str, mtype: str, **kw: object) -> dict[str, Json]:
    h = {"id": mid(name), "name": name, "layout": layout, "music": music, "region_map_section": MAPSEC,
         "requires_flash": False, "weather": "WEATHER_NONE", "map_type": mtype,
         "allow_cycling": False, "allow_escaping": mtype == 'MAP_TYPE_UNDERGROUND', "allow_running": True,
         "show_map_name": False, "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
         "connections": None, "object_events": [], "warp_events": [], "coord_events": [], "bg_events": []}
    h.update(kw)
    return h


def maps() -> dict[str, dict[str, Json]]:
    M = {}
    # ---- outside -------------------------------------------------------------------------
    o = header('RuinsOfAlph_Outside', layout_id('RuinsOfAlph_Outside'), 'MUS_UNION_CAVE', 'MAP_TYPE_ROUTE',
               weather='WEATHER_SUNNY', allow_cycling=True, show_map_name=True)
    for n in ('HoOh', 'Kabuto', 'Omanyte', 'Aerodactyl', 'Inner'):
        x, y = MOUNDS[n]
        dest = 'RuinsOfAlph_InnerChamber' if n == 'Inner' else 'RuinsOfAlph_%sChamber' % n
        o['warp_events'].append(warp(x + 2, y + 4, dest, 0))
    o['warp_events'].append(warp(LAB[0] + 1, LAB[1] + 3, 'RuinsOfAlph_ResearchCenter', 0))
    o['warp_events'].append(warp(*CAVES[0], 'UnionCave_B1F', 2))
    o['warp_events'].append(warp(*CAVES[1], 'UnionCave_B1F', 3))
    o['warp_events'].append(warp(ruins_of_alph_GATE[0], ruins_of_alph_GATE[1] + 3, 'Route32_RuinsOfAlphGate', 1))
    o['object_events'] = [
        obj('OBJ_EVENT_GFX_YOUNGSTER', 6, 20, 'RuinsOfAlph_Outside_EventScript_Nathan', trainer=3),
        obj('OBJ_EVENT_GFX_FISHER', 13, 17, 'RuinsOfAlph_Outside_EventScript_Fisher', 'MOVEMENT_TYPE_LOOK_AROUND'),
        obj('OBJ_EVENT_GFX_YOUNGSTER', 16, 11, 'RuinsOfAlph_Outside_EventScript_Youngster1',
            'MOVEMENT_TYPE_WANDER_AROUND', 1, 1),
        obj('OBJ_EVENT_GFX_YOUNGSTER', 15, 8, 'RuinsOfAlph_Outside_EventScript_Youngster2',
            'MOVEMENT_TYPE_FACE_UP', local='LOCALID_RUINS_OUTSIDE_YOUNGSTER2'),
    ]
    o['bg_events'] = [sign(*OSIGNS[0], 'RuinsOfAlph_Outside_EventScript_MysteryChamberSign'),
                      sign(*OSIGNS[1], 'RuinsOfAlph_Outside_EventScript_RuinsSign'),
                      sign(*OSIGNS[2], 'RuinsOfAlph_Outside_EventScript_ResearchCenterSign')]
    M['RuinsOfAlph_Outside'] = o
    # ---- gate ----------------------------------------------------------------------------
    g = header('Route32_RuinsOfAlphGate', 'LAYOUT_SAFFRON_CITY_EAST_WEST_ENTRANCE', 'MUS_ROUTE30',  # as Crystal
               'MAP_TYPE_INDOOR', region_map_section='MAPSEC_ROUTE_32')
    g['warp_events'] = ([warp(1, y, 'RuinsOfAlph_Outside', 8) for y in (4, 5, 6)] +
                        [warp(11, y, 'Route32', 2) for y in (4, 5, 6)])
    g['object_events'] = [
        obj('OBJ_EVENT_GFX_POLICEMAN', 6, 2, 'Route32_RuinsOfAlphGate_EventScript_Officer'),
        obj('OBJ_EVENT_GFX_FAT_MAN', 8, 5, 'Route32_RuinsOfAlphGate_EventScript_PokefanM',
            'MOVEMENT_TYPE_WALK_UP_AND_DOWN', 0, 1),
        obj('OBJ_EVENT_GFX_YOUNGSTER', 3, 6, 'Route32_RuinsOfAlphGate_EventScript_Youngster', 'MOVEMENT_TYPE_FACE_UP'),
    ]
    M['Route32_RuinsOfAlphGate'] = g
    # ---- research center -----------------------------------------------------------------
    r = header('RuinsOfAlph_ResearchCenter', 'LAYOUT_CINNABAR_ISLAND_POKEMON_LAB_RESEARCH_ROOM', 'MUS_UNION_CAVE',  # as Crystal
               'MAP_TYPE_INDOOR')
    r['warp_events'] = [warp(7, 9, 'RuinsOfAlph_Outside', 5)]
    r['object_events'] = [
        obj('OBJ_EVENT_GFX_SCIENTIST', 3, 2, 'RuinsOfAlph_ResearchCenter_EventScript_Scientist1',
            'MOVEMENT_TYPE_FACE_UP', local='LOCALID_RESEARCH_CENTER_SCIENTIST1'),
        obj('OBJ_EVENT_GFX_SCIENTIST', 6, 3, 'RuinsOfAlph_ResearchCenter_EventScript_Scientist2',
            'MOVEMENT_TYPE_WANDER_AROUND', 2, 1, local='LOCALID_RESEARCH_CENTER_SCIENTIST2'),
        obj('OBJ_EVENT_GFX_SCIENTIST', 12, 8, 'RuinsOfAlph_ResearchCenter_EventScript_Scientist3',
            'MOVEMENT_TYPE_FACE_UP', local='LOCALID_RESEARCH_CENTER_SCIENTIST3'),
    ]
    r['bg_events'] = [sign(3, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Computer', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(1, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Printer', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(9, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(10, 1, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(12, 7, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH'),
                      sign(13, 7, 'RuinsOfAlph_ResearchCenter_EventScript_Bookshelf', 'BG_EVENT_PLAYER_FACING_NORTH')]
    M['RuinsOfAlph_ResearchCenter'] = r
    # ---- chambers, item rooms, word rooms --------------------------------------------------
    for n in CHAMBERS:
        ch, it, wr = ('RuinsOfAlph_%s%s' % (n, s) for s in ('Chamber', 'ItemRoom', 'WordRoom'))
        c = header(ch, layout_id(ch), 'MUS_UNION_CAVE', 'MAP_TYPE_UNDERGROUND')
        c['warp_events'] = [warp(5, 10, 'RuinsOfAlph_Outside', OUT_WARP[n]), warp(6, 10, 'RuinsOfAlph_Outside', OUT_WARP[n]),
                            warp(5, 4, 'RuinsOfAlph_InnerChamber', INNER_WARP[n]),
                            warp(6, 4, 'RuinsOfAlph_InnerChamber', INNER_WARP[n] + 1),
                            warp(6, 1, it, 0)]
        c['bg_events'] = [sign(3, 3, '%s_EventScript_AncientReplica' % ch), sign(8, 3, '%s_EventScript_AncientReplica' % ch),
                          sign(5, 3, '%s_EventScript_Puzzle' % ch, 'BG_EVENT_PLAYER_FACING_NORTH'),
                          sign(6, 3, '%s_EventScript_Description' % ch, 'BG_EVENT_PLAYER_FACING_NORTH'),
                          sign(6, 1, '%s_EventScript_Wall' % ch, 'BG_EVENT_PLAYER_FACING_NORTH')]
        if n == 'Kabuto':
            c['object_events'] = [
                obj('OBJ_EVENT_GFX_WOMAN_1', 8, 6, '%s_EventScript_Receptionist' % ch),
                obj('OBJ_EVENT_GFX_SCIENTIST', 5, 2, '%s_EventScript_Scientist' % ch, 'MOVEMENT_TYPE_FACE_UP',
                    local='LOCALID_KABUTO_CHAMBER_SCIENTIST')]
        M[ch] = c
        i = header(it, layout_id(it), 'MUS_UNION_CAVE', 'MAP_TYPE_UNDERGROUND')
        i['warp_events'] = [warp(5, 10, ch, 4), warp(6, 10, ch, 4), warp(5, 1, wr, 0), warp(6, 1, wr, 1)]
        i['bg_events'] = [sign(3, 3, '%s_EventScript_AncientReplica' % it), sign(8, 3, '%s_EventScript_AncientReplica' % it)]
        for (x, y), item in zip(ITEM_SPOTS, ITEMS[n]):
            flag = 'FLAG_ITEM_' + snake('RuinsOfAlph_%sItemRoom_%s' % (n, item)).replace('__', '_')
            i['object_events'].append(obj('OBJ_EVENT_GFX_ITEM_BALL', x, y,
                                          'RuinsOfAlph%sItemRoom%s_EventScript_Item' % (n, item), flag=flag))
        M[it] = i
        w = header(wr, layout_id(wr), 'MUS_UNION_CAVE', 'MAP_TYPE_UNDERGROUND')
        w['warp_events'] = [warp(9, 10, it, 2), warp(10, 10, it, 3), warp(17, 1, 'RuinsOfAlph_InnerChamber', INNER_WARP[n])]
        M[wr] = w
    # ---- inner chamber -------------------------------------------------------------------
    ic = header('RuinsOfAlph_InnerChamber', layout_id('RuinsOfAlph_InnerChamber'), 'MUS_UNION_CAVE',
                'MAP_TYPE_UNDERGROUND')
    ic['warp_events'] = [warp(10, 28, 'RuinsOfAlph_Outside', 4), warp(11, 28, 'RuinsOfAlph_Outside', 4)]
    for n in ('HoOh', 'Kabuto', 'Omanyte', 'Aerodactyl'):
        for k, (x, y) in enumerate(INNER_STAIRS[n]):
            ic['warp_events'].append(warp(x, y, 'RuinsOfAlph_%sChamber' % n, 2 + k))
    ic['bg_events'] = [sign(x, y, 'RuinsOfAlph_InnerChamber_EventScript_Statue') for x, y in INNER_STATUES]
    ic['object_events'] = [
        obj('OBJ_EVENT_GFX_FISHER', 4, 8, 'RuinsOfAlph_InnerChamber_EventScript_Fisher', 'MOVEMENT_TYPE_LOOK_AROUND'),
        obj('OBJ_EVENT_GFX_WOMAN_1', 15, 14, 'RuinsOfAlph_InnerChamber_EventScript_Teacher', 'MOVEMENT_TYPE_WANDER_AROUND', 1, 1),
        obj('OBJ_EVENT_GFX_OLD_MAN_1', 12, 20, 'RuinsOfAlph_InnerChamber_EventScript_Gramps', 'MOVEMENT_TYPE_FACE_UP'),
    ]
    M['RuinsOfAlph_InnerChamber'] = ic
    return M


ORDER = (['Route32_RuinsOfAlphGate', 'RuinsOfAlph_Outside', 'RuinsOfAlph_ResearchCenter', 'RuinsOfAlph_InnerChamber'] +
         ['RuinsOfAlph_%s%s' % (n, s) for s in ('Chamber', 'ItemRoom', 'WordRoom') for n in CHAMBERS])


def ruins_events_write() -> None:
    M = maps()
    for name in ORDER:
        d = os.path.join(GAME, 'data/maps', name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'map.json'), 'w') as fh:
            json.dump(M[name], fh, indent=2)
            fh.write('\n')
    p = os.path.join(GAME, 'data/maps/map_groups.json')
    mg = json.load(open(p))
    for name in ORDER:
        if name not in mg[GROUP]:
            mg[GROUP].append(name)
    with open(p, 'w') as fh:
        json.dump(mg, fh, indent=2)
        fh.write('\n')
    print('wrote %d map.json files' % len(ORDER))


# ---------------------------------------------------------------------------------------------
# gen_ilex_forest

ilex_forest_PLAN = [
    'HHHHHHTTTTTTooo.......""""ooTT',  # 0
    'HHHHHHTTTTTT....oooooo""""..TT',  # 1
    'HHHHHHTTTTTTTT.oTTTTTT....TTTT',  # 2
    'HHHHHHTTTTTTTT.oTTTTTTv.vvTTTT',  # 3
    'HHHHHHTTTT""...oTTTTTT"".....o',  # 4
    'HHHHHHTTTT""ooooTTTTTT""oooo..',  # 5
    '".""oooo""""TTTTooTTTT.oTTTTo.',  # 6
    '""""....""".TTTTo.TTTT.oTTTTo.',  # 7
    '""""~~~~~~TTTTTTo.""oo.oTTTTo.',  # 8
    '""""~~~~~~TTTTTToo""...oTTTTo.',  # 9
    'TTTT~~~~~~"""".......oTTTTTTo.',  # 10
    'TTTT~~~~~~"""".oooooooTTTTTT..',  # 11
    'TTTT~~~~...oo.TTTTTTTTTTTTo..o',  # 12
    'TTTT~~~~""ooo.TTTTTTTTTTTT...o',  # 13
    'TTo......oTTo.<.o.TTTT."....TT',  # 14
    'TT..""""ooTTo.<...TTTT""ooooTT',  # 15
    'oo..TT""ooTTTTTTo......oTTTTTT',  # 16
    'o..STT""..TTTTTTooooooooTTTTTT',  # 17
    '""..TTTTTTTTTTTTTTTTTTTTTTTTTT',  # 18
    '"".oTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 19
    '.oTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 20
    '.oTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 21
    '.oTTTTo.P.TTTToooooo""<....>".',  # 22
    '.oTTTTo...TTTTo.....""wvv.ve""',  # 23
    '..........TTTTo.TTTT..........',  # 24
    'ooooooooCoTTTTo.TTTTooooooooo.',  # 25
    'TTTTTTTT.oTTTT""TTTTTTTTTTTTo.',  # 26
    'TTTTTTTT.oTTTT""TTTTTTTTTTTTo.',  # 27
    'TT"""....oTTTT"""""""".oTTTT""',  # 28
    'TT"""""".oTTTT"."""""".oTTTT""',  # 29
    'TT""TTTT.oTTTT""TTTTTT""oooo""',  # 30
    'TT""TTTT.oTTTT."TTTTTT."....."',  # 31
    'oo""TTTT.oTTTT.oTTTT.".oTTTT""',  # 32
    '..""TTTT.oTTTT.oTTTT"".oTTTT""',  # 33
    '""TTTTTT"""""".oTTTT""oooooo.o',  # 34
    '""TTTTTT"".""".oTTTT"".......o',  # 35
    '""TTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 36
    '""TTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 37
    '""ooTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 38
    '""oHHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 39
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 40
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 41
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 42
    '"".HHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 43
    'TToHHHHHHHTTTTTTTTTTTTTTTTTTTT',  # 44
    'TTooTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 45
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 46
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 47
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 48
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 49
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 50
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 51
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 52
    'TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 53
]
ilex_forest_W, ilex_forest_H = 30, 54
FOREST_TS = os.path.join(GAME, 'data/tilesets/secondary/viridian_forest')
ilex_forest_ORIG_TILES, ilex_forest_ORIG_METATILES = 112, 43          # Viridian Forest's own; ours are appended
SHRINE = 0x280 + ilex_forest_ORIG_METATILES               # 0x2AB
SHRINE_PAL = 10                               # greys, tans and a pale yellow
SHRINE_GROUND = 0x008                         # its bottom layer: the ground at (8,22)
SHRINE_ART = (                                # palette 10 indices, '.' transparent
    '......7777......',
    '....77455477....',
    '..774555555477..',
    '.74555555555547.',
    '7445555555555447',
    '7777777777777777',
    '...7DDDDDDDD7...',
    '...7D777777D7...',
    '...7D766667D7...',
    '...7D76BB67D7...',
    '...7D766667D7...',
    '...7E766667E7...',
    '..777777777777..',
    '.73333333333337.',
    '.74444444444447.',
    '.77777777777777.',
)
NORTH_GATE = ((0x044, 0x045, 0x045, 0x045, 0x045, 0x046),     # roof
              (0x04C, 0x04D, 0x04D, 0x04D, 0x04D, 0x04E),
              (0x183, 0x184, 0x184, 0x184, 0x184, 0x185),     # windows
              (0x1B6, 0x1B5, 0x1B5, 0x1B5, 0x1B5, 0x1B7),
              (0x188, 0x189, 0x18A, 0x05D, 0x05D, 0x05E),     # Viridian Forest's gate door, 1 wide
              (0x190, 0x191, 0x192, 0x065, 0x065, 0x066))
NORTH_DOOR = (1, 5)          # 0x191 MB_CAVE_DOOR, warp 0 -> Route34IlexForestGate
SOUTH_GATE = (3, 39)         # Route 8's gate columns 0-6; east arrow warp (3,42), warp 1
GATE34_COUNTER = {(7, 2): 0x282 | WALK, (8, 2): 0x282 | WALK,   # floor (was a plant)
                  (7, 3): 0x2EC | WALK, (8, 3): 0x2EC | WALK,   # counter top: the teacher stands here
                  (7, 4): 0x2A5 | SOLID, (8, 4): 0x2A5 | SOLID}  # counter front, MB_COUNTER


def ilex_forest_at(x: int, y: int, out: str = 'T') -> str:
    return ilex_forest_PLAN[y][x] if 0 <= x < ilex_forest_W and 0 <= y < ilex_forest_H else out


def ilex_forest_tree(x: int, y: int) -> int:
    return forest_tree(x + PAD, y + PAD)


def ledge(x: int, y: int) -> int:
    c = ilex_forest_at(x, y)
    if c == 'v':
        l, r = ilex_forest_at(x - 1, y), ilex_forest_at(x + 1, y)
        if l in 'vw' and r in 've':
            return 0x087
        if l in 'vw':
            return 0x0B1                            # right end
        if r in 've':
            return 0x0B0                            # left end
        return 0x0B1 if l == 'T' else 0x0B0 if r == 'T' else 0x087   # a single one grows out of a tree
    if c == 'w':
        return 0x08D
    if c == 'e':
        return 0x08E
    if c == '<':
        return 0x085 if ilex_forest_at(x, y - 1) == '<' else 0x083
    return 0x086 if ilex_forest_at(x, y - 1) == '>' else 0x084


PAD = 2
PP = ['T' * (ilex_forest_W + 2 * PAD)] * PAD + ['T' * PAD + r + 'T' * PAD for r in ilex_forest_PLAN] + ['T' * (ilex_forest_W + 2 * PAD)] * PAD
PW, PH = ilex_forest_W + 2 * PAD, ilex_forest_H + 2 * PAD
# Viridian Forest trees, 2 wide (left half on even x): a crown CROWN on the tile above the run, then
# rows A (even y) and B (odd y) alternating, the last A row LAST, and the trunk row BOTTOM.
CROWN, ROW_A, ROW_B, LAST, BOTTOM = (0x288, 0x28A), (0x290, 0x292), (0x298, 0x29A), (0x2A0, 0x2A2), (0x2A3, 0x2A5)


def pat(x: int, y: int) -> str:
    return PP[y][x] if 0 <= x < PW and 0 <= y < PH else 'T'


def ilex_forest_is_tree(x: int, y: int) -> bool:
    return pat(x, y) in 'TH'          # a gate building continues the trees it is stamped over


def forest_tree(x: int, y: int) -> int:
    """Padded coordinates. Crystal's runs start on even and end on odd rows, so a run is always
    A B ... LAST BOTTOM with its crown on the row above (see crowns())."""
    i = x % 2
    if not ilex_forest_is_tree(x, y + 1):
        assert y % 2 == 1 or pat(x, y) == 'H', ('tree run ends on an even row', x, y)
        return BOTTOM[i]
    if not ilex_forest_is_tree(x, y + 2):
        return LAST[i]
    return (ROW_A if y % 2 == 0 else ROW_B)[i]


def pad(m: list[list[int]]) -> list[list[int]]:
    """The built plan inside a PAD-wide ring of trees."""
    return [[m[y - PAD][x - PAD] if PAD <= x < ilex_forest_W + PAD and PAD <= y < ilex_forest_H + PAD else forest_tree(x, y) | SOLID
             for x in range(PW)] for y in range(PH)]


def crown_cells() -> list[tuple[int, int]]:
    """Tiles just above a tree run (padded coordinates): its crown is drawn over what is there."""
    out = []
    for y in range(PH - 1):
        for x in range(PW):
            if pat(x, y + 1) == 'T' and not ilex_forest_is_tree(x, y):
                assert (y + 1) % 2 == 0, ('tree run starts on an odd row', x, y + 1)
                out.append((x, y))
    return out


def _renderer() -> Renderer:
    d = tileset_dirs()
    return Renderer(Tileset(d['gTileset_General']), Tileset(d['gTileset_ViridianForest']))


def _entries(r: Renderer, mid: int) -> tuple[int, ...]:
    ts, i = (r.pri, mid) if mid < 0x280 else (r.sec, mid - 0x280)
    return ts.metatiles[i * 8:i * 8 + 8]


def _quadrant(r: Renderer, mid: int, q: int, layers: Iterable[int] = (0, 1)
              ) -> tuple[list[list[tuple[int, int, int] | None]], list[int]]:
    """16 colours -> RGB of one 8x8 quadrant of a metatile (None = transparent), and the palettes used."""
    px = [[None] * 8 for _ in range(8)]
    pals = []
    for layer in layers:
        e = _entries(r, mid)[layer * 4 + q]
        t, hf, vf, pal = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
        src = r.pri.tile(t) if t < 640 else r.sec.tile(t - 640)
        if any(any(row) for row in src):
            pals.append(pal)
        for y in range(8):
            for x in range(8):
                c = src[7 - y if vf else y][7 - x if hf else x]
                if c:
                    px[y][x] = r.pals[pal][c]
    return px, pals


def _index(px: list[list[tuple[int, int, int] | None]], pal: Sequence[tuple[int, int, int]],
           opaque: bool) -> list[list[int]] | None:
    """RGB pixels -> colour indices of one palette (exact colours only; index 0 = transparent)."""
    out = []
    for row in px:
        o = []
        for c in row:
            if c is None:
                assert not opaque, 'hole in an opaque tile'
                o.append(0)
            else:
                k = [i for i in range(1, 16) if tuple(pal[i]) == tuple(c)]
                if not k:
                    return None
                o.append(k[0])
        out.append(o)
    return out


def crown_metatiles(bases: list[tuple[int, int]]) -> tuple[list[list[list[int]]], list[list[int]]]:
    """For each (base metatile, half): bottom layer = the base flattened into one opaque layer,
    top layer = the Viridian Forest crown's own pixels (what 0x288/0x28A draw over plain ground
    0x008). Layer NORMAL, so the crown is drawn over the player walking behind the tree."""
    r = _renderer()
    tiles, metas = [], []

    def add(pix: list[list[int]]) -> int:
        if pix not in tiles:
            tiles.append(pix)
        return ilex_forest_ORIG_TILES + 4 + tiles.index(pix)

    for base, half in bases:
        bottom, top = [], []
        for q in range(4):
            px, pals = _quadrant(r, base, q)
            if pals:
                ix = next((p, g) for p in pals for g in [_index(px, r.pals[p], True)] if g)
                bottom.append((640 + add(ix[1])) | ix[0] << 12)
            else:
                bottom.append(_entries(r, base)[q])
            crown, cp = _quadrant(r, CROWN[half], q)
            ground, _ = _quadrant(r, 0x008, q)
            only = [[c if c != g else None for c, g in zip(cr, gr)] for cr, gr in zip(crown, ground)]
            if any(c for row in only for c in row):
                p = next(p for p in cp if p >= 7 and _index(only, r.pals[p], False))
                top.append((640 + add(_index(only, r.pals[p], False))) | p << 12)
            else:
                top.append(0)
        metas.append(bottom + top)
    return tiles, metas


def write_tileset_extras(crowns: list[tuple[int, int]]) -> None:
    """Append our tiles and metatiles to the Viridian Forest tileset (reruns replace them): the
    shrine SHRINE (4 tiles), then the crown metatiles from SHRINE + 1 on, one per (base, half)."""
    attrs_g = open(os.path.join(GAME, 'data/tilesets/primary/general/metatile_attributes.bin'), 'rb').read()
    ctiles, cmetas = crown_metatiles(crowns)
    ntiles = ilex_forest_ORIG_TILES + 4 + len(ctiles)
    shrine = [[[0 if ch == '.' else int(ch, 16) for ch in SHRINE_ART[(q // 2) * 8 + y][(q % 2) * 8:(q % 2) * 8 + 8]]
               for y in range(8)] for q in range(4)]
    gm = open(os.path.join(GAME, 'data/tilesets/primary/general/metatiles.bin'), 'rb').read()
    metas = list(struct.unpack_from('<4H', gm, SHRINE_GROUND * 16)) + [(640 + ilex_forest_ORIG_TILES + q) | (SHRINE_PAL << 12) for q in range(4)]
    attrs = [1 << 29]                                            # shrine: behaviour 0, layer COVERED
    for (base, half), mt in zip(crowns, cmetas):
        metas += mt
        attrs.append(struct.unpack_from('<I', attrs_g, 4 * base)[0] & ~(3 << 29))   # base's behaviour, layer NORMAL
    append_tileset(FOREST_TS, ilex_forest_ORIG_TILES, ilex_forest_ORIG_METATILES, shrine + ctiles, metas, attrs)
    print('viridian_forest tileset: %d tiles, %d metatiles (shrine %s, %d crowns)' % (
        ntiles, ilex_forest_ORIG_METATILES + 1 + len(crowns), hex(SHRINE), len(crowns)))


def add_crowns(mp: list[list[int]]) -> list[list[int]]:
    """Put the crowns on the padded map and write the tileset extras they need."""
    cells = crown_cells()
    bases = []
    for x, y in cells:
        key = (mp[y][x] & 0x3FF, x % 2)
        assert key[0] < 0x280, ('crown over a secondary metatile', x, y, hex(key[0]))
        if key not in bases:
            bases.append(key)
        mp[y][x] = (SHRINE + 1 + bases.index(key)) | (mp[y][x] & 0xFC00)
    write_tileset_extras(bases)
    return mp


def ilex_forest_build() -> list[list[int]]:
    pond = Map([''.join('~' if c == '~' else '.' for c in r) for r in ilex_forest_PLAN])
    m = [[0] * ilex_forest_W for _ in range(ilex_forest_H)]
    for y in range(ilex_forest_H):
        for x in range(ilex_forest_W):
            c = ilex_forest_PLAN[y][x]
            if c == 'T':
                v = ilex_forest_tree(x, y) | SOLID
            elif c == 'o':
                v = 0x005 | SOLID                   # round bush
            elif c in '.C':
                v = (0x133 if ilex_forest_at(x, y - 1) == '~' else ((0x008, 0x009), (0x010, 0x011))[y % 2][x % 2]) | WALK
            elif c == '"':
                v = 0x00D | WALK
            elif c == '~':
                v = pond.water(x, y) | WATER
            elif c in 'v<>we':
                v = ledge(x, y) | SOLID
            elif c == 'S':
                v = 0x003 | SOLID
            elif c == 'P':
                v = SHRINE | SOLID
            elif c == 'H':
                v = 0
            else:
                raise ValueError((c, x, y))
            m[y][x] = v
    for j, row in enumerate(NORTH_GATE):
        for i, t in enumerate(row):
            m[j][i] = t | (WALK if (i, j) == NORTH_DOOR else SOLID)
    r8 = load('Route8', 72)
    gx, gy = SOUTH_GATE
    for j in range(6):
        for i in range(7):
            m[gy + j][gx + i] = r8[7 + j][i]
    assert all(m[y][x] for y in range(ilex_forest_H) for x in range(ilex_forest_W)), 'unfilled H cells'
    return m


def gate34() -> list[list[int]]:
    m = load('SaffronCity_NorthSouthEntrance', 9)
    for (x, y), v in GATE34_COUNTER.items():
        m[y][x] = v
    return m


def crystal_check(m: list[list[int]]) -> None:
    """Print every tile whose walkability differs from Crystal's IlexForest (none expected
    beyond the ledges and the Cut tree described above)."""
    cr = os.path.join(GAME, '..', 'pokecrystal')
    coll = [l.split(';')[0].replace('tilecoll', '').strip().split(', ')
            for l in open(os.path.join(cr, 'data/tilesets/forest_collision.asm')) if l.strip().startswith('tilecoll')]
    blk = open(os.path.join(cr, 'maps/IlexForest.blk'), 'rb').read()
    walk_c = {'FLOOR', 'DOOR', 'WARP_CARPET_RIGHT', 'HOP_DOWN', 'HOP_LEFT', 'HOP_DOWN_LEFT', 'HOP_DOWN_RIGHT'}
    expected = {(8, 25)}
    diff = []
    for i, b in enumerate(blk[:15 * 27]):
        for k in range(4):
            x, y = 2 * (i % 15) + k % 2, 2 * (i // 15) + k // 2
            c = coll[b][k]
            cw = 'water' if c == 'WATER' else c in walk_c
            v = m[y][x]
            fw = 'water' if v >> 12 == 1 and not v & 0xC00 else not v & 0xC00
            if cw != fw and (x, y) not in expected:
                diff.append((x, y, c, hex(v)))
    print('walkability differs from Crystal at', diff if diff else 'no tile')


def write_layout(name: str, lid: str, m: list[list[int]], pri: str, sec: str, border: str | Sequence[int]) -> None:
    out = write_layout_bins(name, m, border)
    layouts_json_upsert([layout_entry(name, lid, m, pri, sec)])
    print('wrote', out, len(m[0]), 'x', len(m))


def gen_ilex_forest(argv: Sequence[str] = ()) -> None:
    """Generate Ilex Forest (General + ViridianForest tilesets) and the Route 34 gate's layout.

    tools/tbd.py gen ilex_forest     layouts IlexForest and Route34IlexForestGate (+ layouts.json),
                                   and the shrine metatile appended to the ViridianForest tileset

    Trees are Viridian Forest's tall trees. They need an odd number of rows to close and Crystal's
    runs are even, so each run's crown (0x288/0x28A) is drawn on the tile above it, over whatever
    is there (ground, tall grass, a bush, a ledge): new metatiles whose bottom layer is that tile
    flattened and whose top layer is the crown, layer NORMAL, so you walk behind it. Behaviour and
    collision stay the base tile's. Small trees ('o') are all round bushes, as Crystal draws them.

    The plan keeps Crystal's tile coordinates 1:1 (15x27 blocks = 30x54 tiles). The layout adds a
    ring of PAD = 2 tree tiles (34x58): Crystal's forest walks right up to the map
    edge, and FireRed's 2x2 border can't close a tree above or beside walkable ground, so trees
    there were cut off. So map.json and scripts use Crystal's coordinates + (2,2). Every tile is
    walkable exactly where Crystal's is (the check at the end compares with pokecrystal), except:
    Crystal's ledges are flagged on the tile you stand on, FireRed's on the tile you jump over, so
    the fence tiles behind Crystal's ledges become FireRed ledges ((22,3) (24,3) (25,3) and
    (23,23) (24,23) (26,23) south, (14,14) (14,15) (22,22) west, (27,22) east); and the Cut tree
    (8,25) is walkable ground under an OBJ_EVENT_GFX_CUT_TREE object (IlexForest/map.json).
    Legend:  T  Viridian Forest tree, 2 tiles wide (left half on even x)
         o  small tree: a round bush
         .  ground   "  tall grass (wild encounters)   ~  pond   C  ground under the Cut tree
         v < >  ledges (jump down / west / east)   w e  bottom corners of a < / > column
         S  sign   P  shrine (our own metatile SHRINE)   H  gate buildings, stamped: north (0-5, 0-5) door (1,5); south =
         Route 8's gate without its east strip, (3,39), arrow door (3,42)
    The Route 34 gate is Saffron's north-south gate with a counter at (7-8, 3-4) for the teacher.
    """
    m = ilex_forest_build()
    crystal_check(m)
    write_layout('IlexForest', 'LAYOUT_ILEX_FOREST', add_crowns(pad(m)), 'gTileset_General', 'gTileset_ViridianForest',
                 [t | SOLID for t in ROW_A + ROW_B])
    write_layout('Route34IlexForestGate', 'LAYOUT_ROUTE34_ILEX_FOREST_GATE', gate34(), 'gTileset_Building',
                 'gTileset_GenericBuilding2', 'SaffronCity_NorthSouthEntrance')


# ---------------------------------------------------------------------------------------------
# gen_route34

route34_W = '~'
route34_PLAN = (
    [seg((T, 10), (G, 2), (T, 12))] * 4 +                                   # 0-3   lane to Goldenrod x10-11
    [seg((T, 8), (G, 14), 'TT')] * 2 +                                      # 4-5
    [seg('TT', (route34_W, 6), (R, 2), (G, 12), 'TT')] * 4 +                # 6-9   route sign, Camper Todd
    [seg('TT', (route34_W, 6), (G, 4), (P, 10), 'TT')] * 8 +                # 10-17 Day Care house x13-20 y11-16
    [seg('TT', (route34_W, 6), (G, 14), 'TT')] * 2 +                        # 18-19 Day Care yard x14-21 y18-23
    [seg('TT', (route34_W, 8), (G, 12), 'TT')] * 4 +                        # 20-23 the water widens, as in Crystal
    [seg('TT', (route34_W, 8), (G, 4), (R, 6), (G, 2), 'TT')] * 4 +         # 24-27
    [seg('TT', (route34_W, 6), (G, 14), 'TT')] * 2 +                        # 28-29 narrows again (shore lip above the grass)
    [seg('TT', (route34_W, 6), (R, 4), (G, 4), (R, 4), (G, 2), 'TT')] * 4 +  # 30-33 left patch against the water
    [seg('TT', (route34_W, 6), (G, 14), 'TT')] * 6 +                        # 34-39
    [seg('TT', (route34_W, 6), (T, 4), (G, 10), 'TT')] * 2 +                # 40-41
    [seg('TT', (G, 6), (T, 4), (G, 6), (T, 6))] +                           # 42    beach's shore lip; gate x12-17 y42-49
    [seg('TT', (P, 6), (T, 4), (G, 6), (T, 6))] * 5 +                       # 43-47 the Cooltrainers' beach (Surf)
    [seg((T, 12), (G, 6), (T, 6))] * 2                                      # 48-49
)
route34_HOUSE = (13, 11)            # Day Care: door (16,15), mailbox (14,15)
route34_YARD = (14, 18, 8, 6)       # fenced yard x, y, w, h
route34_GATE = (12, 42)             # Route 5's gate, entry tiles (14,42) (15,42)
route34_SIGNS = [(14, 6), (11, 15), (13, 39)]   # route sign, Day Care sign, trainer tips
# wooden fence of the General tileset (as round Four Island's Day Care yard)
FENCE = dict(nw=0x0E8, n=0x0E6, ne=0x0E9, w=0x0F0, e=0x0F1, sw=0x0F8, s=0x0E6, se=0x0F9)


def fence_ring(mp: Map, x: int, y: int, w: int, h: int) -> None:
    """A closed wooden fence round the w x h rectangle at (x, y); the inside keeps its tiles."""
    for i in range(w):
        for j in range(h):
            side = ('n' if j == 0 else 's' if j == h - 1 else '') + ('w' if i == 0 else 'e' if i == w - 1 else '')
            if side:
                mp.m[y + j][x + i] = FENCE[side] | SOLID


def route34_build() -> Map:
    rows = [list(r) for r in route34_PLAN]
    for x, y in route34_SIGNS:
        rows[y][x] = 'S'
    mp = Map([''.join(r) for r in rows])
    mp.build()
    house(mp, *route34_HOUSE)
    fence_ring(mp, *route34_YARD)
    mp.stamp(load('Route5', 48), 22, 32, 6, 8, *route34_GATE)
    return mp


def gen_route34(argv: Sequence[str] = ()) -> None:
    """Generate pokefirered/data/layouts/Route34 (General + PalletTown tilesets).

    Crystal's Route 34 in FireRed sizes, top to bottom: the lane to Goldenrod City (x10-11, a
    guard stops you until Goldenrod is built), the Day Care house and its fenced yard, open
    grass with the trainers, the Ilex Forest gate at the bottom (Route 5's gate, entry tiles
    (14,42) (15,42)), and down the west side the water that leads to the Cooltrainers' beach
    (x2-7, y43-47), reachable only by Surf. Legend: the jmap helpers in tools/tbd.py.
    """
    mp = route34_build()
    seen, allw = reach(mp.m, (14, 41))
    beach = {(x, y) for (x, y) in allw if x < 8 and y > 41}
    yx, yy, yw, yh = route34_YARD
    closed = {(x, y) for (x, y) in allw if (yx < x < yx + yw - 1 and yy < y < yy + yh - 1) or y > 42}
    assert (10, 0) in seen and (16, 16) in seen, 'lane or Day Care door cut off'
    assert not beach & seen, 'the beach must need Surf'
    assert allw - seen == beach | closed, sorted(allw - seen - beach - closed)
    mp.write('Route34')
    layouts_json_upsert([layout_entry('Route34', 'LAYOUT_ROUTE34', mp.m, 'gTileset_General', 'gTileset_PalletTown')])


# ---------------------------------------------------------------------------------------------
# gen_goldenrod

goldenrod_W, goldenrod_H = 42, 40
# Streets (grey pavement, 2 rows tall): the avenue x19-22 from the Route 35 gate down to the south
# street, then a 2-wide lane x20-21 between trees to the bottom edge (Route 34).
goldenrod_STREETS = [(9, 9, 39, 10), (2, 17, 39, 18), (2, 32, 39, 33), (19, 7, 22, 33), (20, 34, 21, 37)]
goldenrod_LANE_X = (20, 21)
# Buildings: name -> (kind, x, y). Doors are listed in goldenrod_doors().
goldenrod_BUILDINGS = {
    'radio_tower':    ('tower', 2, 2),         # 7x14, door (5,15)
    'underground_n':  ('hut', 9, 4),           # 4x4, door (10,7)
    'name_rater':     ('apt_door_chimney', 13, 3),   # door (14,7)
    'gate':           ('gate', 18, 0),         # Route 35 gate, doors (20,5) (21,5) walked onto
    'gym':            ('gym', 25, 3),          # 8x5, door (28,7)
    'flower_shop':    ('shop', 35, 4),         # 3x4, door (36,7)
    'station':        ('station', 10, 11),     # 8x5, door (11,15)
    'apt_ne1':        ('apt', 25, 11),
    'apt_ne2':        ('apt_chimney', 29, 11),
    'pp_speech':      ('apt_door', 34, 11),    # door (35,15)
    'bills_family':   ('apt_door_chimney', 3, 20),   # door (4,24)
    'game_corner':    ('game_corner', 10, 20), # 7x5 + arch legs, door (13,24)
    'happiness':      ('apt_door', 35, 20),    # door (36,24)
    'dept_store':     ('dept_store', 24, 21),  # 9x11, doors (26,30) (30,30)
    'apt_sw':         ('apt', 3, 26),
    'underground_s':  ('hut', 8, 27),          # door (9,30)
    'pokecenter':     ('center', 13, 26),      # door (15,30)
    'bike_shop':      ('apt_door_chimney', 35, 26),  # door (36,30)
}
goldenrod_SIGNS = {
    'station': (12, 16), 'radio_tower': (4, 16), 'dept_store': (23, 31), 'gym': (24, 8),
    'city': (23, 19), 'bike_shop': (34, 30), 'game_corner': (16, 25), 'name_rater': (13, 8),
    'underground_n': (9, 8), 'underground_s': (12, 30), 'pokecenter': (18, 30), 'flower_shop': (34, 7),
}
goldenrod_FLOWERS = [(38, 5), (39, 5), (38, 6), (39, 6)]   # the flower shop's bed
# White fence runs (x0, x1, y) along the top row of the Game Corner and the flower shop, whose
# Celadon top rows have that fence drawn behind the roof.
goldenrod_FENCES = [(8, 18, 20), (34, 39, 4)]
_goldenrod_cel = []


def goldenrod_cel() -> list[list[int]]:
    """Celadon City's blocks (60x40): the only source of secondary metatiles here."""
    if not _goldenrod_cel:
        _goldenrod_cel.append(load('CeladonCity', 60))
    return _goldenrod_cel[0]


def goldenrod_rect(src: list[list[int]], sx: int, sy: int, w: int, h: int) -> list[list[int]]:
    return [list(src[sy + j][sx:sx + w]) for j in range(h)]


def goldenrod_apt(chimney: bool = False, door: bool = False, pairs: int = 1) -> list[list[int]]:
    """Celadon's small green apartment block, 4x5 (2 + 2*pairs wide). Door (if any) at
    (x+1, y+4): Celadon only draws its door frame at the left end of a block."""
    c = goldenrod_cel()
    # the roof's top row: Celadon draws it on pavement (y25) or on grass (y17); ours stand on grass
    top = goldenrod_rect(c, 44 if chimney else 48, 17, 4, 1) + goldenrod_rect(c, 36 if chimney else 32, 26, 4, 2)
    bot = goldenrod_rect(c, 36 if door else 32, 28, 4, 2)
    rows = top + bot
    plain = goldenrod_rect(c, 48, 17, 4, 1) + goldenrod_rect(c, 32, 26, 4, 4)
    out = []
    for j, r in enumerate(rows):
        mid = [plain[j][1], plain[j][2]] * pairs
        if door and j >= 3:
            mid[:2] = [r[1], r[2]]                 # the door and its right frame
        if chimney and j < 3 and pairs == 1:
            mid = [r[1], r[2]]
        out.append([r[0]] + mid + [r[3]])
    return out


def goldenrod_tower(floors: int = 8) -> list[list[int]]:
    """Celadon's purple-striped condominium (7 wide) stretched to a tower: roof rows, `floors`
    rows of windows, the door rows of the one with a front door. Door at (x+3, bottom)."""
    c = goldenrod_cel()
    return goldenrod_rect(c, 18, 4, 7, 4) + goldenrod_rect(c, 18, 8, 7, 1) * floors + goldenrod_rect(c, 27, 10, 7, 2)


def goldenrod_shape(kind: str) -> list[list[int]]:
    c = goldenrod_cel()
    if kind == 'tower':
        return goldenrod_tower()
    if kind == 'hut':                          # Route 5's Underground Path hut (primary tiles)
        return goldenrod_rect(load('Route5', 48), 30, 28, 4, 4)
    if kind == 'gate':                         # Route 5's gate building, south face (primary tiles)
        return goldenrod_rect(load('Route5', 48), 22, 33, 6, 7)
    if kind == 'gym':                          # Celadon Gym (primary tiles)
        return goldenrod_rect(c, 8, 26, 8, 5)
    if kind == 'shop':                         # Celadon's Game Corner prize house
        return goldenrod_rect(c, 38, 17, 3, 4)
    if kind == 'game_corner':
        return goldenrod_rect(c, 31, 17, 7, 5)
    if kind == 'dept_store':
        return goldenrod_rect(c, 9, 5, 9, 11)
    if kind == 'station':
        return goldenrod_apt(door=True, pairs=3)
    if kind.startswith('apt'):
        return goldenrod_apt(chimney='chimney' in kind, door='door' in kind)
    raise ValueError(kind)


def goldenrod_doors() -> dict[str, list[tuple[int, int]]]:
    """name -> list of door tiles (warp tiles). All are pressed toward from the tile below,
    except the gate's, which are walked onto."""
    B = goldenrod_BUILDINGS
    off = {'tower': [(3, 13)], 'hut': [(1, 3)], 'gate': [(2, 5), (3, 5)], 'gym': [(3, 4)], 'shop': [(1, 3)],
           'game_corner': [(3, 4)], 'dept_store': [(2, 9), (6, 9)], 'station': [(1, 4)], 'center': [(2, 4)],
           'apt_door': [(1, 4)], 'apt_door_chimney': [(1, 4)]}
    return {n: [(x + dx, y + dy) for dx, dy in off[k]] for n, (k, x, y) in B.items() if k in off}


def goldenrod_plan() -> list[str]:
    W, H = goldenrod_W, goldenrod_H
    rows = [['.'] * W for _ in range(H)]

    def fill(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                rows[y][x] = ch
    fill(0, 0, 1, H - 1, T)
    fill(W - 2, 0, W - 1, H - 1, T)
    fill(0, 0, W - 1, 1, T)
    fill(0, 34, W - 1, H - 1, T)
    gx = goldenrod_BUILDINGS['gate'][1]
    fill(gx, 0, gx + 5, 1, '.')                # under the gate stamp
    for x0, y0, x1, y1 in goldenrod_STREETS:
        fill(x0, y0, x1, y1, P)
    lx = goldenrod_LANE_X
    fill(lx[0], H - 2, lx[1], H - 1, '.')      # the lane's last rows are grass, as Route 34's lane
    for x, y in goldenrod_SIGNS.values():
        rows[y][x] = 'S'
    return [''.join(r) for r in rows]


def goldenrod_build() -> Map:
    mp = Map(goldenrod_plan(), ground='pavement')
    mp.build()
    c = goldenrod_cel()
    for name, (kind, x, y) in goldenrod_BUILDINGS.items():
        if kind == 'center':
            center(mp, x, y)
            continue
        for j, r in enumerate(goldenrod_shape(kind)):
            for i, v in enumerate(r):
                mp.m[y + j][x + i] = v
        if kind == 'gate':                     # Route 5's fence posts beside the steps: grass here
            for gx in (x, x + 5):
                mp.m[y + 6][gx] = mp.cell(gx, y + 6)
        if kind == 'game_corner':              # the arch's two legs below the entrance
            mp.m[y + 5][x + 2], mp.m[y + 5][x + 4] = c[22][33], c[22][35]
        if kind == 'dept_store':               # the street's top edge opens under both doors
            for dx in (2, 6):
                for i, t in enumerate((0x317, 0x16E, 0x31F)):
                    mp.m[y + 11][x + dx - 1 + i] = t | WALK
    gx, gy = goldenrod_SIGNS['gym']            # the Gym's own 2-tile sign (as Celadon's)
    mp.m[gy - 1][gx], mp.m[gy][gx] = c[30][16], c[31][16]
    for x, y in goldenrod_FLOWERS:
        mp.m[y][x] = 0x004 | WALK
    for x0, x1, y in goldenrod_FENCES:
        for x in range(x0, x1 + 1):
            if mp.m[y][x] & 0x3FF in (0x008, 0x009, 0x010, 0x011):
                mp.m[y][x] = 0x0E7 | SOLID
    return mp


def goldenrod_check(mp: Map) -> None:
    m = mp.m
    cel_ids = {v & 0x3FF for r in goldenrod_cel() for v in r}
    bad = [(x, y, hex(v & 0x3FF)) for y, r in enumerate(m) for x, v in enumerate(r)
           if (v & 0x3FF) >= 0x280 and (v & 0x3FF) not in cel_ids]
    assert not bad, ('secondary metatiles not from Celadon City', bad)
    lane = (goldenrod_LANE_X[0], goldenrod_H - 1)
    seen, allw = reach(m, lane)
    for name, doors in goldenrod_doors().items():
        for x, y in doors:
            front = (x, y) if name == 'gate' else (x, y + 1)
            assert front in seen, ('door not reachable', name, (x, y))
    for name, (x, y) in goldenrod_SIGNS.items():
        assert m[y][x] & 0xC00, ('sign not solid', name)
        assert any(p in seen for p in ((x, y + 1), (x - 1, y), (x + 1, y))), ('sign not readable', name)
    assert allw == seen, ('walkable tiles cut off', sorted(allw - seen))
    for y in (0, goldenrod_H - 1):
        assert all(m[y][x] & 0xC00 for x in range(goldenrod_W) if x not in goldenrod_LANE_X and not (y == 0 and
                   goldenrod_BUILDINGS['gate'][1] <= x < goldenrod_BUILDINGS['gate'][1] + 6)), ('open edge', y)


def gen_goldenrod(argv: Sequence[str] = ()) -> None:
    """Generate pokeTBD/data/layouts/GoldenrodCity (General + CeladonCity tilesets).

    Crystal's Goldenrod street plan in FireRed sizes (42x40): the avenue x19-22 from the Route 35
    gate (top edge, doors (20,5) (21,5) walked onto) down to the 2-wide lane x20-21 at the bottom
    edge (Route 34); east-west streets on y9-10, y17-18 and y32-33. Radio Tower west, Gym north,
    Game Corner middle, Dept. Store and Pokemon Center south. Buildings are Celadon City's (or
    primary metatiles): goldenrod_BUILDINGS and goldenrod_doors() list them and their doors,
    goldenrod_SIGNS the sign tiles. Legend: the jmap helpers in tools/tbd.py.
    """
    mp = goldenrod_build()
    goldenrod_check(mp)
    mp.write('GoldenrodCity')
    layouts_json_upsert([layout_entry('GoldenrodCity', 'LAYOUT_GOLDENROD_CITY', mp.m, 'gTileset_General', 'gTileset_CeladonCity')])
    for name, doors in goldenrod_doors().items():
        print('  %-14s door %s' % (name, ' '.join('(%d,%d)' % d for d in doors)))


# ---------------------------------------------------------------------------------------------
# gen_goldenrod_gym

# Crystal's GoldenrodGym (10x9 blocks = 20x18) walkability, one sky row added below; the flower
# boxes of Crystal's maze are open sky here. Coordinates are Crystal's. Crystal's floor at (0,14)
# (0,15), shut in beside the left statue, is sky too.
goldenrod_gym_PLAN = [
    '####################',
    '##................##',
    '.......#####........',
    '..######....######..',
    '...###.#..###.###..#',
    '.#..#....##....#....',
    '.#..#.........#.....',
    '....#..#..#...#.##..',
    '.####..#..#...#..##.',
    '..#...........##..#.',
    '...##.#.##..#...#.#.',
    '.#..#..........##.#.',
    '..#.##........#...#.',
    '#....#..........##..',
    '##..#.#.####..###.#.',
    '#S..S.###..##.#.....',
    '#......##....##.#...',
    '..DD......##......##',
    '####################',
]
goldenrod_gym_WHITNEY = (8, 3)
goldenrod_gym_TRAINERS = {'Lass Carrie': (9, 13), 'Lass Bridget': (9, 6),
                          'Beauty Victoria': (0, 2), 'Beauty Samantha': (19, 5)}
goldenrod_gym_GUIDE = (5, 15)


def gen_goldenrod_gym(argv: Sequence[str] = ()) -> None:
    """Generate Goldenrod Gym on Crystal's floor plan (20x18 plus one sky row), drawn like
    Violet Gym: Crystal's maze of walkways between flower boxes, as plank walkways over open sky.
    Coordinates are Crystal's: mat (2,17) (3,17), statues (1,15) (4,15), Whitney (8,3).
    """
    P_ = goldenrod_gym_PLAN
    walk = lambda x, y: P_[y][x] in '.D'
    for x, y in list(goldenrod_gym_TRAINERS.values()) + [goldenrod_gym_WHITNEY, goldenrod_gym_GUIDE]:
        assert walk(x, y), ('person on sky', x, y)
    m = violet_gym_build(P_)
    seen, allw = reach(m, (2, 16))
    assert {goldenrod_gym_WHITNEY, goldenrod_gym_GUIDE} | set(goldenrod_gym_TRAINERS.values()) <= seen
    out = write_layout_bins('GoldenrodCity_Gym', m, [tower_tiles_METATILE['GYM_SKY_PLAIN'] | SOLID] * 4)
    print('wrote', out, len(P_[0]), 'x', len(P_))
    assert allw == seen, ('walkway cut off', sorted(allw - seen))
    layouts_json_upsert([layout_entry('GoldenrodCity_Gym', 'LAYOUT_GOLDENROD_CITY_GYM', m, 'gTileset_Building', 'gTileset_PewterGym')])


def gen_goldenrod_game_corner(argv: Sequence[str] = ()) -> None:
    """Generate Goldenrod's Game Corner: Celadon's Game Corner without Team Rocket's poster
    (11,0-1) and the hideout stairwell (15-17,2), which become plain wall and floor.
    The purple counter in front of where the stairs were stays, without the stair rail on its top.
    """
    m = load('CeladonCity_GameCorner', 18)
    m[0][11], m[1][11] = m[0][10], m[1][10]          # poster -> wall
    for x in (15, 16, 17):
        m[2][x] = m[2][13]                           # stairs -> floor along the wall
    m[3][16] = m[3][17] = m[3][15]                   # the stair rail over the counter top -> plain top
    assert m[2][13] & 0x3FF == 0x292 and m[0][10] & 0x3FF == 0x281, 'Celadon Game Corner changed'
    out = write_layout_bins('GoldenrodCity_GameCorner', m, 'CeladonCity_GameCorner')
    print('wrote', out, len(m[0]), 'x', len(m))
    layouts_json_upsert([layout_entry('GoldenrodCity_GameCorner', 'LAYOUT_GOLDENROD_CITY_GAME_CORNER', m,
                                      'gTileset_Building', 'gTileset_GameCorner')])


# ---------------------------------------------------------------------------------------------
# gen_prof_elm_sprite

PEOPLE = os.path.join(ROOT, 'pokeTBD/graphics/object_events/pics/people')
PALDIR = os.path.join(ROOT, 'pokeTBD/graphics/object_events/palettes')
HEX = '0123456789ABCDEF'


def read_pal(name: str) -> list[int]:
    lines = open(os.path.join(PALDIR, name + '.pal')).read().split()
    vals = [int(v) for v in lines[3:]]
    return vals[:48]


def load_frames(name: str) -> tuple[list[list[list[int]]], list[int]]:
    from PIL import Image
    im = Image.open(os.path.join(PEOPLE, name + '.png'))
    n = im.size[0] // 16
    return [[[im.getpixel((f * 16 + x, y)) for x in range(16)] for y in range(32)] for f in range(n)], im.getpalette()[:48]


def put(frame: list[list[int]], row: int, text: str, col: int = 0) -> None:
    """Overwrite pixels; ' ' leaves the pixel alone, '.' is transparent."""
    for i, ch in enumerate(text):
        if ch == ' ':
            continue
        frame[row][col + i] = 0 if ch == '.' else HEX.index(ch)


# npc_white -> npc_pink index remap for everything not repainted by hand:
# tie (6) -> shirt blue (8); stray hair tones -> brown (4) / dark (A).
prof_elm_sprite_REMAP = {5: 3, 6: 8, 7: 10}

prof_elm_sprite_HEAD_FRONT = [  # rows 10..20 of the standing frame
    "........AA......",
    "......AA44A.....",
    "....AA4344AA....",
    "...F44334444F...",
    "..F4434444444F..",
    "..FA44211244AF..",
    "..FA42111124AF..",
    ".F242111111242F.",
    ".F342DD11DD243F.",
    "..F4DEFCCFED4F..",
    "...F3DD22DD3F...",
]
prof_elm_sprite_HEAD_BACK = [  # rows 10..22
    "......AA........",
    ".....A44AA......",
    "....AA4434AA....",
    "...F44443344F...",
    "..F4444434444F..",
    "..F4444444444F..",
    "..FA44444444AF..",
    ".F2A44444444A2F.",
    ".F3A44444444A3F.",
    "..FAA444444AAF..",
    "...FAAAAAAAAF...",
    "...FF433334FF...",
    "..FBDFFFFFFDBF..",
]
prof_elm_sprite_HEAD_SIDE = [  # rows 10..21
    ".......AA.......",
    "......A44AA.....",
    "....AA4344AA....",
    "...A44334444F...",
    "..A443444444F...",
    "..F2244444444F..",
    "..F1124444444F..",
    "..4111244444AF..",
    "..4DD1244444AF..",
    "..DEFDD4444AF...",
    "..4DD333423AF...",
    "...42233423F....",
]


def prof_elm_sprite_build() -> list[list[list[int]]]:
    sci, _ = load_frames('scientist')
    frames = [[[prof_elm_sprite_REMAP.get(p, p) for p in row] for row in fr] for fr in sci[:9]]

    # heads: standing frames, then walk frames one pixel lower
    for f, dy in ((0, 0), (3, 1), (4, 1)):
        for i, t in enumerate(prof_elm_sprite_HEAD_FRONT):
            put(frames[f], 10 + i + dy, t)
    for i, t in enumerate(prof_elm_sprite_HEAD_BACK):
        put(frames[1], 10 + i, t)
    for f in (5, 6):
        for i, t in enumerate(prof_elm_sprite_HEAD_BACK[:11]):
            put(frames[f], 11 + i, t)
    for f, dy in ((2, 0), (7, 1), (8, 1)):
        for i, t in enumerate(prof_elm_sprite_HEAD_SIDE):
            put(frames[f], 10 + i + dy, t)

    # back walk frames: neck row sits between the raised hands
    put(frames[5], 21, "4", 2)
    put(frames[6], 21, "4", 13)
    for f in (5, 6):
        put(frames[f], 22, "433334", 5)
        put(frames[f], 23, "FF", 7)

    # front bodies: open coat, blue shirt, dark trousers
    f = frames[0]
    put(f, 24, "9889", 6); put(f, 25, "9889", 6)
    put(f, 26, "AAAA", 6); put(f, 27, "AAAA", 6); put(f, 28, "AAAA", 6)
    f = frames[3]
    put(f, 25, "9889", 6); put(f, 26, "9889", 6)
    put(f, 27, "AAAA", 6); put(f, 28, "AAAA", 6); put(f, 29, "AAA", 6)
    f = frames[4]
    put(f, 25, "9889", 6); put(f, 26, "9889", 6)
    put(f, 27, "AAAA", 6); put(f, 28, "AAAA", 6); put(f, 29, "AAA", 7)

    # side bodies: trousers showing at the open front of the coat
    put(frames[2], 26, "A", 5); put(frames[2], 27, "A", 5)
    return frames


# ---- shared by the overworld sprite generators (Elm, the rivals, Falkner, Bugsy, Farfetch'd).
# Each generator keeps its own pixels, palette, close-up framing and extra previews.

def sprite_sheet(frames: list[list[list[int]]], pal: list[int]) -> Image.Image:
    """Frames (rows of colour indices, all one size) side by side as an indexed image."""
    from PIL import Image
    h, w = len(frames[0]), len(frames[0][0])
    im = Image.new('P', (w * len(frames), h), 0)
    im.putpalette(pal + [0] * (768 - len(pal)))
    for f, fr in enumerate(frames):
        for y in range(h):
            for x in range(w):
                im.putpixel((f * w + x, y), fr[y][x])
    return im


def export_sprite(frames: list[list[list[int]]], pal: list[int], out: str, title: str,
                  scale: int = 10) -> tuple[Image.Image, Image.Image]:
    """Write the game's sheet to OUT (4-bit indexed, index 0 transparent) and an enlarged RGB
    preview to renders/TITLE_sheet.png. Returns (indexed sheet, RGB sheet) for further previews."""
    from PIL import Image
    im = sprite_sheet(frames, pal)
    im.save(out, bits=4, transparency=0)
    os.makedirs(RENDERS, exist_ok=True)
    rgb = im.convert('RGB')
    rgb.resize((rgb.width * scale, rgb.height * scale), Image.NEAREST).save(os.path.join(RENDERS, title + '_sheet.png'))
    return im, rgb


def sprite_closeup(rgb: Image.Image, bg: tuple[int, ...], title: str, top: int, scale: int = 20) -> None:
    """renders/TITLE_closeup.png: the three standing poses (south, north, west) from row TOP down,
    on a 48x24 background of colour BG, enlarged SCALE times."""
    from PIL import Image
    close = Image.new('RGB', (48, 24), bg)
    for i in range(3):
        close.paste(rgb.crop((i * 16, top, i * 16 + 16, 32)), (i * 16, 0))
    close.resize((48 * scale, 24 * scale), Image.NEAREST).save(os.path.join(RENDERS, title + '_closeup.png'))


def print_frames(frames: list[list[list[int]]], first_row: int) -> None:
    """Print the frames side by side as hex from FIRST_ROW down ('.' = transparent)."""
    for y in range(first_row, len(frames[0])):
        print('  '.join(''.join('.' if p == 0 else HEX[p] for p in fr[y]) for fr in frames))


def indices_used(frames: list[list[list[int]]]) -> list[int]:
    return sorted({p for fr in frames for r in fr for p in r})


def gen_prof_elm_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the Professor Elm overworld sheet (9 frames, 16x32, npc_pink palette).

    A hand repaint of FireRed's scientist sheet: new hair, small round glasses,
    open lab coat over a blue shirt, dark trousers. Also writes preview renders.
    """
    from PIL import Image
    pal = read_pal('npc_pink')
    frames = prof_elm_sprite_build()
    out = os.path.join(PEOPLE, 'prof_elm.png')
    S = 10
    im, rgb = export_sprite(frames, pal, out, 'ProfElm', S)
    bg = tuple(pal[:3])

    cmp_ = Image.new('RGB', (160, 96), bg)
    cmp_.paste(rgb, (0, 0))
    for i, n in enumerate(('prof_oak', 'scientist')):
        cmp_.paste(Image.open(os.path.join(PEOPLE, n + '.png')).convert('RGB'), (0, 32 * (i + 1)))
    cmp_.resize((160 * S, 96 * S), Image.NEAREST).save(os.path.join(RENDERS, 'ProfElm_compare.png'))

    # close-up of the three standing poses at 20x
    sprite_closeup(rgb, bg, 'ProfElm', top=9)

    print('wrote', out, im.size, 'indices used', indices_used(frames))
    print_frames(frames, 9)


# ---------------------------------------------------------------------------------------------
# gen_rival_sprites

rival_sprites_PAL = 'npc_blue'


def copy_head(src: list[list[list[int]]], new: list[list[list[int]]], stand: int, walk: int, rows: Iterable[int]) -> None:
    """Copy repainted head rows from a standing frame to a walk frame (one
    pixel lower) wherever the two source frames had the same pixel."""
    for y in rows:
        for x in range(16):
            if src[stand][y][x] == src[walk][y + 1][x]:
                new[walk][y + 1][x] = new[stand][y][x]


def flip_rows(new: list[list[list[int]]], a: int, b: int, rows: Iterable[int]) -> None:
    for y in rows:
        new[b][y] = new[a][y][::-1]


# --------------------------------------------------------------------- GOLD
GOLD = {
    0: (12, [
        "......FFFF......",
        "....FFAAAAFF....",
        "...FAA9AAAFFF...",
        "..FAA9AAAAFFFF..",
        "..FAAAAAFFFFFF..",
        "..F555FF55555F..",
        ".F3F66FFFF66F3F.",
        ".F3AFFFFFFFFA3F.",
        "..FAF22FF22FAF..",
        "..FF32F22F23FF..",
        "...4334224334...",
        "..DCF433334FCD..",
        ".DCBCDFFFFDCBCD.",
        ".433DCCCCCCD334.",
        "..4FFCEEEECFF4..",
        "...766CCCC667...",
        "...F766FF667F...",
    ]),
    1: (12, [
        "......FFFF......",
        "....FFAAAAFF....",
        "...FAA9AAAFFF...",
        "..FAA555555FFF..",
        "..FA55555555FF..",
        "..F6655555566F..",
        "..FF66666666FF..",
        ".F2FF777777FF2F.",
        ".F3F75555557F3F.",
        "..4FF777777FF4..",
        "...FFAFFFFAFF...",
        "..DCFFAFFAFFCD..",
        ".DCBCF8888FCBCD.",
        ".432DF9889FD234.",
        "..4FFA9999AFF4..",
        "...766CAAC667...",
        "...F766FF667F...",
    ]),
    2: (12, [
        "......FFFFF.....",
        "....FFAAAAAFF...",
        "...FAA9AAF5567..",
        "..FA9AAAFF55677.",
        "..FAAAAFFF556757",
        "..F5555556667657",
        ".FAF6666666755F.",
        ".FAFFFAFFFFFFF..",
        "..F3333FAFFAFF..",
        "..422F23A33FAF..",
        "...42423F33FF...",
        "....43333AFF....",
        "....DCCFFC9A....",
        "....DCDBCF89A...",
        "....DED22F99A...",
        ".....FF33FFA....",
        ".....764467.....",
    ]),
    3: (25, [
        ".FFCDCFFFFCBCD..",
        "...DCCCBCCDBCD..",
        "...FFCEEEE4334..",
        "...767CCCCF44...",
        "....F667FF......",
    ]),
    5: (25, [
        "..FCDCF88FCDCD..",
        "...DFC9889CF334.",
        "...FDA9999AF334.",
        "...F67CAAC77FF..",
        "....666777FF....",
    ]),
    7: (25, [
        "....FCBCFC9A....",
        "...F22BCDF9A....",
        "...F3333FF767...",
        "....F47766667...",
    ]),
    8: (25, [
        "....DCBCCDF9A...",
        "....DCEF3229A...",
        "....DDCF3337....",
        "...F3767F44F....",
    ]),
}


def build_gold() -> list[list[list[int]]]:
    src, _ = load_frames('youngster')
    src = src[:9]
    new = [[row[:] for row in fr] for fr in src]
    for f, (y0, rows) in GOLD.items():
        for i, t in enumerate(rows):
            put(new[f], y0 + i, t)
    for stand, walks in ((0, (3, 4)), (1, (5, 6)), (2, (7, 8))):
        for w in walks:
            copy_head(src, new, stand, w, range(12, 24))
    flip_rows(new, 3, 4, range(25, 32))
    flip_rows(new, 5, 6, range(25, 32))
    return new


# ------------------------------------------------------------------- SILVER
# Rival sheet uses npc_green; remap its body colours onto npc_blue.
SILVER_REMAP = {5: 3, 6: 3, 7: 10, 12: 9, 13: 10}

SILVER_FRONT = [  # rows 11..24 of the standing frame
    "......DDDD......",
    "....DDCBBCDD....",
    "...DCBBBBCCCD...",
    "..DCBBBCCCCCCD..",
    "..DCBBCCCCCBCD..",
    "..DCBCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCDDCCCCD..",
    "..DCCCD22DCCCD..",
    "..DCCD2222DCCD..",
    "..DC21F11F12CD..",
    "  DC32D22D23CD  ",
    "  DCD433334DCD  ",
    "  DCDFFCCFFDCD  ",
]
SILVER_BACK = [  # rows 11..24
    "......DDDD......",
    "....DDCBBCDD....",
    "...DCCBBBBCCD...",
    "..DCCCCBBBBCCD..",
    "..DCBCCCCCBBCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCDCCCCCCDCD..",
    "..DCDCCDCCBDCD..",
    "..DCDCCDCDBDCD..",
    "  DBDCCDCDCDCD  ",
    "  DBDCCDCDCDCD  ",
    "  DDCDCDDCDCDD  ",
]
SILVER_SIDE = [  # rows 11..25
    "......DDDD......",
    "....DDCBBCDD....",
    "...DCBBBCCCCD...",
    "..DCBBBCCCCCCD..",
    "..DCBBCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCCCCCCCCCCD..",
    "..DCDCCCCCCCCD..",
    "..DC2DCCCCCBCD..",
    "..412C2DCCCBCD..",
    "..411F1DCDCCCD..",
    "...42D2DCDCCCD..",
    "....4333DCDCCD..",
    "       DCDCDD   ",
    "        DDD     ",
]


def build_silver() -> list[list[list[int]]]:
    src, _ = load_frames('blue')
    new = [[[SILVER_REMAP.get(p, p) for p in row] for row in fr] for fr in src]

    def head(f: int, rows: list[str], dy: int) -> None:
        # clear the old (taller, spikier) head first
        for y in range(9, 22 + dy):
            new[f][y] = [0] * 16
        for i, t in enumerate(rows):
            put(new[f], 11 + i + dy, t)

    head(0, SILVER_FRONT, 0)
    head(1, SILVER_BACK, 0)
    head(2, SILVER_SIDE, 0)
    for f in (3, 4):
        head(f, SILVER_FRONT, 1)
    for f in (5, 6):
        head(f, SILVER_BACK, 1)
    for f in (7, 8):
        head(f, SILVER_SIDE, 1)
    for f, y, x, t in SILVER_BODY:
        put(new[f], y, t, x)
    return new


# (frame, row, col, pixels): jacket zip, and the hands the long hair would hide
SILVER_BODY = [
    (0, 25, 7, "CC"), (0, 25, 14, "4"), (0, 26, 13, "F"),
    (0, 24, 1, "A"), (0, 24, 14, "A"), (1, 24, 1, "A"), (1, 24, 14, "A"),
    (3, 26, 7, "CC"), (4, 26, 7, "CC"),
    (5, 23, 0, "43"), (5, 24, 0, "43"), (6, 23, 14, "34"), (6, 24, 14, "34"),
]


def gen_rival_sprites(argv: Sequence[str] = ()) -> None:
    """Generate the GOLD and SILVER overworld sheets (9 frames, 16x32, npc_blue palette).

    GOLD is a hand repaint of FireRed's youngster sheet; SILVER of the rival (Blue)
    sheet with a new head. Also writes preview renders. Sibling of
    gen_prof_elm_sprite.py, whose helpers it reuses.
    """
    from PIL import Image
    pal = read_pal(rival_sprites_PAL)
    bg = tuple(pal[:3])
    stands = []
    for name, title, builder in (('gold', 'Gold', build_gold), ('silver', 'Silver', build_silver)):
        frames = builder()
        im, rgb = export_sprite(frames, pal, os.path.join(PEOPLE, name + '.png'), title)
        sprite_closeup(rgb, bg, title, top=8)
        stands.append(rgb.crop((0, 0, 48, 32)))
        print(name, im.size, 'indices', indices_used(frames))
        print_frames(frames, 9)

    # Gold, Silver, RED and Elm standing poses (south, north, west) side by side
    for n in ('red_normal', 'prof_elm'):
        px = Image.open(os.path.join(PEOPLE, n + '.png'))
        t = px.getpixel((0, 0))
        mask = Image.frombytes('L', px.size, px.tobytes()).point(lambda p: 0 if p == t else 255)
        tile = Image.new('RGB', px.size, bg)
        tile.paste(px.convert('RGB'), (0, 0), mask)
        stands.append(tile.crop((0, 0, 48, 32)))
    cmp_ = Image.new('RGB', (52 * len(stands), 32), bg)
    for i, s in enumerate(stands):
        cmp_.paste(s, (52 * i + 2, 0))
    cmp_ = cmp_.crop((0, 8, cmp_.width, 32))
    cmp_.resize((cmp_.width * 8, cmp_.height * 8), Image.NEAREST).save(os.path.join(RENDERS, 'Rivals_compare.png'))


# ---------------------------------------------------------------------------------------------
# gen_falkner_sprite

falkner_sprite_PAL = 'npc_pink'
# npc_white -> npc_pink for anything not repainted by hand
falkner_sprite_REMAP = {5: 9, 6: 9, 7: 10, 11: 8, 12: 9, 14: 8}

falkner_sprite_HEAD_FRONT = [  # rows 11..22 of the standing frame
    "......AAAA......",
    "....AA9999AA....",
    "...A99889999A...",
    "..F9988999999F..",
    "..A9899999999A..",
    "..F9999999999F..",
    ".F399999999993F.",
    ".F2999999A2292F.",
    "..F99999A1229F..",
    "..F9999A1F123F..",
    "...F9A322233F...",
    "..D8943333498D..",
]
falkner_sprite_HEAD_BACK = [
    "......AAAA......",
    "....AA9999AA....",
    "...A99998899A...",
    "..F9999998899F..",
    "..A9999999989A..",
    "..F9999999999F..",
    ".F399999999993F.",
    ".F2A99999999A2F.",
    "..FA99999999AF..",
    "..FAA999999AAF..",
    "...FAAAAAAAAF...",
    "..D89AAAAAA98D..",
]
falkner_sprite_HEAD_SIDE = [
    "......AAAA......",
    "....AA9999AA....",
    "...A98899999A...",
    "..A9889999999F..",
    "..A9999999999F..",
    "..F9999999999F..",
    ".F99999999999F..",
    ".F9A9999999AAF..",
    ".F9A22A9999AF...",
    ".F9A1F22923AF...",
    "...42222339F....",
    "....433334F.....",
]

# body rows: frame -> (first row, rows)
BODY = {
    0: (23, [
        "..D8989EE9898D..",
        ".D8E9889E889E8D.",
        ".43349889894334.",
        "..FFADDAADDAFF..",
        "...FAADAADAAF...",
        "...FADAFFADAF...",
    ]),
    1: (23, [
        ".D988899998889D.",
        ".D8D8E8888E8D8D.",
        ".43D88888888D34.",
        "..FFADDAADDAFF..",
        "...FAADAADAAF...",
        "...FADAFFADAF...",
    ]),
    2: (23, [
        "....D89998D.....",
        "....D8E88D8D....",
        "....D8988D9D....",
        "....FA433AAF....",
        "....FAD44AF.....",
        ".....FADAAF.....",
        ".....F333F......",
    ]),
    3: (23, [
        "4388943333498D..",
        ".DD8989EE9988D..",
        "...98889E8988D..",
        "...D9889894224..",
        "...FADAADA4334..",
        "...FAFFFFFF44...",
        "....ADDAFF......",
    ]),
    4: (23, [
        "..D8943333498834",
        "..D8899EE9898DD.",
        "..D88989E8889...",
        "..4224988989D...",
        "..4334ADAADAF...",
        "...44FFFFFFAF...",
        "......FFADDA....",
    ]),
    5: (23, [
        ".4389AAAAAA98D..",
        "..F8889999888D..",
        "...D8E8888E8D8D.",
        "...FADDAADDAF34.",
        "...FFADAADAAF34.",
        "...FADFFFFAFFF..",
        "....ADDAAFF.....",
    ]),
    7: (24, [
        "....D89998D.....",
        "....D8E88D8D....",
        "....42298D9D....",
        "....433ADFFA....",
        "....FF4FADA3F...",
    ]),
    8: (24, [
        "....D89998D.....",
        "....D8E88D9D....",
        "....F898422D....",
        "....FFAD433FF...",
        "...F3ADA4FFFF...",
    ]),
}


def falkner_sprite_build() -> list[list[list[int]]]:
    src, _ = load_frames('black_belt')
    src = src[:9]
    new = [[[falkner_sprite_REMAP.get(p, p) for p in row] for row in fr] for fr in src]

    def head(f: int, rows: list[str], dy: int) -> None:
        # keep the raised hands of the walk frames, which sit beside the head
        keep = [(y, x, new[f][y][x]) for y in (21, 22) for x in (0, 1, 2, 13, 14, 15)
                if dy and f in (3, 4, 5, 6) and src[f][y][x] != 0]
        for y in range(9, 22 + dy):
            new[f][y] = [0] * 16
        for i, t in enumerate(rows):
            put(new[f], 11 + i + dy, t)
        for y, x, p in keep:
            new[f][y][x] = p

    for f, rows, dy in ((0, falkner_sprite_HEAD_FRONT, 0), (3, falkner_sprite_HEAD_FRONT, 1), (4, falkner_sprite_HEAD_FRONT, 1),
                        (1, falkner_sprite_HEAD_BACK, 0), (5, falkner_sprite_HEAD_BACK, 1), (6, falkner_sprite_HEAD_BACK, 1),
                        (2, falkner_sprite_HEAD_SIDE, 0), (7, falkner_sprite_HEAD_SIDE, 1), (8, falkner_sprite_HEAD_SIDE, 1)):
        head(f, rows, dy)
    for f, (y0, rows) in BODY.items():
        for i, t in enumerate(rows):
            put(new[f], y0 + i, t)
    # frame 6 is frame 5 mirrored below the head
    keep = []
    for y in range(23, 32):
        new[6][y] = new[5][y][::-1]
    for y, x, p in keep:
        new[6][y][x] = p
    return new


def gen_falkner_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the FALKNER overworld sheet (9 frames, 16x32, npc_pink palette).

    A hand repaint of FireRed's black belt sheet (gi body, wide trousers) with a
    new head: blue hair swept over one eye, light blue kimono top, dark hakama.
    Sibling of gen_prof_elm_sprite.py, whose helpers it reuses.
    """
    pal = read_pal(falkner_sprite_PAL)
    frames = falkner_sprite_build()
    out = os.path.join(PEOPLE, 'falkner.png')
    im, rgb = export_sprite(frames, pal, out, 'Falkner')
    sprite_closeup(rgb, tuple(pal[:3]), 'Falkner', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 9)


# ---------------------------------------------------------------------------------------------
# gen_bugsy_sprite

bugsy_sprite_PAL = 'npc_green'
# body rows only: shirt pinks -> greens, green shorts -> khaki
BODY_REMAP = {12: 9, 11: 8, 13: 10, 9: 6, 10: 7, 6: 9}

bugsy_sprite_HEAD_FRONT = [  # rows 12..23 of the standing frame
    "......DDDD......",
    "....DDBBBBDD....",
    "...DBBEEBBBBD...",
    "..DBBEBBBBBBBD..",
    "..DBBBBBBBBBBD..",
    "..DBBBBBBBBBBD..",
    ".DBBBBBBBBBBBCD.",
    ".DBBBCBBCBBCBCD.",
    ".DBB2C2222C2BCD.",
    ".DBC21F11F12CCD.",
    ".DCC33422433CCD.",
    "..DDF433334FDD..",
]
bugsy_sprite_HEAD_BACK = [
    "......DDDD......",
    "....DDBBBBDD....",
    "...DBBBBEEBBD...",
    "..DBBBBBBBEBBD..",
    "..DBBBBBBBBBBD..",
    "..DBBBBBBBBBBD..",
    ".DBBBBBBBBBBBCD.",
    ".DBBBBBBBBBBCCD.",
    ".DBBCBBBBBBCBCD.",
    ".DBCCBBCBBBCCCD.",
    ".DCCCBCCBCBCCCD.",
    "..DDDCCCCCCDDD..",
]
bugsy_sprite_HEAD_SIDE = [
    "......DDDD......",
    "....DDBBBBDD....",
    "...DBEEBBBBBD...",
    "..DBEBBBBBBBBD..",
    "..DBBBBBBBBBBD..",
    "..DBBBBBBBBBBD..",
    "..DBBBBBBBBBBCD.",
    "..DBCBBBBBBBBCD.",
    "..DC2CBBBBBCCCD.",
    "..412F2CBBBCCCD.",
    "...42423CBBCCCD.",
    "....43333CDDDD..",
]
# (frame, row, col, pixels): raised hands in the back walk frames
STAMPS = [
    (5, 23, 0, "43"), (5, 24, 0, "43"), (6, 23, 14, "34"), (6, 24, 14, "34"),
]


def bugsy_sprite_build() -> list[list[list[int]]]:
    src, _ = load_frames('bug_catcher')
    src = src[:9]
    new = [[row[:] for row in fr] for fr in src]
    for f, rows, dy in ((0, bugsy_sprite_HEAD_FRONT, 0), (3, bugsy_sprite_HEAD_FRONT, 1), (4, bugsy_sprite_HEAD_FRONT, 1),
                        (1, bugsy_sprite_HEAD_BACK, 0), (5, bugsy_sprite_HEAD_BACK, 1), (6, bugsy_sprite_HEAD_BACK, 1),
                        (2, bugsy_sprite_HEAD_SIDE, 0), (7, bugsy_sprite_HEAD_SIDE, 1), (8, bugsy_sprite_HEAD_SIDE, 1)):
        fr = new[f]
        for y in range(24 + dy, 32):
            fr[y] = [BODY_REMAP.get(p, p) for p in fr[y]]
        # the front walk frames raise a hand beside the head; keep it
        keep = [(y, x, fr[y][x]) for y in (23, 24) for x in (0, 1, 14, 15)
                if f in (3, 4) and fr[y][x] != 0]
        for y in range(9, 24 + dy):
            fr[y] = [0] * 16
        for i, t in enumerate(rows):
            put(fr, 12 + i + dy, t)
        for y, x, p in keep:
            fr[y][x] = p
    for f, y, x, t in STAMPS:
        put(new[f], y, t, x)
    return new


def gen_bugsy_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the BUGSY overworld sheet (9 frames, 16x32, npc_green palette).

    A hand repaint of FireRed's bug catcher sheet: the straw hat is replaced by a
    new head with a short orchid-purple bob, the shirt becomes a green top and the
    shorts khaki. Sibling of gen_prof_elm_sprite.py, whose helpers it reuses.
    """
    pal = read_pal(bugsy_sprite_PAL)
    frames = bugsy_sprite_build()
    out = os.path.join(PEOPLE, 'bugsy.png')
    im, rgb = export_sprite(frames, pal, out, 'Bugsy')
    sprite_closeup(rgb, tuple(pal[:3]), 'Bugsy', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 11)


# ---------------------------------------------------------------------------------------------
# gen_farfetchd_sprite

farfetchd_sprite_OUT = os.path.join(os.path.dirname(RENDERS), 'pokeTBD/graphics/object_events/pics/pokemon/farfetchd.png')
FRAMES = [
    [  # facing down
        "................",
        "................",
        "............8...",
        "...........898..",
        "......FFFF.F9F..",
        ".....F3333FF9F..",
        "....F311113F9F..",
        "....F1F11F1F9F..",
        "....F315513F9F..",
        "...F43355334E4F.",
        "..F433333334E4F.",
        "..F443333344EF..",
        "...F44333444F...",
        "....FF444FFF....",
        ".....F5F.F5F....",
        "................",
    ],
    [  # facing up
        "................",
        "................",
        "...8............",
        "..898...........",
        "..F9F.FFFF......",
        "..F9FF3333F.....",
        "..F9F333333F....",
        "..F9F333333F....",
        "..F9F333333F....",
        ".F4E43333334F...",
        ".F4E433333334F..",
        "..FE44333334F...",
        "...F44344344F...",
        "....FF444FFF....",
        ".....F5F.F5F....",
        "................",
    ],
    [  # facing left
        "................",
        "................",
        "..........8.....",
        ".........898....",
        "....FFFF.F9F....",
        "...F3333FF9F....",
        "..F311133F9F....",
        "..F1F1133F9F....",
        "F55F11333F9F....",
        ".FFF4333334E4F..",
        "...F43333334E4F.",
        "...F443333344EF.",
        "....F44433344F..",
        ".....FF4444FF...",
        "......F5FF5F....",
        "................",
    ],
]


def gen_farfetchd_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the FARFETCH'D overworld sheet (3 frames: down, up, left; 16x16, npc_green palette),
    the size and layout of FireRed's Pidgey sheet. Drawn here: a brown duck with a cream face and a
    yellow beak, holding a green leek with a white stalk (npc_green: 1-4 creams and browns, 5-6
    yellows, 8-9 greens, E white, F black outline).
    graphics/object_events/pics/pokemon/farfetchd.png  (OBJ_EVENT_GFX_FARFETCHD)
    """
    pal = read_pal('npc_green')
    for f, rows in enumerate(FRAMES):
        assert len(rows) == 16 and all(len(r) == 16 for r in rows), f
    frames = [[[0 if ch == '.' else HEX.index(ch) for ch in r] for r in rows] for rows in FRAMES]
    im, _ = export_sprite(frames, pal, farfetchd_sprite_OUT, 'Farfetchd', scale=12)
    print('wrote', farfetchd_sprite_OUT, im.size)


# ---------------------------------------------------------------------------------------------
# gen_whitney_sprite

whitney_sprite_PAL = 'npc_pink'
# woman_1 is drawn in npc_green; these remap its indices into npc_pink (5-7 pinks, 8-A blues,
# B-D greys, E white). Head: olive hair -> pink, green hair ties and plum outline -> dark pink.
whitney_sprite_HEAD_REMAP = {7: 6, 6: 5, 10: 7, 9: 7, 13: 7}
# top half of the dress -> white top with grey shading; hair hanging behind the neck stays hair
whitney_sprite_TOP_REMAP = {11: 14, 12: 11, 13: 12, 7: 6}
# bottom half -> blue denim skirt; green shoes -> dark pink
whitney_sprite_SKIRT_REMAP = {11: 9, 12: 9, 13: 10, 9: 7, 10: 7}
# first body row (collar) and first skirt row of each frame: standing frames vs walk frames
whitney_sprite_ROWS = {f: (24, 27) if f in (0, 1, 2) else (25, 28) for f in range(9)}


def whitney_sprite_build() -> list[list[list[int]]]:
    src, _ = load_frames('woman_1')
    new = []
    for f, fr in enumerate(src[:9]):
        body, skirt = whitney_sprite_ROWS[f]
        rows = []
        for y, row in enumerate(fr):
            remap = (whitney_sprite_HEAD_REMAP if y < body else
                     whitney_sprite_TOP_REMAP if y < skirt else whitney_sprite_SKIRT_REMAP)
            rows.append([remap.get(p, p) for p in row])
        new.append(rows)
    return new


def gen_whitney_sprite(argv: Sequence[str] = ()) -> None:
    """Generate the WHITNEY overworld sheet (9 frames, 16x32, npc_pink palette).

    A repaint of FireRed's woman_1 sheet (hair in two bunches at the sides): the hair
    becomes bright pink, the dress a white top over a blue denim skirt, the shoes dark
    pink. Sibling of gen_prof_elm_sprite.py, whose helpers it reuses.
    graphics/object_events/pics/people/whitney.png  (OBJ_EVENT_GFX_WHITNEY)
    """
    pal = read_pal(whitney_sprite_PAL)
    frames = whitney_sprite_build()
    out = os.path.join(PEOPLE, 'whitney.png')
    im, rgb = export_sprite(frames, pal, out, 'Whitney')
    sprite_closeup(rgb, tuple(pal[:3]), 'Whitney', top=8)
    print('wrote', out, im.size, 'indices', indices_used(frames))
    print_frames(frames, 12)


# ---------------------------------------------------------------------------------------------
# gen_unown_puzzle_art

unown_puzzle_art_OUT = os.path.join(ROOT, 'pokeTBD/graphics/unown_puzzle')
N, SS = 96, 4

PALETTE = [
    (255, 0, 255),    # 0 backdrop / transparent (unused by the art)
    (48, 34, 28),     # 1 deepest shadow
    (82, 60, 46),     # 2 recess dark
    (108, 82, 60),    # 3 recess
    (132, 102, 74),   # 4 recess light
    (160, 128, 92),   # 5 stone shade
    (190, 158, 114),  # 6 stone
    (214, 186, 140),  # 7 stone light
    (238, 218, 176),  # 8 highlight
] + [(0, 0, 0)] * 7


class Canvas:
    def __init__(self) -> None:
        from PIL import Image, ImageDraw
        self.im = Image.new('L', (N * SS, N * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts: Iterable[tuple[float, float]], v: int = 255) -> None:
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=v)

    def ell(self, cx: float, cy: float, rx: float, ry: float, rot: float = 0, v: int = 255) -> None:
        a = math.radians(rot)
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            x, y = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        self.poly(pts, v)

    def line(self, pts: Iterable[tuple[float, float]], w: float = 1.0, v: int = 255) -> None:
        """Polyline with round joints; w in output pixels."""
        r = w * SS / 2
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=v, width=max(1, int(round(w * SS))))
        for x, y in p:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=v)

    def petal(self, x: float, y: float, ang: float, length: float, width: float, v: int = 255) -> None:
        """Feather shape from (x, y) pointing along ang (degrees, 0 = right)."""
        a = math.radians(ang)
        cx, cy = x + math.cos(a) * length / 2, y + math.sin(a) * length / 2
        self.ell(cx, cy, length / 2, width / 2, ang, v)

    def arc(self, cx: float, cy: float, r: float, a0: float, a1: float, w: float = 1.0, v: int = 255,
            ry: float | None = None) -> None:
        ry = r if ry is None else ry
        n = max(8, int(abs(a1 - a0) / 6))
        self.line([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                    cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w, v)

    def frame(self) -> None:
        # thin raised border all round with a carved groove inside it
        d, s = self.d, SS
        e = N * s
        d.rectangle((0, 0, e, 4 * s - 1), fill=255); d.rectangle((0, e - 4 * s, e, e), fill=255)
        d.rectangle((0, 0, 4 * s - 1, e), fill=255); d.rectangle((e - 4 * s, 0, e, e), fill=255)
        g0, g1 = int(1.5 * s), int(2.5 * s)
        for k in range(g0, g1):
            d.rectangle((k, k, e - 1 - k, e - 1 - k), outline=0)

    def mask(self) -> list[list[bool]]:
        from PIL import Image
        small = self.im.resize((N, N), Image.BOX)
        return [[small.getpixel((x, y)) >= 128 for x in range(N)] for y in range(N)]


def shade(m: list[list[bool]], seed: str) -> list[list[int]]:
    rnd = random.Random(seed)
    g = lambda x, y: m[min(max(y, 0), N - 1)][min(max(x, 0), N - 1)]
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            up, left, down, right = g(x, y - 1), g(x - 1, y), g(x, y + 1), g(x + 1, y)
            n = rnd.random()
            if m[y][x]:
                lit = (not up) + (not left)
                dark = (not down) + (not right)
                if lit and not dark:
                    c = 8
                elif dark and not lit:
                    c = 5
                elif lit and dark:
                    c = 7
                else:
                    c = 7 if n < 0.10 else 5 if n > 0.93 else 6
            else:
                shadow = up + left + g(x - 1, y - 1)
                far = down + right
                if shadow >= 2:
                    c = 1
                elif shadow == 1:
                    c = 2
                elif far:
                    c = 4
                else:
                    c = 2 if n < 0.12 else 4 if n > 0.92 else 3
            out[y][x] = c
    return out


# ------------------------------------------------------------------ pictures
def kabuto() -> list[list[bool]]:
    c = Canvas()
    # shell seen from above: a thick rim around a hollow
    c.ell(48, 49, 42, 41)
    c.ell(48, 51, 33, 31, v=0)
    # notch and mouth parts at the bottom of the shell
    c.poly([(40, 96), (44, 80), (52, 80), (56, 96)], v=0)
    c.ell(48, 83, 5, 3)
    # ridges carved across the rim
    for a in range(200, 345, 24):
        r = math.radians(a)
        c.line([(48 + 34 * math.cos(r), 51 + 32 * math.sin(r)), (48 + 41 * math.cos(r), 49 + 40 * math.sin(r))], 1.2, 0)
    for a in (20, 50, 130, 160):
        r = math.radians(a)
        c.line([(48 + 34 * math.cos(r), 51 + 32 * math.sin(r)), (48 + 41 * math.cos(r), 49 + 40 * math.sin(r))], 1.2, 0)
    # eyes
    for x in (33, 63):
        c.ell(x, 35, 7, 7)
        c.ell(x, 35, 2.4, 2.4, v=0)
    # legs: two pairs of curved claws
    for sx in (-1, 1):
        c.ell(48 + sx * 17, 54, 11, 5.5, sx * 20)
        c.ell(48 + sx * 15, 70, 11, 5.5, -sx * 25)
        c.line([(48 + sx * 9, 52), (48 + sx * 24, 57)], 1.0, 0)
        c.line([(48 + sx * 8, 72), (48 + sx * 22, 67)], 1.0, 0)
    # spine between the legs
    c.line([(48, 44), (48, 76)], 2.2)
    for y in (50, 58, 66):
        c.line([(46, y), (50, y)], 1.0, 0)
    # corner studs so the corner pieces differ
    for x, y, r in ((10, 10, 3), (86, 10, 3), (9, 87, 2.5), (87, 87, 2.5)):
        c.ell(x, y, r, r)
    c.line([(14, 6), (6, 14)], 1.0); c.line([(82, 6), (90, 14)], 1.0)
    c.frame()
    return c.mask()


def omanyte() -> list[list[bool]]:
    c = Canvas()
    # water: wavy bands behind everything
    for i, y0 in enumerate((9, 21, 33, 60, 74, 87)):
        pts = [(x, y0 + 2.2 * math.sin((x + i * 7) / 5.0)) for x in range(0, 97, 2)]
        c.line(pts, 3.0)
    # tentacles reaching down and to the left
    for pts in ([(30, 62), (20, 70), (12, 68), (7, 74)],
                [(32, 66), (24, 78), (14, 80), (9, 88)],
                [(36, 68), (32, 80), (36, 88), (30, 92)],
                [(42, 70), (44, 80), (52, 84), (50, 91)],
                [(48, 68), (56, 76), (66, 78), (70, 86)]):
        c.line(pts, 6.5, 0)
        c.line(pts, 4.0)
    # shell
    c.ell(56, 42, 35, 33, v=0)
    c.ell(56, 42, 33, 31)
    # spiral groove
    pts = []
    for i in range(0, 200):
        t = i / 199 * 4.6 * math.pi
        r = 2 + 27 * (t / (4.6 * math.pi)) ** 0.85
        pts.append((60 + r * math.cos(t + 2.2), 46 + r * 0.94 * math.sin(t + 2.2)))
    c.line(pts, 1.4, 0)
    # chamber lines from the spiral out to the rim
    for a in range(-150, 75, 28):
        r = math.radians(a)
        c.line([(60 + 16 * math.cos(r), 46 + 15 * math.sin(r)), (56 + 33 * math.cos(r), 42 + 31 * math.sin(r))], 1.2, 0)
    # head and eye poking out at the lower left
    c.ell(26, 58, 13, 12, v=0)
    c.ell(26, 58, 11, 10)
    c.ell(23, 57, 5, 5, v=0)
    c.ell(23, 57, 2.6, 2.6)
    c.frame()
    return c.mask()


def aerodactyl() -> list[list[bool]]:
    c = Canvas()
    # wing: membrane fanning up and to the right from the shoulder
    wing = [(50, 42), (58, 22), (66, 8), (90, 7), (89, 26), (84, 34), (86, 46), (78, 44), (74, 54), (66, 50), (60, 58)]
    c.poly(wing)
    for tip in ((90, 8), (86, 44), (74, 52)):
        c.line([(60, 24), tip], 1.3, 0)
    c.line([(52, 40), (60, 22), (67, 9)], 1.3, 0)
    # tail: sweeps right, under the body and back up on the left to a barb
    tail = [(56, 66), (70, 64), (81, 67), (85, 75), (79, 83), (58, 85), (36, 85), (19, 80), (11, 70)]
    c.line(tail, 6.5)
    c.poly([(11, 56), (3, 70), (20, 71)])
    # body and neck
    c.ell(51, 57, 11, 15, 12)
    c.line([(46, 46), (40, 34), (36, 26)], 9)
    # legs
    c.line([(46, 68), (38, 74), (34, 80)], 4.5)
    c.line([(34, 80), (28, 80)], 2.5); c.line([(34, 80), (33, 85)], 2.5)
    c.line([(57, 70), (60, 78), (66, 80)], 4.5)
    # small far wing / arm with claws on the left
    c.line([(44, 44), (30, 46), (22, 42)], 4)
    c.line([(22, 42), (16, 40)], 2); c.line([(22, 42), (18, 47)], 2)
    # head: long skull, open jaws pointing left
    c.poly([(42, 30), (44, 16), (36, 8), (24, 7), (8, 14), (7, 19), (24, 21), (30, 24)])
    c.poly([(40, 30), (30, 27), (12, 30), (10, 35), (28, 37), (38, 36)])
    c.poly([(36, 8), (46, 5), (44, 14)])                      # crest
    for x in range(10, 26, 5):                                 # teeth
        c.poly([(x, 18.5), (x + 2, 25), (x + 4, 19.5)])
        c.poly([(x + 2, 31), (x + 4, 26), (x + 6, 31)])
    c.ell(30, 13.5, 3.2, 2.6, v=0)
    c.ell(30, 13.5, 1.2, 1.2)
    # body detail
    c.arc(50, 56, 7, 20, 150, 1.0, 0, ry=9)
    c.arc(50, 60, 7, 20, 150, 1.0, 0, ry=9)
    # wind streaks to fill the empty stone
    c.line([(8, 46), (14, 50)], 1.6); c.line([(8, 54), (5, 60)], 1.6)
    c.line([(66, 62), (72, 58)], 1.6); c.line([(88, 56), (91, 62)], 1.6)
    c.line([(44, 76), (52, 76)], 1.6); c.line([(68, 73), (74, 75)], 1.6)
    c.frame()
    return c.mask()


def ho_oh() -> list[list[bool]]:
    c = Canvas()
    # sun disc rays behind the head
    for a in range(-150, -20, 20):
        r = math.radians(a)
        c.line([(48 + 15 * math.cos(r), 30 + 15 * math.sin(r)), (48 + 24 * math.cos(r), 30 + 24 * math.sin(r))], 1.6)
    # wings: fans of feathers either side
    for sx in (-1, 1):
        for i, (ang, ln, w) in enumerate(((-78, 34, 9), (-55, 38, 9.5), (-32, 37, 10), (-9, 33, 10), (14, 33, 9.5), (37, 31, 9))):
            a = ang if sx == 1 else 180 - ang
            x, y = 48 + sx * 9, 50
            c.petal(x, y, a, ln + 2, w + 2.4, v=0)
            c.petal(x, y, a, ln, w)
            r = math.radians(a)
            c.line([(x + 10 * math.cos(r), y + 10 * math.sin(r)), (x + (ln - 5) * math.cos(r), y + (ln - 5) * math.sin(r))], 1.0, 0)
    # tail feathers
    for ang, ln in ((60, 30), (75, 34), (90, 36), (105, 34), (120, 30)):
        c.petal(48, 62, ang, ln + 2, 9.4, v=0)
        c.petal(48, 62, ang, ln, 7)
        r = math.radians(ang)
        c.ell(48 + (ln - 5) * math.cos(r), 62 + (ln - 5) * math.sin(r), 1.6, 1.6, v=0)
    # body
    c.ell(48, 54, 12, 18, v=0)
    c.ell(48, 54, 10, 16)
    for y in (52, 58, 64):
        c.arc(48, y, 6, 20, 160, 1.0, 0, ry=4)
    # legs
    for sx in (-1, 1):
        c.line([(48 + sx * 5, 68), (48 + sx * 7, 76)], 2.4)
        c.line([(48 + sx * 4, 77), (48 + sx * 10, 77)], 1.6)
    # head with crest and beak
    for ang in (-115, -90, -65):
        c.petal(48, 30, ang, 15, 6.4, v=0)
        c.petal(48, 30, ang, 14, 4.4)
    c.ell(48, 33, 9.5, 9.5, v=0)
    c.ell(48, 33, 8, 8)
    c.poly([(40, 33), (31, 37), (41, 39)], v=0)
    c.poly([(41, 34), (33, 37), (42, 38)])
    c.ell(50, 31, 2.4, 2.0, v=0)
    c.line([(44, 40), (52, 40)], 1.0, 0)
    # corner studs
    for x, y in ((9, 9), (87, 9), (9, 87), (87, 87)):
        c.ell(x, y, 2.6, 2.6)
    c.frame()
    return c.mask()


unown_puzzle_art_PICTURES = (('kabuto', kabuto), ('omanyte', omanyte), ('aerodactyl', aerodactyl), ('ho_oh', ho_oh))


def to_image(px: list[list[int]]) -> Image.Image:
    from PIL import Image
    im = Image.new('P', (N, N), 0)
    flat = [v for c in PALETTE for v in c]
    im.putpalette(flat + [0] * (768 - len(flat)))
    im.putdata([p for row in px for p in row])
    return im


def piece_report(name: str, m: list[list[bool]], px: list[list[int]]) -> int:
    """Per 24x24 piece: count of raised/recessed boundaries; low = featureless."""
    worst = None
    for py in range(4):
        row = []
        for qx in range(4):
            e = 0
            for y in range(py * 24 + 1, py * 24 + 23):
                for x in range(qx * 24 + 1, qx * 24 + 23):
                    e += (m[y][x] != m[y][x + 1]) + (m[y][x] != m[y + 1][x])
            row.append(e)
            worst = e if worst is None else min(worst, e)
        print('  ', name, 'piece row', py, row)
    return worst


def gen_unown_puzzle_art(argv: Sequence[str] = ()) -> None:
    """Generate the Ruins of Alph sliding-puzzle tablets (Kabuto, Omanyte,
    Aerodactyl, Ho-Oh): 96x96, 4bpp indexed, one shared palette.

    Each picture is drawn from geometric shapes into a raised/recessed mask at 4x
    and then shaded as a stone relief (lit from the top left). Nothing is traced
    from another game's graphics.
    """
    from PIL import Image
    os.makedirs(unown_puzzle_art_OUT, exist_ok=True)
    os.makedirs(RENDERS, exist_ok=True)
    with open(os.path.join(unown_puzzle_art_OUT, 'tablets.pal'), 'w', newline='') as f:
        f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in PALETTE))
    S = 5
    allim = Image.new('RGB', (4 * (N * S + 10) + 10, N * S + 20), (30, 30, 30))
    for i, (name, fn) in enumerate(unown_puzzle_art_PICTURES):
        m = fn()
        px = shade(m, name)
        im = to_image(px)
        im.save(os.path.join(unown_puzzle_art_OUT, name + '.png'), bits=4)
        print(name, 'colours used', sorted({p for r in px for p in r}), 'min piece detail', piece_report(name, m, px))
        rgb = im.convert('RGB')
        allim.paste(rgb.resize((N * S, N * S), Image.NEAREST), (10 + i * (N * S + 10), 10))
        if name == 'kabuto':
            P = 6
            pieces = Image.new('RGB', (4 * 24 * P + 5 * 12, 4 * 24 * P + 5 * 12), (30, 30, 30))
            for py in range(4):
                for qx in range(4):
                    t = rgb.crop((qx * 24, py * 24, qx * 24 + 24, py * 24 + 24)).resize((24 * P, 24 * P), Image.NEAREST)
                    pieces.paste(t, (12 + qx * (24 * P + 12), 12 + py * (24 * P + 12)))
            pieces.save(os.path.join(RENDERS, 'UnownPuzzle_pieces_kabuto.png'))
    allim.save(os.path.join(RENDERS, 'UnownPuzzle_all.png'))


# ---------------------------------------------------------------------------------------------
# gen_unown_puzzle_ui

GFX = os.path.join(ROOT, 'pokeTBD/graphics/unown_puzzle')
unown_puzzle_ui_PICTURES = ('kabuto', 'omanyte', 'aerodactyl', 'ho_oh')

unown_puzzle_ui_PAL = [
    (24, 24, 32),     # 0  backdrop (transparent on the cursor sprite)
    (248, 248, 248),  # 1  white: plate fill
    (88, 88, 96),     # 2  text
    (208, 208, 200),  # 3  text shadow
    (56, 64, 72),     # 4  wall mortar
    (80, 88, 96),     # 5  wall brick
    (104, 112, 120),  # 6  wall brick highlight
    (144, 152, 160),  # 7  frame light
    (32, 32, 40),     # 8  outline
    (120, 104, 80),   # 9  ring slot stone
    (160, 144, 112),  # 10 ring slot highlight
    (88, 72, 56),     # 11 ring slot shadow
    (24, 16, 16),     # 12 picture slot, deepest
    (56, 40, 32),     # 13 picture slot
    (248, 208, 80),   # 14 cursor gold
    (176, 112, 32),   # 15 cursor gold shadow
]

# Tile indices (keep in step with src/unown_puzzle.c)
T_BLANK = 0
T_WALL = 1          # 4 tiles, 2x2 repeat: index = T_WALL + (y & 1) * 2 + (x & 1)
T_FRAME = 5         # 8 tiles: TL, T, TR, L, R, BL, B, BR
T_RING = 13         # 9 tiles, 3x3 square
T_VOID = 22         # 9 tiles, 3x3 square
T_PLATE = 31        # 9 tiles: TL, T, TR, L, M, R, BL, B, BR
NUM_TILES = 40


def unown_puzzle_ui_blank(w: int, h: int, c: int = 0) -> list[list[int]]:
    return [[c] * w for _ in range(h)]


def wall_block() -> list[list[int]]:
    """16x16 brick pattern."""
    g = unown_puzzle_ui_blank(16, 16, 5)
    for y in range(16):
        for x in range(16):
            row = y // 8
            off = 0 if row == 0 else 8
            if y % 8 == 7 or (x + off) % 16 == 15:
                g[y][x] = 4
            elif y % 8 == 0 or (x + off) % 16 == 0:
                g[y][x] = 6
    # a few speckles
    for (x, y) in ((4, 3), (11, 5), (3, 12), (13, 10), (7, 2), (9, 13)):
        g[y][x] = 4
    return g


def frame_block() -> list[list[int]]:
    """24x24 picture of a framed box; its corners/edges become frame tiles."""
    n = 24
    g = unown_puzzle_ui_blank(n, n, 0)
    bands = [8, 7, 7, 6, 5, 4, 8]  # outer->inner, 7 px; px 7 stays inside
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            if d < len(bands):
                c = bands[d]
                # light from the top-left: darken bottom/right bevel
                if c == 7 and (x > n - 8 or y > n - 8) and d == min(n - 1 - x, n - 1 - y):
                    c = 6
                g[y][x] = c
    return g


def ring_block() -> list[list[int]]:
    g = unown_puzzle_ui_blank(24, 24, 9)
    for y in range(24):
        for x in range(24):
            if x == 0 or y == 0 or x == 23 or y == 23:
                g[y][x] = 8
            elif x == 1 or y == 1:
                g[y][x] = 10
            elif x == 22 or y == 22:
                g[y][x] = 11
    for (x, y) in ((6, 5), (15, 8), (9, 16), (18, 18), (4, 13), (13, 3)):
        g[y][x] = 11
    for (x, y) in ((7, 5), (16, 8), (10, 16)):
        g[y][x] = 10
    return g


def void_block() -> list[list[int]]:
    g = unown_puzzle_ui_blank(24, 24, 13)
    for y in range(24):
        for x in range(24):
            if x <= 1 or y <= 1:
                g[y][x] = 12
            elif x == 23 or y == 23:
                g[y][x] = 11
    # faint engraved centre mark so the 4x4 target area reads as a grid
    for i in range(10, 14):
        g[11][i] = 12
        g[i][11] = 12
    return g


def plate_block() -> list[list[int]]:
    g = unown_puzzle_ui_blank(24, 24, 1)
    for y in range(24):
        for x in range(24):
            d = min(x, y, 23 - x, 23 - y)
            if d == 0:
                g[y][x] = 8
            elif d == 1:
                g[y][x] = 7
            elif d == 2:
                g[y][x] = 3
    return g


def tiles_from(block: list[list[int]], w_tiles: int, h_tiles: int) -> list[list[list[int]]]:
    out = []
    for ty in range(h_tiles):
        for tx in range(w_tiles):
            out.append([row[tx * 8:tx * 8 + 8] for row in block[ty * 8:ty * 8 + 8]])
    return out


def build_tiles() -> list[list[list[int]]]:
    tiles = [unown_puzzle_ui_blank(8, 8, 0)]
    tiles += tiles_from(wall_block(), 2, 2)
    f = tiles_from(frame_block(), 3, 3)
    tiles += [f[0], f[1], f[2], f[3], f[5], f[6], f[7], f[8]]
    tiles += tiles_from(ring_block(), 3, 3)
    tiles += tiles_from(void_block(), 3, 3)
    tiles += tiles_from(plate_block(), 3, 3)
    assert len(tiles) == NUM_TILES, len(tiles)
    return tiles


def cursor_sprite() -> list[list[int]]:
    g = unown_puzzle_ui_blank(32, 32, 0)
    arm = 9
    for y in range(32):
        for x in range(32):
            cx = min(x, 31 - x)
            cy = min(y, 31 - y)
            if cx < arm and cy < arm and (cx < 4 or cy < 4):
                # 4px-thick L: outline, gold, gold, shadow
                d = min(cx, cy)
                g[y][x] = 8 if (d == 0 or d == 3 or cx == arm - 1 or cy == arm - 1) else 14
    # shadow on the inner edge of the gold
    for y in range(32):
        for x in range(32):
            if g[y][x] == 14:
                cx = min(x, 31 - x)
                cy = min(y, 31 - y)
                if min(cx, cy) == 2:
                    g[y][x] = 15
    return g


def flat_pal(pal: list[tuple[int, int, int]]) -> list[int]:
    out = []
    for c in pal:
        out += list(c)
    return out + [0] * (768 - len(out))


def save_indexed(grid: list[list[int]], path: str, pal: list[tuple[int, int, int]]) -> Image.Image:
    from PIL import Image
    h, w = len(grid), len(grid[0])
    im = Image.new('P', (w, h), 0)
    im.putpalette(flat_pal(pal))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), grid[y][x])
    im.save(path, bits=4)
    return im


DIGITS = {
    '0': ["111", "101", "101", "101", "111"],
    '1': ["010", "110", "010", "010", "111"],
    '2': ["111", "001", "111", "100", "111"],
    '3': ["111", "001", "111", "001", "111"],
    '4': ["101", "101", "111", "001", "001"],
    '5': ["111", "100", "111", "001", "111"],
    '6': ["111", "100", "111", "101", "111"],
    '7': ["111", "001", "010", "010", "010"],
    '8': ["111", "101", "111", "101", "111"],
    '9': ["111", "101", "111", "001", "111"],
}


def placeholder(name: str) -> None:
    pal = [(255, 0, 255), (48, 34, 28), (132, 102, 74), (214, 186, 140)] + [(0, 0, 0)] * 12
    g = unown_puzzle_ui_blank(96, 96, 2)
    for p in range(16):
        ox, oy = (p % 4) * 24, (p // 4) * 24
        for y in range(24):
            for x in range(24):
                if x == 0 or y == 0 or x == 23 or y == 23:
                    g[oy + y][ox + x] = 1
        s = str(p + 1)
        tx = ox + 12 - (len(s) * 8 - 2) // 2
        for i, ch in enumerate(s):
            for yy, row in enumerate(DIGITS[ch]):
                for xx, bit in enumerate(row):
                    if bit == '1':
                        for dy in range(2):
                            for dx in range(2):
                                g[oy + 7 + yy * 2 + dy][tx + i * 8 + xx * 2 + dx] = 3
    save_indexed(g, os.path.join(GFX, name + '.png'), pal)


def mockup(tiles: list[list[list[int]]], cursor: list[list[int]]) -> None:
    """Full 240x160 screen as the game lays it out (see UnownPuzzle_DrawBoard)."""
    from PIL import Image
    scr = Image.new('RGB', (240, 160), unown_puzzle_ui_PAL[0])
    pic_path = os.path.join(GFX, 'kabuto.png')
    pic = Image.open(pic_path).convert('RGB') if os.path.exists(pic_path) else None

    def put_tile(t: int, tx: int, ty: int) -> None:
        for y in range(8):
            for x in range(8):
                scr.putpixel((tx * 8 + x, ty * 8 + y), unown_puzzle_ui_PAL[tiles[t][y][x]])

    for ty in range(20):
        for tx in range(30):
            put_tile(T_WALL + (ty & 1) * 2 + (tx & 1), tx, ty)
    # frame
    for tx in range(6, 24):
        put_tile(T_FRAME + 1, tx, 0)
        put_tile(T_FRAME + 6, tx, 19)
    for ty in range(1, 19):
        put_tile(T_FRAME + 3, 5, ty)
        put_tile(T_FRAME + 4, 24, ty)
    put_tile(T_FRAME + 0, 5, 0)
    put_tile(T_FRAME + 2, 24, 0)
    put_tile(T_FRAME + 5, 5, 19)
    put_tile(T_FRAME + 7, 24, 19)
    start = [0, 1, 2, 3, 4, 5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35]
    for sq in range(36):
        r, c = divmod(sq, 6)
        bx, by = 6 + c * 3, 1 + r * 3
        if r == 5 and 1 <= c <= 4:
            continue
        base = T_VOID if (1 <= r <= 4 and 1 <= c <= 4) else T_RING
        for y in range(3):
            for x in range(3):
                put_tile(base + y * 3 + x, bx + x, by + y)
        if pic and sq in start and sq != 0:
            p = (start.index(sq) * 7) % 16
            piece = pic.crop(((p % 4) * 24, (p // 4) * 24, (p % 4) * 24 + 24, (p // 4) * 24 + 24))
            scr.paste(piece, (bx * 8, by * 8))
    # plate across the bottom-middle squares
    for ty in range(3):
        for tx in range(12):
            col = 0 if tx == 0 else (2 if tx == 11 else 1)
            put_tile(T_PLATE + ty * 3 + col, 9 + tx, 16 + ty)
    # held piece + cursor on square 0 (top-left)
    if pic:
        piece = pic.crop((0, 0, 24, 24))
        scr.paste(piece, (48 - 3, 8 - 3))
    for y in range(32):
        for x in range(32):
            if cursor[y][x]:
                scr.putpixel((48 - 4 + x, 8 - 4 + y), unown_puzzle_ui_PAL[cursor[y][x]])
    os.makedirs(RENDERS, exist_ok=True)
    scr.resize((720, 480), Image.NEAREST).save(os.path.join(RENDERS, 'UnownPuzzle_mockup.png'))


def gen_unown_puzzle_ui(argv: Sequence[str] = ()) -> None:
    """Generate the Unown puzzle screen's frame, slots, hint plate and cursor.

    Writes, under pokeTBD/graphics/unown_puzzle/:
    ui.png      BG tileset (8 tiles wide), 4bpp, its palette is the UI palette
    cursor.png  32x32 cursor sprite (corner brackets), same palette

    The tile order below must match the UI_TILE_* defines in src/unown_puzzle.c.

    With --placeholders it also writes numbered-grid placeholder pictures
    (kabuto/omanyte/aerodactyl/ho_oh.png, 96x96) but only where no picture exists
    yet, so it never overwrites the real art.

    A mock-up of the whole screen is written to renders/UnownPuzzle_mockup.png.
    """
    os.makedirs(GFX, exist_ok=True)
    tiles = build_tiles()
    sheet = unown_puzzle_ui_blank(64, (NUM_TILES // 8) * 8, 0)
    for i, t in enumerate(tiles):
        ox, oy = (i % 8) * 8, (i // 8) * 8
        for y in range(8):
            for x in range(8):
                sheet[oy + y][ox + x] = t[y][x]
    save_indexed(sheet, os.path.join(GFX, 'ui.png'), unown_puzzle_ui_PAL)
    cur = cursor_sprite()
    save_indexed(cur, os.path.join(GFX, 'cursor.png'), unown_puzzle_ui_PAL)

    if '--placeholders' in argv:
        for n in unown_puzzle_ui_PICTURES:
            path = os.path.join(GFX, n + '.png')
            if not os.path.exists(path):
                placeholder(n)
                print('placeholder written:', path)
    mockup(tiles, cur)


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


def grass_table(path: str, defines: set[str], gsc_map: str) -> tuple[int, list[list[tuple[int, str]]]] | None:
    """Return (percent, [[(level, species) x7] x3]) or None."""
    lines = list(variant_lines(path, defines))
    for i, line in enumerate(lines):
        if line == f"def_grass_wildmons {gsc_map}":
            percent = int(re.match(r"db (\d+) percent", lines[i + 1]).group(1))
            mons = []
            for l in lines[i + 2:]:
                if l.startswith("end_grass_wildmons"):
                    break
                m = re.match(r"db (\d+), (\w+)", l)
                if m:
                    mons.append((int(m.group(1)), m.group(2)))
            assert len(mons) == 21, (path, gsc_map, len(mons))
            return percent, [mons[0:7], mons[7:14], mons[14:21]]
    return None


def water_table(path: str, defines: set[str], gsc_map: str) -> tuple[int, list[tuple[int, str]]] | None:
    """Return (percent, [(level, species) x3]) or None."""
    lines = list(variant_lines(path, defines))
    for i, line in enumerate(lines):
        if line == f"def_water_wildmons {gsc_map}":
            percent = int(re.match(r"db (\d+) percent", lines[i + 1]).group(1))
            mons = []
            for l in lines[i + 2:]:
                if l.startswith("end_water_wildmons"):
                    break
                m = re.match(r"db (\d+), (\w+)", l)
                if m:
                    mons.append((int(m.group(1)), m.group(2)))
            assert len(mons) == 3, (path, gsc_map, len(mons))
            return percent, mons
    return None


def water_mons(table: tuple[int, list[tuple[int, str]]], bonus: int) -> Json:
    """Crystal's 60/30/10 water slots onto FireRed's 60/30/5/4/1."""
    percent, mons = table
    slots = [mons[0], mons[1], mons[2], mons[2], mons[2]]
    out = [{"min_level": lvl + bonus, "max_level": lvl + bonus,
             "species": "SPECIES_" + SPECIES_FIXES.get(sp, sp)} for lvl, sp in slots]
    return {"encounter_rate": round(percent * 2.1), "mons": out}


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
}

# Maps whose table is Crystal's morning/day table alone (no Gold/Silver, no night), as the
# project owner decided for these; the others average all three games and times of day.
CRYSTAL_DAY_ONLY = {"MAP_ILEX_FOREST"}


def cmd_encounters(argv: Sequence[str] = ()) -> None:
    """Build a Johto map's wild encounter table from Gold, Silver and Crystal.

    Usage: tools/tbd.py encounters <GSC_MAP_NAME> <FR_MAP_CONSTANT> <label>
    e.g. tools/tbd.py encounters ROUTE_29 MAP_ROUTE29 sRoute29

    Grass, plus Crystal's water table when it has one (no fishing yet). Each species' target rate is its average rate across the
    three games and the three times of day (there is no clock yet), every species
    gets at least one slot (when there are more species than slots the rarest
    are dropped and reported), and the table is written into
    pokeTBD/src/data/wild_encounters.json for both builds, replacing any
    existing entry for the same map.
    """
    gsc_map, fr_map, label = argv[0:3]
    sources = [("pokecrystal", {"_CRYSTAL"}), ("pokegold", {"_GOLD"}), ("pokegold", {"_SILVER"})]
    if fr_map in CRYSTAL_DAY_ONLY:
        sources = sources[:1]
    tables = []
    for repo, defines in sources:
        t = grass_table(os.path.join(ROOT, repo, "data/wild/johto_grass.asm"), defines, gsc_map)
        if t:
            if fr_map in CRYSTAL_DAY_ONLY:
                t = (t[0], t[1][:2])  # morning and day
            tables.append(t)
    if not tables:
        sys.exit(f"no grass table for {gsc_map}")
    target, levels = {}, {}
    n = sum(len(times) for _, times in tables)
    for percent, times in tables:
        for mons in times:
            for rate, (lvl, sp) in zip(GSC_GRASS_RATES, mons):
                target[sp] = target.get(sp, 0) + rate / n
                lo, hi = levels.get(sp, (lvl, lvl))
                levels[sp] = (min(lo, lvl), max(hi, lvl))
    bonus = LEVEL_BONUS.get(fr_map, 0)  # steeper level curve, see docs/adr/0004
    levels = {sp: (lo + bonus, hi + bonus) for sp, (lo, hi) in levels.items()}
    dropped = []
    while len(target) > len(FR_LAND_RATES):  # more species than slots: drop the rarest
        sp = min(target, key=lambda x: (target[x], x))
        dropped.append((sp, round(target.pop(sp), 2)))
    if dropped:
        print(f"{fr_map}: no slot for {dropped} (rarest species; check they appear on a nearby map)")
    percent = max(p for p, _ in tables)
    land = {"encounter_rate": round(percent * 2.1), "mons": fit(target, levels, FR_LAND_RATES)}

    path = os.path.join(ROOT, "pokeTBD/src/data/wild_encounters.json")
    data = json.load(open(path))
    enc = data["wild_encounter_groups"][0]["encounters"]
    enc[:] = [e for e in enc if e["map"] != fr_map]
    water = water_table(os.path.join(ROOT, "pokecrystal/data/wild/johto_water.asm"), {"_CRYSTAL"}, gsc_map)
    for version in ("FireRed", "LeafGreen"):
        entry = {"map": fr_map, "base_label": f"{label}_{version}", "land_mons": json.loads(json.dumps(land))}
        if water:
            entry["water_mons"] = water_mons(water, bonus)
        enc.append(entry)
    if water:
        print("  water:", [(m["species"][8:], m["min_level"]) for m in water_mons(water, bonus)["mons"]])
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    shown = {s: round(t, 1) for s, t in sorted(target.items(), key=lambda kv: -kv[1])}
    print(f"{fr_map}: rate {land['encounter_rate']}, target % {shown}")
    print("  slots:", [(m["species"][8:], m["min_level"], m["max_level"]) for m in land["mons"]])


# ---------------------------------------------------------------------------------------------
# merge_version_encounters

PATH = "src/data/wild_encounters.json"
BASE_COMMIT = "ce6406d8c"  # pret/pokefirered commit the hack branched from
KINDS = ["land_mons", "water_mons", "rock_smash_mons", "fishing_mons"]
FISHING_GROUPS = [range(0, 2), range(2, 5), range(5, 10)]  # old, good, super rod


def merge_slots(a: list[Json], b: list[Json], rates: list[int], idxs: list[int], out: list[Json], protected: set[str]) -> set[str]:
    """Refit one group of slots. Returns the species that could not be placed."""
    if all(a[i] == b[i] for i in idxs):
        for i in idxs:
            out[i] = a[i]
        return set()
    total = sum(rates[i] for i in idxs)
    target, levels = {}, {}
    for table in (a, b):
        for i in idxs:
            sp = table[i]["species"]
            target[sp] = target.get(sp, 0) + rates[i] / 2
            levels.setdefault(sp, []).append((rates[i], table[i]["min_level"], table[i]["max_level"]))
    dropped = set()
    while len(target) > len(idxs):  # more species than slots: drop the rarest
        sp = min(target, key=lambda s: (s in protected, target[s], s))
        dropped.add(sp); del target[sp]
    given = {sp: 0 for sp in target}
    count = {sp: 0 for sp in target}
    order = sorted(idxs, key=lambda i: (-rates[i], i))
    for n, i in enumerate(order):
        uncovered = [sp for sp in target if count[sp] == 0]
        pool = uncovered if len(uncovered) >= len(order) - n else list(target)
        sp = max(pool, key=lambda s: (target[s] - given[s], target[s], s))
        opts = sorted(set(levels[sp]), key=lambda t: (-t[0], t[1], t[2]))
        _, lo, hi = opts[count[sp] % len(opts)]
        out[i] = {"min_level": lo, "max_level": hi, "species": sp}
        given[sp] += rates[i]; count[sp] += 1
    return dropped


def merge_table(a: Json, b: Json, rates: list[int], kind: str, protected: set[str]) -> tuple[Json, set[str]]:
    if a is None or b is None:
        return a or b, set()
    ma, mb = a["mons"], b["mons"]
    out = [None] * len(ma)
    groups = FISHING_GROUPS if kind == "fishing_mons" else [range(len(ma))]
    missing = set()
    for g in groups:
        missing |= merge_slots(ma, mb, rates, list(g), out, protected)
    return {"encounter_rate": max(a["encounter_rate"], b["encounter_rate"]), "mons": out}, missing


def species_of(encounters: list[Json]) -> set[str]:
    return {m["species"] for e in encounters for k in KINDS if k in e for m in e[k]["mons"]}


def merge_all(raw: bytes, protected: set[str], report: bool) -> tuple[Json, int]:
    data = json.loads(raw)
    group = data["wild_encounter_groups"][0]
    rates = {f["type"]: f["encounter_rates"] for f in group["fields"]}
    by = {e["base_label"]: e for e in group["encounters"]}
    problems = 0
    for label, fr in by.items():
        if not label.endswith("_FireRed"):
            continue
        lg = by[label[:-len("_FireRed")] + "_LeafGreen"]
        for kind in KINDS:
            if kind not in fr and kind not in lg:
                continue
            merged, missing = merge_table(fr.get(kind), lg.get(kind), rates[kind], kind, protected)
            if missing:
                problems += 1
                if report:
                    print(f"dropped from {label[:-8]} {kind}: {sorted(missing)}", file=sys.stderr)
            fr[kind] = merged
            lg[kind] = json.loads(json.dumps(merged))
    return data, problems


def merge_version_encounters(argv: Sequence[str] = ()) -> None:
    """Merge FireRed and LeafGreen wild encounter tables into one.

    Reads the pristine table from git (pret's commit the hack is based on) and
    writes src/data/wild_encounters.json with every _FireRed and _LeafGreen
    table replaced by the same merged table, so the species of both versions
    appear whichever version is built.

    Slot rates are fixed by the engine, so each table is refitted: a species'
    target rate is the average of its rates in the two versions, every species
    gets at least one slot, and the remaining slots go to whichever species is
    furthest below its target. Fishing is refitted per rod. Where a table has
    more species than slots, the rarest are dropped and reported.

    Historical: this produced the committed merge once (from BASE_COMMIT) and is no longer a
    tbd.py subcommand, because rerunning it rewrites every FireRed/LeafGreen table and would undo
    hand edits made since. To reproduce the original merge on purpose, in a throwaway copy:
    tools/tbd.py py -c "import tbd; tbd.merge_version_encounters()"
    Johto tables are added with `tbd.py encounters`, which is unaffected.
    """
    raw = subprocess.check_output(["git", "-C", GAME, "show", BASE_COMMIT + ":" + PATH])
    before = species_of(json.loads(raw)["wild_encounter_groups"][0]["encounters"])
    protected = set()
    while True:  # species that would vanish from the game are protected from dropping
        data, _ = merge_all(raw, protected, False)
        lost = before - species_of(data["wild_encounter_groups"][0]["encounters"])
        if not lost:
            break
        protected |= lost
    data, problems = merge_all(raw, protected, "-v" in argv)
    # Keep entries added since (the Johto maps), which the base commit lacks.
    merged = data["wild_encounter_groups"][0]["encounters"]
    known = {e["base_label"] for e in merged}
    current = json.load(open(os.path.join(GAME, PATH)))["wild_encounter_groups"][0]["encounters"]
    merged.extend(e for e in current if e["base_label"] not in known)
    with open(os.path.join(GAME, PATH), "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"merged; {problems} table(s) dropped a species that is still found elsewhere; protected: {sorted(protected)}")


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
    out = {}
    for m in re.finditer(r'const struct Tileset (gTileset_\w+)\s*=\s*\{(.*?)\};', hdr, re.S):
        mm = re.search(r'\.metatiles\s*=\s*(\w+)', m.group(2))
        if mm and mm.group(1) in sym2dir:
            out[m.group(1)] = sym2dir[mm.group(1)]
    return out


class Tileset:
    def __init__(self, d: str) -> None:
        from PIL import Image
        self.dir = os.path.join(GAME, d)
        img = Image.open(os.path.join(self.dir, 'tiles.png'))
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
            p = os.path.join(self.dir, 'palettes', '%02d.pal' % i)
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
        from PIL import Image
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
    layouts = [l for l in json.load(open(os.path.join(GAME, 'data/layouts/layouts.json')))['layouts'] if 'id' in l]
    for l in layouts:
        if key in (l['id'], l['name'], l['name'].replace('_Layout', '')):
            return l
    rec = find_map(key, what='layout or map')
    for l in layouts:
        if l['id'] == rec.json['layout']:
            return l
    die(f"{rec.name}'s layout {rec.json['layout']} is not in layouts.json")


def read_blocks(path: str) -> tuple[int, ...]:
    data = open(os.path.join(GAME, path), 'rb').read()
    return struct.unpack('<%dH' % (len(data) // 2), data)


def cmd_render(argv: Sequence[str] = ()) -> None:
    """Render a pokeTBD map layout to a PNG.

    Usage: tools/tbd.py render <LAYOUT_ID | layout name | map name | MAP_ID> [-o out.png]
                           [--scale N] [--border N] [--grid] [--collision] [--ids]

    Block format (map.bin, u16 LE): bits 0-9 metatile id, 10-11 collision, 12-15 elevation.
    Metatile (metatiles.bin): 8 u16 tile entries (4 bottom layer, 4 top layer);
    each entry: bits 0-9 tile, 10 hflip, 11 vflip, 12-15 palette.
    Tiles 0-639 / metatiles 0-639 / palettes 0-6 come from the primary tileset,
    tiles 640-1023 / metatiles 640-1023 / palettes 7-12 from the secondary.
    """
    from PIL import Image, ImageDraw
    ap = argparse.ArgumentParser(prog='tools/tbd.py render')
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
    out = a.out or os.path.join(GAME, '..', 'renders', L['name'].replace('_Layout', '') + '.png')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    print(os.path.abspath(out), img.size)


# ---------------------------------------------------------------------------------------------
# render_crystal

render_crystal_R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokecrystal')

def render(name: str, w: int, h: int, ts: str, scale: int = 2) -> Image.Image:
    from PIL import Image
    png = Image.open(os.path.join(render_crystal_R, 'gfx/tilesets', ts + '.png')).convert('L')
    tw = png.width // 8
    meta = open(os.path.join(render_crystal_R, 'data/tilesets', ts + '_metatiles.bin'), 'rb').read()
    blk = open(os.path.join(render_crystal_R, 'maps', name + '.blk'), 'rb').read()
    img = Image.new('L', (w * 32, h * 32), 255)
    for i, b in enumerate(blk[:w * h]):
        for j in range(16):
            t = meta[b * 16 + j]
            t = t - 0x20 if t >= 0x80 else t
            sx, sy = (t % tw) * 8, (t // tw) * 8
            if sy + 8 <= png.height:
                img.paste(png.crop((sx, sy, sx + 8, sy + 8)), ((i % w) * 32 + (j % 4) * 8, (i // w) * 32 + (j // 4) * 8))
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)

def cmd_render_crystal(argv: Sequence[str] = ()) -> None:
    """Reference render of a pokecrystal map (greyscale tiles, no palettes) for side-by-side
    comparison only: tools/tbd.py render-crystal MapName W H tileset out.png [scale]
    """
    a = ['render-crystal'] + list(argv)
    render(a[1], int(a[2]), int(a[3]), a[4], int(a[6]) if len(a) > 6 else 2).save(a[5])


# ---------------------------------------------------------------------------------------------
# metatile_sheet

def metatiles_sheet(pri: str, sec: str, out: str, S: int = 2, which: str = 'secondary') -> Image.Image:
    from PIL import Image, ImageDraw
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
    """Render a tileset's metatiles as a labelled sheet: tools/tbd.py metatiles gTileset_General gTileset_X out.png [scale]"""
    metatiles_sheet(argv[0], argv[1], argv[2], int(argv[3]) if len(argv) > 3 else 2)


# ---------------------------------------------------------------------------------------------
# seam_view

MARGIN = 7
VIEW_X, VIEW_Y = 7, 5
_seam_tables = []      # [layouts by id, tileset dirs], loaded on first use


def seam_tables() -> list[dict[str, Json]]:
    if not _seam_tables:
        _seam_tables.append({l['id']: l for l in json.load(open(os.path.join(GAME, 'data/layouts/layouts.json')))['layouts'] if 'id' in l})
        _seam_tables.append(tileset_dirs())
    return _seam_tables
_maps = {}


class MapData:
    def __init__(self, name: str) -> None:
        self.name = name
        self.json = find_map(name).json
        _layouts, _dirs = seam_tables()
        L = _layouts[self.json['layout']]
        self.w, self.h = L['width'], L['height']
        self.blocks = read_blocks(L['blockdata_filepath'])
        self.bw, self.bh = L['border_width'], L['border_height']
        self.border = read_blocks(L['border_filepath'])
        self.renderer = Renderer(Tileset(_dirs[L['primary_tileset']]), Tileset(_dirs[L['secondary_tileset']]))
        self.conns = self.json.get('connections') or []

    def own(self, x: int, y: int) -> int | None:
        return self.blocks[y * self.w + x] if 0 <= x < self.w and 0 <= y < self.h else None

    def view(self, x: int, y: int) -> tuple[int, str]:
        """Block drawn at local (x, y) while this map is the current map: (block, source)."""
        b = self.own(x, y)
        if b is not None:
            return b, 'map'
        if -MARGIN <= x <= self.w + MARGIN and -MARGIN <= y < self.h + MARGIN:   # inside the backup map
            for c in self.conns:
                o, off, d = get_map_by_id(c['map']), c['offset'], c['direction']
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


def get_map(name: str) -> MapData:
    name = find_map(name).name
    if name not in _maps:
        _maps[name] = MapData(name)
    return _maps[name]


def get_map_by_id(mid: str) -> MapData:
    return get_map(find_map(mid).name)


def walk(b: int | None) -> bool:
    return b is not None and not b & 0xC00 and b >> 12 == 3


def b_origin(a: MapData, c: Json) -> tuple[MapData, tuple[int, int]]:
    """Origin of connected map b in a's local coordinates."""
    b = get_map_by_id(c['map'])
    d, off = c['direction'], c['offset']
    return b, {'left': (-b.w, off), 'right': (a.w, off), 'up': (off, -b.h), 'down': (off, a.h)}[d]


def draw(m: MapData, x0: int, y0: int, x1: int, y1: int, scale: int = 2) -> Image.Image:
    from PIL import Image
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
    from PIL import Image, ImageDraw
    a_name, b_name = find_map(a_name).name, find_map(b_name).name
    a = get_map(a_name)
    conn = [c for c in a.conns if get_map_by_id(c['map']).name == b_name]
    assert conn, 'no connection %s -> %s' % (a_name, b_name)
    b, (ox, oy) = b_origin(a, conn[0])
    d = conn[0]['direction']
    back = [c for c in b.conns if get_map_by_id(c['map']).name == a_name]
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
    p = os.path.abspath(os.path.join(GAME, '..', 'renders', 'seam_%s_%s_%s.png' % (a.name, b.name, suffix)))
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
    m = get_map(name)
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
    p = os.path.abspath(os.path.join(GAME, '..', 'renders', 'edge_%s_%s_%s.png' % (name, direction, suffix)))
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

    Usage: tools/tbd.py seams [-o SUFFIX] [MapA MapB ...]   (default: all Johto seams)
       tools/tbd.py seams --edge Map DIR                 (view of an unconnected edge)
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
# crystal_music_to_midi

PPQN = 48                 # one tick == one Crystal length*speed unit
GB_FPS = 59.7275
PITCHES = {"C_": 1, "C#": 2, "D_": 3, "D#": 4, "E_": 5, "F_": 6,
           "F#": 7, "G_": 8, "G#": 9, "A_": 10, "A#": 11, "B_": 12}
WAVE_LEVEL = {0: 0, 1: 15, 2: 8, 3: 4}     # ch3 volume code -> 0-15 nibble

# Commands that are understood.  Anything else that is actually reached while
# playing a channel raises an error (nothing is dropped silently).
IGNORED_WITH_WARNING = {
    "pitch_offset": "fine detune is not reproduced",
    "sfx_priority_on": "no effect on music conversion",
    "sfx_priority_off": "no effect on music conversion",
}

# Percussion for the FireRed-style profiles.  FireRed's town and route themes
# play their hats and ticks on the PSG noise channel (program 126 = 15-bit
# noise, 127 = 7-bit noise in every music voicegroup), and the Crystal drums
# used so far are all single short noise bursts, so each one maps to the noise
# voice of the same width at the key whose gNoiseTable entry gives the same
# clock rate as Crystal's noise_note frequency byte.  Velocities assume track
# volume 80 and master volume 90 and give an envelope start of 4 (81) or 5 (99)
# out of 15, the level FireRed's own hats sit at.  A drum that is not listed
# is an error: look it up in pokecrystal/audio/drumkits.asm and add it.
#   name       Crystal noise_note            -> voice, key
#   Triangle1  vol 5 fade 1 freq $2A (7-bit)  -> 127, 72
#   HiHat1     vol 8 fade 1 freq $10          -> 126, 79
#   Snare13    vol 5 fade 1 freq $32          -> 126, 68
#   Drum27     vol 9 fade 2 freq $10 (longer) -> 126, 79, longer gate
#   Drum28     vol 9 fade 1 freq $00          -> 126, 80
FIRERED_NOISE_TRACK = {
    "name": "Noise percussion", "volume": 80, "pan": 0,
    "drums": {
        "Triangle1": {"program": 127, "key": 72, "velocity": 81, "gate": 4},
        "HiHat1": {"program": 126, "key": 79, "velocity": 81, "gate": 4},
        "Snare13": {"program": 126, "key": 68, "velocity": 81, "gate": 4},
        "Drum27": {"program": 126, "key": 79, "velocity": 99, "gate": 12},
        "Drum28": {"program": 126, "key": 80, "velocity": 99, "gate": 4},
        # Snare14: vol 8 fade 1 freq $31 (15-bit, shift 3, divider 1 = 32768 Hz
        # clock = gNoiseTable $14 = key 72).  Route 30 uses it as a constant
        # tick, so it is a noise voice here; a song that uses it as a real
        # backbeat (the rival theme) overrides it with the sampled snare.
        "Snare14": {"program": 126, "key": 72, "velocity": 81, "gate": 4},
    },
}

# Sampled kit for the tenser themes, the way mus_encounter_rival plays it:
# program 0 is the drum kit (voicegroup002), key 36 = kick, 38 = snare, both
# as short N06 hits.  FireRed: track volume 110, velocity 72-127.
#   Kick1    1 frame of low 7-bit thump (vol 8, freq $6B) + hiss -> kick, key 36
#   Snare14  vol 8 fade 1 hiss                                     -> snare, key 38
FIRERED_RIVAL_KIT_TRACK = {
    "name": "Drum kit", "volume": 100, "pan": 0,
    "drums": {
        "Kick1": {"program": 0, "key": 36, "velocity": 104, "gate": 12},
        "Snare14": {"program": 0, "key": 38, "velocity": 88, "gate": 12},
    },
}

PROFILES = {
    # Game Boy style: voicegroup191 (pokeTBD/sound/voice_groups.inc).
    #   0-31   square 1, program = duty*8 + fade   (fade 0 = held, 1-7 = decay)
    #   32-63  square 2, same layout
    #   64-67  square 1 swell (negative fade), by duty;  68-71 square 2 swell
    #   72-81  programmable wave with Crystal wave 0-9
    #   82-83  noise (15-bit / 7-bit)
    "gb": {
        "midi_cfg": "-E -R0 -G191 -V127",
        "pan_width": 63,
        "vibrato_scale": 1.0,
        "channels": {
            "1": {"name": "Square 1", "volume": 127, "pan": "auto",
                  "velocity": "gb",
                  "gb": {"square_base": 0, "swell_base": 64}, "swell_level_add": 3},
            "2": {"name": "Square 2", "volume": 127, "pan": "auto",
                  "velocity": "gb",
                  "gb": {"square_base": 32, "swell_base": 68}, "swell_level_add": 3},
            "3": {"name": "Wave", "volume": 127, "pan": "auto",
                  "velocity": "gb", "transpose": 12,
                  "gb": {"wave_base": 72}},
            "4": {"name": "Noise", "volume": 127, "pan": "auto",
                  "velocity": "gb",
                  # rough guesses by name prefix; not checked against any song
                  "drums": {"default": {"program": 83, "key": 60, "velocity": 84, "gate": 6},
                            "Kick": {"program": 82, "key": 48, "velocity": 100, "gate": 6},
                            "Snare": {"program": 82, "key": 67, "velocity": 92, "gate": 8},
                            "HiHat": {"program": 83, "key": 72, "velocity": 60, "gate": 3},
                            "Triangle": {"program": 83, "key": 79, "velocity": 52, "gate": 12}}},
        },
    },
    # FireRed style: voicegroup173 (Pewter City's), sampled instruments.
    #   73 flute, 24 nylon guitar, 25 nylon guitar (soft attack),
    #   35 fretless bass, 5 detuned EP (high), 48 string ensemble, 0 drum kit
    "firered": {
        "midi_cfg": "-E -R50 -G173 -V090",
        "pan_width": 32,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "Guitar", "volume": 62, "pan": 30,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 25, "volume": 72},
                      {"program": 24},
                  ]},
            "2": {"name": "Bass / EP", "volume": 90, "pan": 0,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"key_max": 61, "program": 35, "transpose": -12, "volume": 92},
                      {"program": 5, "transpose": -12, "volume": 58},
                  ]},
            "3": {"name": "Flute / Strings", "volume": 96, "pan": -14,
                  "velocity": {"base": 52, "per": 4},
                  "rules": [
                      {"key_max": 59, "program": 48, "volume": 56},
                      {"program": 73, "volume": 96},
                  ]},
            "4": dict(FIRERED_NOISE_TRACK),
        },
    },
    # Route 29 on voicegroup153 (Route 11's): piano / flute lead, harp, PSG wave bass.
    "firered-route29": {
        "midi_cfg": "-E -R50 -G153 -V090",
        "pan_width": 32,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "Harp", "volume": 60, "pan": 28,
                  "velocity": {"base": 64, "per": 4},
                  "program": 46},
            "2": {"name": "Piano / Flute", "volume": 92, "pan": 0,
                  "velocity": {"base": 52, "per": 4},
                  "rules": [
                      {"fade_min": 4, "program": 73, "volume": 108, "velocity": {"base": 36, "per": 4}},
                      {"program": 1},
                  ]},
            # program 92 = programmable wave (single-cycle sample), which has
            # the Game Boy's octave drop built in, hence +12
            "3": {"name": "Wave bass", "volume": 44, "pan": 0, "transpose": 12,
                  "velocity": {"base": 110, "per": 0},
                  "program": 92},
            "4": dict(FIRERED_NOISE_TRACK),
        },
    },
    # Route 30 on voicegroup153 (Route 11's): flute lead, piano, PSG wave bass.
    "firered-route30": {
        "midi_cfg": "-E -R50 -G153 -V090",
        "pan_width": 32,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "Piano", "volume": 72, "pan": -28,
                  "velocity": {"base": 56, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 1, "level_add": 5},
                      {"program": 1},
                  ]},
            "2": {"name": "Flute / Piano", "volume": 108, "pan": 0,
                  "velocity": {"base": 36, "per": 4},
                  "rules": [
                      {"fade_min": 1, "fade_max": 4, "program": 1, "volume": 92,
                       "velocity": {"base": 52, "per": 4}},
                      {"fade_negative": True, "program": 73, "level_add": 6},
                      {"program": 73},
                  ]},
            "3": {"name": "Wave bass", "volume": 44, "pan": 0, "transpose": 12,
                  "velocity": {"base": 110, "per": 0},
                  "program": 92},
            "4": dict(FIRERED_NOISE_TRACK),
        },
    },
    # Rival encounter on voicegroup174 (mus_encounter_rival's): organ lead,
    # distortion guitar, synth bass, sampled kick and snare.
    "firered-lookrival": {
        "midi_cfg": "-E -R50 -G174 -V079",
        "pan_width": 32,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "Dist guitar", "volume": 54, "pan": 32, "transpose": -12,
                  "velocity": {"base": 76, "per": 4},
                  "program": 30},
            "2": {"name": "Organ", "volume": 100, "pan": 0,
                  "velocity": {"base": 64, "per": 4},
                  "program": 17},
            "3": {"name": "Synth bass", "volume": 110, "pan": -16, "transpose": -12,
                  "velocity": {"base": 88, "per": 4},
                  "program": 38},
            "4": dict(FIRERED_RIVAL_KIT_TRACK),
        },
    },
    # Violet City on voicegroup168 (Celadon's): piano / flute lead, EP comping,
    # PSG square bass (program 81, the way Celadon and most FireRed songs play
    # bass), sampled kick and snare with noise hats.
    "firered-violet": {
        "midi_cfg": "-E -R50 -G168 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73]},
        "channels": {
            "1": {"name": "EP", "volume": 50, "pan": "auto",
                  "velocity": {"base": 64, "per": 4},
                  "program": 4},
            "2": {"name": "Piano / Flute", "volume": 88, "pan": 0,
                  "velocity": {"base": 52, "per": 4},
                  "rules": [
                      {"duty": 3, "program": 73, "volume": 100, "velocity": {"base": 44, "per": 4}},
                      {"program": 1},
                  ]},
            "3": {"name": "Square bass", "volume": 75, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "program": 81},
            # Kick1 / Snare14 / Snare12 -> sampled kick 36 and solo snare 37 as
            # mus_fuchsia plays them (N06); Snare12 is Snare14 one step louder.
            # Hats stay on the noise voice at the matching clock rate.
            "4": {"name": "Kit + noise hats", "volume": 72, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 88, "gate": 12},
                      "Snare14": {"program": 0, "key": 37, "velocity": 80, "gate": 12},
                      "Snare12": {"program": 0, "key": 37, "velocity": 88, "gate": 12},
                      "Drum28": {"program": 126, "key": 80, "velocity": 84, "gate": 4},
                      "Drum27": {"program": 126, "key": 79, "velocity": 104, "gate": 12},
                  }},
        },
    },
    # Sprout Tower on voicegroup139 (Lavender's): flute as the shakuhachi,
    # harp as the koto, PSG wave drone/bass, Lavender's own Japanese percussion.
    "firered-sprout": {
        "midi_cfg": "-E -R50 -G139 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73, 92]},
        "channels": {
            "1": {"name": "Harp", "volume": 60, "pan": 24,
                  "velocity": {"base": 64, "per": 4},
                  "program": 46},
            "2": {"name": "Flute", "volume": 100, "pan": 0,
                  "velocity": {"base": 40, "per": 4},
                  "program": 73},
            # program 92 here is a two-cycle wave, so it sounds at the written key
            "3": {"name": "Wave bass", "volume": 60, "pan": -16,
                  "velocity": {"base": 110, "per": 0},
                  "program": 92},
            # Triangle2 (two quiet 7-bit ticks) -> atarigane hand gong, program
            # 10 key 60 at velocity 48, exactly as mus_lavender plays it.
            # Snare4 (vol 8 fade 1 hiss) -> kotsuzumi hand drum, kit key 88,
            # Lavender's velocity 52-56 at volume 127 = about 68 at volume 100.
            # Both samples have release 0, so the gate is the full note.
            "4": {"name": "Atarigane / kotsuzumi", "volume": 100, "pan": 0,
                  "drums": {
                      "Triangle2": {"program": 10, "key": 60, "velocity": 48, "gate": 48},
                      "Snare4": {"program": 0, "key": 88, "velocity": 68, "gate": 48},
                  }},
        },
    },
    # Route 36 on voicegroup152 (Route 3's): trumpet lead, strings, PSG square
    # bass, sampled marching snare.
    "firered-route36": {
        "midi_cfg": "-E -R50 -G152 -V086",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [56]},
        "channels": {
            "1": {"name": "Strings", "volume": 56, "pan": -24,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 48, "level_add": 5},
                      {"program": 48},
                  ]},
            "2": {"name": "Trumpet", "volume": 96, "pan": 8,
                  "velocity": {"base": 52, "per": 4},
                  "program": 56},
            "3": {"name": "Square bass", "volume": 80, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "program": 81},
            # Snare9/10/11 are one hiss at volume 9 / 7 / 6: the orchestra snare
            # (kit key 40, what Route 24 uses) at three velocities, well under
            # Route 24's track volume of 119.  HiHat3 (vol 10 fade 2, freq $11 =
            # 131072 Hz clock = gNoiseTable $02 = key 78) stays on the noise voice.
            "4": {"name": "Snare + noise hat", "volume": 80, "pan": 0,
                  "drums": {
                      "Snare9": {"program": 0, "key": 40, "velocity": 96, "gate": 12},
                      "Snare10": {"program": 0, "key": 40, "velocity": 72, "gate": 12},
                      "Snare11": {"program": 0, "key": 40, "velocity": 56, "gate": 12},
                      "HiHat3": {"program": 126, "key": 78, "velocity": 84, "gate": 12},
                  }},
        },
    },
    # Johto gym leader battle on voicegroup155 (mus_vs_gym_leader's): horn /
    # organ lead, EP / strings harmony, PSG square bass.  The Crystal song has
    # three channels and no noise channel, so there is no percussion track.
    "firered-johtogym": {
        "midi_cfg": "-E -R50 -G155 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 5, "min_ticks": 48, "programs": [60]},
        "channels": {
            "1": {"name": "EP / Strings", "volume": 66, "pan": -24,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 48, "volume": 70, "level_add": 6},
                      {"fade_min": 1, "fade_max": 4, "program": 4},
                      {"program": 48, "volume": 70},
                  ]},
            "2": {"name": "Organ / Horn", "volume": 90, "pan": 8,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 60, "level_add": 7},
                      {"fade_min": 1, "fade_max": 4, "program": 17, "volume": 85},
                      {"program": 60},
                  ]},
            "3": {"name": "Square bass", "volume": 84, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "program": 81},
        },
    },
    # Azalea Town on voicegroup138 (Cinnabar's): flute lead, harp arpeggios
    # (Crystal's loud/quiet echo pairs come through as velocity), PSG square
    # bass, sampled kick and snare with noise hats as in Violet City.
    "firered-azalea": {
        "midi_cfg": "-E -R50 -G138 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73]},
        "channels": {
            "1": {"name": "Harp", "volume": 62, "pan": 26,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 46, "level_add": 7},
                      {"program": 46},
                  ]},
            "2": {"name": "Flute", "volume": 100, "pan": -8,
                  "velocity": {"base": 44, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 73, "level_add": 8},
                      {"program": 73},
                  ]},
            "3": {"name": "Square bass", "volume": 78, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "program": 81},
            # Same kit-3 mapping as Violet City, plus Drum20: a volume-1 tick
            # (freq $11 = key 78) kept as a level-1 noise hit rather than dropped.
            "4": {"name": "Kit + noise hats", "volume": 72, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 88, "gate": 12},
                      "Snare14": {"program": 0, "key": 37, "velocity": 80, "gate": 12},
                      "Drum28": {"program": 126, "key": 80, "velocity": 84, "gate": 4},
                      "Drum27": {"program": 126, "key": 79, "velocity": 104, "gate": 12},
                      "Drum20": {"program": 126, "key": 78, "velocity": 24, "gate": 4},
                  }},
        },
    },
    # Union Cave on voicegroup173, arranged like Mt. Moon (piano ostinato and
    # bass, nylon guitar melody, strings for the held section).  Mt. Moon's own
    # voicegroup147 has no noise voices, 173 has the same instruments plus them.
    "firered-unioncave": {
        "midi_cfg": "-E -R50 -G173 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 5, "min_ticks": 48, "programs": [24]},
        "channels": {
            "1": {"name": "Piano / Strings", "volume": 80, "pan": -20,
                  "velocity": {"base": 36, "per": 4},
                  "rules": [
                      {"fade": 0, "program": 48, "volume": 60, "velocity": {"base": 64, "per": 4}},
                      {"program": 1},
                  ]},
            "2": {"name": "Guitar / Strings", "volume": 96, "pan": 16,
                  "velocity": {"base": 52, "per": 4},
                  "rules": [
                      {"fade": 0, "program": 48, "volume": 66, "velocity": {"base": 64, "per": 4}},
                      {"program": 24},
                  ]},
            "3": {"name": "Piano bass", "volume": 84, "pan": 0, "transpose": -12,
                  "velocity": {"base": 36, "per": 4},
                  "program": 1},
            # HiHat2 (vol 10 fade 1, freq $10 = key 79) and HiHat3 (vol 10 fade 2,
            # freq $11 = key 78) -> 15-bit noise at level 3, quieter than Crystal
            # for a cave.  Triangle4 (two 7-bit pings) -> the kit's open triangle,
            # key 81, at about the velocity FireRed gives it (12-40 at volume 94+).
            "4": {"name": "Noise hats + triangle", "volume": 80, "pan": 0,
                  "drums": {
                      "HiHat2": {"program": 126, "key": 79, "velocity": 64, "gate": 4},
                      "HiHat3": {"program": 126, "key": 78, "velocity": 64, "gate": 12},
                      "Triangle4": {"program": 0, "key": 81, "velocity": 44, "gate": 24},
                  }},
        },
    },
    # Dark Cave on voicegroup173: nylon guitar ostinato, low strings, organ
    # melody, fretless bass, sparse kick with a soft noise tick.
    "firered-darkcave": {
        "midi_cfg": "-E -R50 -G173 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [17]},
        "channels": {
            "1": {"name": "Guitar / Strings", "volume": 64, "pan": 24,
                  "velocity": {"base": 60, "per": 4},
                  "rules": [
                      {"fade": 7, "program": 48, "volume": 62},
                      {"program": 24},
                  ]},
            "2": {"name": "Organ", "volume": 92, "pan": -8,
                  "velocity": {"base": 52, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 17, "level_add": 6},
                      {"program": 17},
                  ]},
            "3": {"name": "Bass", "volume": 92, "pan": 0,
                  "velocity": {"base": 64, "per": 4},
                  "program": 35},
            # Kick1 -> sampled kick (key 36); Snare13 (vol 5 fade 1, freq $32 =
            # key 68) stays the soft noise tick it is in Cherrygrove.
            "4": {"name": "Kick + noise tick", "volume": 80, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 92, "gate": 12},
                      "Snare13": {"program": 126, "key": 68, "velocity": 81, "gate": 4},
                  }},
        },
    },
    # Team Rocket battle on voicegroup156 (mus_vs_trainer's): trumpet /
    # overdrive guitar lead, distortion guitar / strings harmony, PSG square
    # bass (program 33, vs_trainer's bass voice).  Three channels in Crystal,
    # no noise channel, so no percussion track.
    "firered-rocketbattle": {
        "midi_cfg": "-E -R50 -G156 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [56, 29]},
        "channels": {
            "1": {"name": "Dist guitar / Strings", "volume": 54, "pan": -24,
                  "velocity": {"base": 72, "per": 4},
                  "rules": [
                      {"fade_min": 1, "fade_max": 5, "program": 62},
                      {"program": 48, "volume": 72, "velocity": {"base": 56, "per": 4}},
                  ]},
            "2": {"name": "Overdrive / Trumpet", "volume": 96, "pan": 8,
                  "velocity": {"base": 56, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 56, "level_add": 7},
                      {"fade_min": 1, "fade_max": 4, "program": 29, "volume": 88},
                      {"program": 56},
                  ]},
            "3": {"name": "Square bass", "volume": 84, "pan": 0,
                  "velocity": {"base": 120, "per": 0},
                  "program": 33},
        },
    },
    # Rival (Silver) battle on voicegroup156 (mus_vs_trainer's): organ riffs /
    # overdrive guitar sustained lead, distortion guitar / strings harmony, PSG
    # square bass (program 33).  Three channels in Crystal, no noise channel,
    # so no percussion track.
    "firered-rivalbattle": {
        "midi_cfg": "-E -R50 -G156 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [29]},
        "channels": {
            "1": {"name": "Dist guitar / Strings", "volume": 54, "pan": -24,
                  "velocity": {"base": 72, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 48, "volume": 72, "level_add": 6,
                       "velocity": {"base": 56, "per": 4}},
                      {"fade_min": 1, "fade_max": 6, "program": 62},
                      {"program": 48, "volume": 72, "velocity": {"base": 56, "per": 4}},
                  ]},
            "2": {"name": "Organ / Overdrive", "volume": 88, "pan": 8,
                  "velocity": {"base": 56, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 29, "level_add": 6},
                      {"fade_min": 1, "fade_max": 4, "program": 17, "volume": 90},
                      {"program": 29},
                  ]},
            "3": {"name": "Square bass", "volume": 84, "pan": 0,
                  "velocity": {"base": 120, "per": 0},
                  "program": 33},
        },
    },
    # Elm's Lab on voicegroup173: Oak's Lab's guitar / bass voices plus a noise hat.
    "firered-elmslab": {
        "midi_cfg": "-E -R50 -G173 -V090",
        "pan_width": 32,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "EP", "volume": 50, "pan": -28,
                  "velocity": {"base": 64, "per": 4},
                  "program": 4},
            "2": {"name": "Guitar", "volume": 96, "pan": 0,
                  "velocity": {"base": 64, "per": 4},
                  "program": 24},
            "3": {"name": "Bass", "volume": 92, "pan": 8, "transpose": -12,
                  "velocity": {"base": 64, "per": 4},
                  "program": 35},
            "4": dict(FIRERED_NOISE_TRACK),
        },
    },
    # Cherrygrove City on voicegroup172 (Vermilion's): flute, EP, PSG wave bass.
    "firered-cherrygrove": {
        "midi_cfg": "-E -R50 -G172 -V090",
        "pan_width": 32,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "EP", "volume": 52, "pan": -26,
                  "velocity": {"base": 64, "per": 4},
                  "program": 4},
            "2": {"name": "Flute", "volume": 100, "pan": 10,
                  "velocity": {"base": 40, "per": 4},
                  "program": 73},
            # program 92 here is a two-cycle wave sample, so it sounds at the
            # written key: no transpose
            "3": {"name": "Wave bass", "volume": 100, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "program": 92},
            "4": dict(FIRERED_NOISE_TRACK),
        },
    },
    # Goldenrod City on voicegroup168 (Celadon's, the other big shopping
    # city): harp for the quick-fading arpeggios, EP for the held comping,
    # flute lead with strings for the long-note second half (Crystal drops the
    # lead to volume 7 there), PSG square bass, Violet City's kit-3 drums.
    "firered-goldenrod": {
        "midi_cfg": "-E -R50 -G168 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73, 48]},
        "channels": {
            "1": {"name": "Harp / EP", "volume": 50, "pan": 26,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade": 1, "program": 46, "volume": 62, "level_add": 3},
                      {"program": 4},
                  ]},
            "2": {"name": "Flute / Strings", "volume": 100, "pan": -8,
                  "velocity": {"base": 44, "per": 4},
                  "rules": [
                      {"if_volume": 7, "program": 48, "volume": 72,
                       "velocity": {"base": 64, "per": 4}},
                      {"program": 73},
                  ]},
            "3": {"name": "Square bass", "volume": 75, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "program": 81},
            "4": {"name": "Kit + noise hats", "volume": 72, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 88, "gate": 12},
                      "Snare14": {"program": 0, "key": 37, "velocity": 80, "gate": 12},
                      "Drum28": {"program": 126, "key": 80, "velocity": 84, "gate": 4},
                      "Drum27": {"program": 126, "key": 79, "velocity": 104, "gate": 12},
                  }},
        },
    },
    # Johto Game Corner on voicegroup161 (Oak's: piano, organ, trumpet, tuba).
    # Crystal's wave channel is a stride piano (bass, then chord tones two and
    # three octaves up), so it is the piano here.  Channel 2 is a trumpet that
    # comps with channel 1 and then takes the tune; its one-frame octave-1 C/F
    # thumps under the stabs become tuba.  Channel 1's stabs are organ, its
    # quiet arpeggio passage piano.  Kit-3 drums as Violet City, plus Kick2
    # (Kick1 two steps louder) on the sampled kick.
    "firered-gamecorner": {
        "midi_cfg": "-E -R50 -G161 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [56]},
        "channels": {
            "1": {"name": "Organ / Piano", "volume": 56, "pan": 26,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"if_volume": 7, "program": 1, "volume": 72, "level_add": 3},
                      {"program": 17},
                  ]},
            "2": {"name": "Trumpet / Tuba", "volume": 88, "pan": -10,
                  "velocity": {"base": 56, "per": 4},
                  "rules": [
                      {"key_max": 47, "program": 58, "volume": 96},
                      {"program": 56},
                  ]},
            "3": {"name": "Stride piano", "volume": 84, "pan": 0,
                  "velocity": {"base": 40, "per": 4},
                  "program": 1},
            "4": {"name": "Kit + noise hats", "volume": 72, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 88, "gate": 12},
                      "Kick2": {"program": 0, "key": 36, "velocity": 100, "gate": 12},
                      "Snare14": {"program": 0, "key": 37, "velocity": 80, "gate": 12},
                      "Snare12": {"program": 0, "key": 37, "velocity": 88, "gate": 12},
                      "Drum27": {"program": 126, "key": 79, "velocity": 104, "gate": 12},
                  }},
        },
    },
}


class ConvertError(Exception):
    pass


def warn(msg: str) -> None:
    print("warning: " + msg, file=sys.stderr)


# --------------------------------------------------------------------------
# Parsing the .asm
# --------------------------------------------------------------------------

def parse_int(tok: str) -> int:
    tok = tok.strip()
    if tok.upper() == "TRUE":
        return 1
    if tok.upper() == "FALSE":
        return 0
    neg = tok.startswith("-")
    if neg:
        tok = tok[1:].strip()
    if tok.startswith("$"):
        v = int(tok[1:], 16)
    elif tok.startswith("%"):
        v = int(tok[1:], 2)
    else:
        v = int(tok)
    return -v if neg else v


def parse_asm(path: str) -> tuple[list[tuple[str, list[str], int, str | None]], dict[str, int]]:
    """Return (commands, labels).  commands = [(op, [raw args], lineno)],
    labels = {full label name: index into commands}.  Local labels (.x) are
    stored as Global.x."""
    cmds, labels = [], {}
    scope = None
    with open(path, encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.split(";", 1)[0].strip()
            if not line:
                continue
            m = re.match(r"^(\.?[A-Za-z_][A-Za-z0-9_]*)::?\s*(.*)$", line)
            if not m:
                # rgbds also accepts a local label with no colon on its own line
                m = re.match(r"^(\.[A-Za-z_][A-Za-z0-9_]*)()$", line)
            if m:
                name = m.group(1)
                if name.startswith("."):
                    if scope is None:
                        raise ConvertError("%s:%d: local label before any global label" % (path, lineno))
                    name = scope + name
                else:
                    scope = name
                labels[name] = len(cmds)
                line = m.group(2).strip()
                if not line:
                    continue
            parts = line.split(None, 1)
            op = parts[0]
            args = [a.strip() for a in parts[1].split(",")] if len(parts) > 1 else []
            cmds.append((op, args, lineno, scope))
    return cmds, labels


def find_songs(cmds: list[tuple[str, list[str], int, str | None]], labels: dict[str, int]) -> dict[str, dict[int, str]]:
    """Return {song label: {channel number: label}} from the headers."""
    songs = {}
    for name, idx in labels.items():
        if "." in name or idx >= len(cmds) or cmds[idx][0] != "channel_count":
            continue
        n = parse_int(cmds[idx][1][0])
        chans = {}
        for op, args, lineno, _ in cmds[idx + 1: idx + 1 + n]:
            if op != "channel":
                raise ConvertError("line %d: expected 'channel' in header of %s" % (lineno, name))
            chans[parse_int(args[0])] = args[1]
        songs[name] = chans
    return songs


def load_drumkits(asm_path: str) -> list[list[str]] | None:
    """Read pokecrystal/audio/drumkits.asm (found relative to the song) and
    return [[names of kit 0], ...], or None if it is not there."""
    p = os.path.join(os.path.dirname(os.path.abspath(asm_path)), "..", "drumkits.asm")
    if not os.path.exists(p):
        return None
    kits, cur = [], None
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.split(";", 1)[0].strip()
            m = re.match(r"^Drumkit(\d+):", line)
            if m:
                cur = []
                kits.append(cur)
                continue
            if re.match(r"^[A-Za-z_0-9]+:", line):
                cur = None if not line.startswith("Drumkit") else cur
                continue
            m = re.match(r"^dw\s+(\w+)", line)
            if m and cur is not None:
                cur.append(m.group(1))
    return kits


# --------------------------------------------------------------------------
# Running one channel
# --------------------------------------------------------------------------

class Note:
    __slots__ = ("start", "dur", "key", "attrs", "drum")

    def __init__(self, start: int, dur: int, key: int, attrs: tuple[int, int, int, tuple[int, int, int], tuple[int, int]], drum: tuple[int | None, int] | None = None) -> None:
        self.start, self.dur, self.key, self.attrs, self.drum = start, dur, key, attrs, drum

    def sig(self, origin: int) -> tuple[int, int, int, tuple[int, int, int, tuple[int, int, int], tuple[int, int]], tuple[int | None, int] | None]:
        return (self.start - origin, self.dur, self.key, self.attrs, self.drum)


class ChannelRun:
    """Interprets one channel.  Produces notes (absolute ticks), tempo changes
    and the loop region [loop_start, loop_end) if the channel loops forever."""

    MAX_STEPS = 2000000

    def __init__(self, cmds: list[tuple[str, list[str], int, str | None]], labels: dict[str, int], chan_no: int, entry_label: str, path: str) -> None:
        self.cmds, self.labels, self.chan, self.path = cmds, labels, chan_no, path
        if entry_label not in labels:
            raise ConvertError("channel %d: label %s not found" % (chan_no, entry_label))
        self.pc = labels[entry_label]
        self.time = 0
        self.notes = []
        self.tempos = []            # (tick, crystal tempo value)
        self.warned = set()
        # channel state
        self.octave = 4             # engine default is whatever was left; 4 is a safe guess
        self.octave_set = False
        self.speed = 12
        self.volume = 15 if chan_no != 3 else 1
        self.fade = 0
        self.duty = 0
        self.vibrato = (0, 0, 0)
        self.pan = (1, 1)
        self.tr_oct = 0
        self.tr_pitch = 0
        self.drumkit = None
        self.call_stack = []
        self.loop_count = 0
        self.loop_start = None
        self.loop_end = None
        self.ended = False
        self.steps = 0
        self.looping = False        # engine's SOUND_LOOPING flag (one counter per channel)
        self.seen = {}
        self.cycle = None

    def err(self, lineno: int, msg: str) -> NoReturn:
        raise ConvertError("%s:%d (channel %d): %s" % (self.path, lineno, self.chan, msg))

    def target(self, name: str, scope: str | None, lineno: int) -> int:
        full = scope + name if name.startswith(".") else name
        if full not in self.labels:
            self.err(lineno, "unknown label %s" % name)
        return self.labels[full]

    def attrs(self) -> tuple[int, int, int, tuple[int, int, int], tuple[int, int]]:
        return (self.duty, self.volume, self.fade, self.vibrato, self.pan)

    def state_key(self) -> tuple[object, ...]:
        return (self.octave, self.speed, self.volume, self.fade, self.duty, self.vibrato,
                self.pan, self.tr_oct, self.tr_pitch, self.drumkit, self.looping,
                self.loop_count, tuple(self.call_stack))

    def jump(self, tgt: int) -> bool:
        """Take a jump.  Returns True when the channel is now provably periodic."""
        self.pc = tgt
        key = (tgt, self.state_key())
        if key in self.seen:
            if self.seen[key] == self.time:
                raise ConvertError("channel %d: endless loop that takes no time" % self.chan)
            self.cycle = (self.seen[key], self.time)
            return True
        self.seen[key] = self.time
        return False

    def run(self) -> str:
        """Play until the channel ends ('end') or is known to repeat ('loop';
        self.cycle = (tick, later tick) with identical state)."""
        while True:
            self.steps += 1
            if self.steps > self.MAX_STEPS:
                raise ConvertError("channel %d: gave up after %d commands (runaway loop?)"
                                   % (self.chan, self.steps))
            if self.pc >= len(self.cmds):
                raise ConvertError("channel %d ran off the end of the file" % self.chan)
            op, a, lineno, scope = self.cmds[self.pc]
            self.pc += 1

            if op == "note":
                if self.chan == 4:
                    self.err(lineno, "'note' on the noise channel (expected drum_note)")
                if a[0] not in PITCHES:
                    self.err(lineno, "unknown pitch %r" % a[0])
                if not self.octave_set:
                    self.err(lineno, "note before any 'octave' command")
                dur = parse_int(a[1]) * self.speed
                key = 24 + 12 * (self.octave - self.tr_oct) + PITCHES[a[0]] - 1 + self.tr_pitch
                if self.chan == 3:
                    key -= 12
                self.notes.append(Note(self.time, dur, key, self.attrs()))
                self.time += dur
            elif op == "drum_note":
                if self.chan != 4:
                    self.err(lineno, "drum_note outside the noise channel")
                dur = parse_int(a[1]) * self.speed
                self.notes.append(Note(self.time, dur, 0, self.attrs(),
                                       drum=(self.drumkit, parse_int(a[0]))))
                self.time += dur
            elif op == "rest":
                self.time += parse_int(a[0]) * self.speed
            elif op == "octave":
                self.octave = parse_int(a[0])
                self.octave_set = True
            elif op == "note_type":
                self.speed = parse_int(a[0])
                if len(a) >= 3:
                    self.volume, self.fade = parse_int(a[1]), parse_int(a[2])
            elif op == "drum_speed":
                self.speed = parse_int(a[0])
            elif op == "volume_envelope":
                self.volume, self.fade = parse_int(a[0]), parse_int(a[1])
            elif op == "duty_cycle":
                self.duty = parse_int(a[0]) & 3
            elif op == "tempo":
                self.tempos.append((self.time, parse_int(a[0])))
            elif op == "volume":
                if (parse_int(a[0]), parse_int(a[1])) != (7, 7):
                    self.note_once("volume", lineno, "master volume other than 7,7 is not reproduced")
            elif op in ("stereo_panning", "force_stereo_panning"):
                self.pan = (1 if parse_int(a[0]) else 0, 1 if parse_int(a[1]) else 0)
            elif op == "vibrato":
                if len(a) >= 3:
                    self.vibrato = (parse_int(a[0]), parse_int(a[1]), parse_int(a[2]))
                else:
                    b = parse_int(a[1])
                    self.vibrato = (parse_int(a[0]), b >> 4, b & 15)
            elif op == "transpose":
                self.tr_oct, self.tr_pitch = parse_int(a[0]), parse_int(a[1])
            elif op == "toggle_noise":
                if a:
                    self.drumkit = parse_int(a[0])
                # without an argument it mutes the channel; kept as "no change"
            elif op == "sound_call":
                if self.call_stack:
                    self.err(lineno, "nested sound_call (the Crystal engine has one return slot)")
                self.call_stack.append(self.pc)
                self.pc = self.target(a[0], scope, lineno)
            elif op == "sound_ret":
                if self.call_stack:
                    self.pc = self.call_stack.pop()
                else:
                    self.ended = True
                    return "end"
            elif op == "sound_jump":
                if self.jump(self.target(a[0], scope, lineno)):
                    return "loop"
            elif op == "sound_loop":
                count = parse_int(a[0])
                tgt = self.target(a[1], scope, lineno)
                if count == 0 and not self.looping:
                    if self.jump(tgt):
                        return "loop"
                else:
                    # Same as the engine (Music_Loop): one counter and one
                    # "looping" flag per channel; the body plays `count` times
                    # in total, and while the flag is set even a count of 0 is
                    # treated as a counted loop.
                    if not self.looping:
                        self.looping = True
                        self.loop_count = count - 1
                    if self.loop_count == 0:
                        self.looping = False
                    else:
                        self.loop_count -= 1
                        if self.jump(tgt):
                            return "loop"
            elif op in IGNORED_WITH_WARNING:
                self.note_once(op, lineno, IGNORED_WITH_WARNING[op])
            else:
                self.err(lineno, "unsupported command '%s %s'" % (op, ", ".join(a)))

    def note_once(self, key: str, lineno: int, msg: str) -> None:
        if key not in self.warned:
            self.warned.add(key)
            warn("%s:%d (channel %d): %s: %s" % (os.path.basename(self.path), lineno, self.chan, key, msg))


def run_channel(cmds: list[tuple[str, list[str], int, str | None]], labels: dict[str, int], chan_no: int, entry: str, path: str) -> ChannelRun:
    """Play a channel and find its loop.  Returns the ChannelRun with
    loop_start/loop_end set (None if the channel ends with sound_ret).

    A channel is periodic once it takes a jump with exactly the same engine
    state (octave, envelope, loop counter, ...) as at an earlier jump to the
    same place; that gives the period.  The loop start is then moved back as
    far as the notes really repeat, which for an ordinary song is the loop
    label itself.  Because the state carries over a jump, a song whose first
    pass differs from later ones simply gets a longer intro."""
    r = ChannelRun(cmds, labels, chan_no, entry, path)
    if r.run() == "end":
        return r
    t_a, t_b = r.cycle
    period = t_b - t_a
    notes = r.notes
    i = len([n for n in notes if n.start < t_a]) - 1
    j = len(notes) - 1
    start = t_a
    while i >= 0 and notes[j].start >= t_a and notes[i].sig(0) == notes[j].sig(period):
        start = notes[i].start
        i -= 1
        j -= 1
    prev_a = notes[i].start + notes[i].dur if i >= 0 else 0
    prev_b = notes[j].start + notes[j].dur - period if j >= 0 else 0
    start = max(0, min(start, max(prev_a, prev_b)))     # also take leading silence
    r.loop_start, r.loop_end = start, start + period
    return r


def extend_channel(r: ChannelRun, until: int, quiet: bool = False) -> list[Note]:
    """Unroll a looping channel's notes so they cover [0, until)."""
    if r.loop_start is None:
        return [n for n in r.notes if n.start < until]
    # r.notes covers intro + (possibly one settling pass) + ... + one body ending at loop_end
    body = [n for n in r.notes if r.loop_start <= n.start < r.loop_end]
    out = [n for n in r.notes if n.start < r.loop_end]
    length = r.loop_end - r.loop_start
    shift = length
    while r.loop_start + shift < until:
        for n in body:
            out.append(Note(n.start + shift, n.dur, n.key, n.attrs, n.drum))
        shift += length
    res = []
    for n in out:
        if n.start >= until:
            continue
        if n.start + n.dur > until:
            if n.drum is None and not quiet:
                warn("channel %d: note at tick %d cut at the loop end" % (r.chan, n.start))
            n = Note(n.start, until - n.start, n.key, n.attrs, n.drum)
        res.append(n)
    return res


# --------------------------------------------------------------------------
# MIDI writing
# --------------------------------------------------------------------------

def vlq(n: int) -> bytes:
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def track_chunk(events: list[tuple[int, int, bytes]] | list[tuple[int, int, int, bytes]]) -> bytes:
    """events: list of (tick, order, bytes).  Sorted by tick then order."""
    events = sorted(events, key=lambda e: e[:-1])
    data = bytearray()
    last = 0
    for e in events:
        tick, payload = e[0], e[-1]
        data += vlq(tick - last) + payload
        last = tick
    data += vlq(0) + b"\xFF\x2F\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + bytes(data)


def meta(kind: int, payload: bytes) -> bytes:
    return bytes([0xFF, kind]) + vlq(len(payload)) + payload


def crystal_bpm(tempo: int) -> float:
    return 60.0 * GB_FPS * 256.0 / (48.0 * tempo)


def clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


def vib_cents(extent: int, key: int, wave: bool) -> float:
    """Peak pitch deviation (cents) of Crystal vibrato `extent` at a note.
    The engine nudges the 11-bit frequency register by about extent/2 either
    way; one register step is 1/(2048-x) of the period."""
    reg_key = key + 12 if wave else key          # wave sounds an octave below its register
    period = 2048.0 - 44.0                        # C at MIDI 36
    period /= 2.0 ** ((reg_key - 36) / 12.0)
    if period < 1:
        period = 1
    return 1731.0 * (extent / 2.0) / period


class TrackBuilder:
    def __init__(self, midi_chan: int, name: str) -> None:
        self.ch = midi_chan
        self.ev = [(0, 0, 0, meta(0x03, name.encode("ascii", "replace")))]
        self.state = {}

    def cc(self, tick: int, num: int, val: int, force: bool = False) -> None:
        val = clamp(int(val), 0, 127)
        if not force and self.state.get(("cc", num)) == val:
            return
        self.state[("cc", num)] = val
        self.ev.append((tick, 2, len(self.ev), bytes([0xB0 | self.ch, num, val])))

    def program(self, tick: int, prog: int, force: bool = False) -> None:
        if not force and self.state.get("prog") == prog:
            return
        self.state["prog"] = prog
        self.ev.append((tick, 1, len(self.ev), bytes([0xC0 | self.ch, prog])))

    def note(self, tick: int, dur: int, key: int, vel: int) -> None:
        self.ev.append((tick, 5, len(self.ev), bytes([0x90 | self.ch, key, vel])))
        self.ev.append((tick + dur, 0, len(self.ev), bytes([0x80 | self.ch, key, 0])))   # offs sort first


def match_rule(rule: Json, note: Note, chan_no: int) -> bool:
    duty, volume, fade, _, _ = note.attrs
    if "duty" in rule and rule["duty"] != duty:
        return False
    if "if_volume" in rule and rule["if_volume"] != volume:
        return False
    if "fade" in rule and rule["fade"] != fade:
        return False
    if "fade_negative" in rule and rule["fade_negative"] != (fade < 0):
        return False
    if "fade_min" in rule and fade < rule["fade_min"]:
        return False
    if "fade_max" in rule and fade > rule["fade_max"]:
        return False
    if "wave" in rule and (chan_no != 3 or rule["wave"] != fade):
        return False
    if "key_min" in rule and note.key < rule["key_min"]:
        return False
    if "key_max" in rule and note.key > rule["key_max"]:
        return False
    return True


def resolve_voice(cfg: Json, note: Note, chan_no: int, drumkits: list[list[str]] | None) -> tuple[int, int, int, int, int | None]:
    """Return (program, key, velocity, volume, gate_ticks or None) for a note."""
    duty, volume, fade, _, _ = note.attrs
    level = WAVE_LEVEL.get(volume, 15) if chan_no == 3 else clamp(volume, 0, 15)
    transpose = cfg.get("transpose", 0)
    track_vol = cfg.get("volume", 100)
    velocity_cfg = cfg.get("velocity", {"base": 64, "per": 4})
    gate = None
    key = note.key

    if note.drum is not None:
        kit, inst = note.drum
        dcfg = cfg.get("drums")
        if dcfg is None:
            raise ConvertError("profile has no 'drums' mapping for channel 4")
        name = None
        if drumkits is not None and kit is not None and kit < len(drumkits) and inst < len(drumkits[kit]):
            name = drumkits[kit][inst]
        entry = dcfg.get(name) if name else None
        if entry is None and name:
            for prefix, val in dcfg.items():
                if prefix != "default" and name.startswith(prefix) and not name[len(prefix):].strip("0123456789"):
                    entry = val
                    break
        if entry is None:
            entry = dcfg.get("default")
        if entry is None:
            raise ConvertError("drum kit %s instrument %d (%s) has no entry in the profile's drum map"
                               % (kit, inst, name or "name unknown: drumkits.asm not found"))
        if entry.get("drop"):
            return 0, 0, 0, track_vol, None
        key = entry["key"]
        if not 0 <= key <= 127:
            raise ConvertError("drum map key %d out of range" % key)
        return entry["program"], key, clamp(entry["velocity"], 1, 127), track_vol, entry.get("gate")
    elif "gb" in cfg:
        g = cfg["gb"]
        if chan_no == 3:
            if not 0 <= fade <= 9:
                raise ConvertError("wave instrument %d has no voice in the gb profile" % fade)
            program = g["wave_base"] + fade
        elif fade < 0:
            program = g["swell_base"] + duty
            level = clamp(level + cfg.get("swell_level_add", 0), 0, 15)
        else:
            program = g["square_base"] + duty * 8 + (fade & 7)
    elif "rules" in cfg:
        for rule in cfg["rules"]:
            if match_rule(rule, note, chan_no):
                program = rule["program"]
                transpose = rule.get("transpose", transpose)
                track_vol = rule.get("volume", track_vol)
                velocity_cfg = rule.get("velocity", velocity_cfg)
                level = clamp(level + rule.get("level_add", 0), 0, 15)
                break
        else:
            raise ConvertError("channel %d: no profile rule matches note (duty %d, volume %d, "
                               "fade %d, key %d)" % (chan_no, duty, volume, fade, note.key))
    elif "program" in cfg:
        program = cfg["program"]
    else:
        raise ConvertError("profile channel %d needs 'program', 'rules' or 'gb'" % chan_no)

    if velocity_cfg == "gb":
        vel = 8 * level + 4
    else:
        vel = velocity_cfg["base"] + velocity_cfg["per"] * level
    vel = clamp(int(round(vel)), 1, 127) if level > 0 else 0
    key += transpose
    if not 0 <= key <= 127:
        raise ConvertError("channel %d: MIDI key %d out of range" % (chan_no, key))
    return program, key, vel, track_vol, gate


def convert(asm_path: str, out_path: str, profile: Json, song: str | None = None, quiet: bool = False) -> dict[str, object]:
    cmds, labels = parse_asm(asm_path)
    songs = find_songs(cmds, labels)
    if not songs:
        raise ConvertError("no song header (channel_count) found in %s" % asm_path)
    if song is None:
        if len(songs) > 1:
            raise ConvertError("several songs in file, pick one with --song: %s" % ", ".join(songs))
        song = next(iter(songs))
    if song not in songs:
        raise ConvertError("song %s not found; available: %s" % (song, ", ".join(songs)))
    chans = songs[song]
    drumkits = load_drumkits(asm_path)

    runs = {}
    for no in sorted(chans):
        if no > 4:
            raise ConvertError("channel %d is a sound-effect channel; only music channels 1-4 are supported" % no)
        runs[no] = run_channel(cmds, labels, no, chans[no], asm_path)

    looping = [r for r in runs.values() if r.loop_start is not None]
    if looping:
        loop_start = max(r.loop_start for r in looping)
        loop_len = 1
        for r in looping:
            loop_len = loop_len * (r.loop_end - r.loop_start) // math.gcd(loop_len, r.loop_end - r.loop_start)
        if loop_len > PPQN * 4 * 2000:
            raise ConvertError("channel loop lengths %s only line up after %d ticks; refusing to unroll"
                               % ([r.loop_end - r.loop_start for r in looping], loop_len))
        # Every channel repeats from loop_start on, so any later tick works as
        # the loop point too.  Take the first one where no pitched note is
        # still sounding, so nothing is cut at the loop end and then missing
        # after the jump back.
        probe = [n for r in looping if r.chan != 4
                 for n in extend_channel(r, loop_start + 2 * loop_len, quiet=True)]
        for cand in [loop_start] + sorted(set(n.start for n in probe
                                               if loop_start < n.start <= loop_start + loop_len)):
            if not any(n.start < cand < n.start + n.dur for n in probe):
                loop_start = cand
                break
        end = loop_start + loop_len
    else:
        loop_start = None
        end = max(r.time for r in runs.values())

    # tempo map (taken from every channel; Crystal tempo is global)
    tempos = sorted(set(t for r in runs.values() for t in r.tempos if t[0] < end))
    if not tempos or tempos[0][0] != 0:
        raise ConvertError("no tempo command at the start of the song")
    if loop_start is not None:
        at_loop = [v for t, v in tempos if t <= loop_start][-1]
        at_end = tempos[-1][1]
        if at_loop != at_end:
            tempos.append((loop_start, at_loop))   # re-assert so the loop restarts at the right tempo
            tempos = sorted(set(tempos))

    if any(n.dur % 2 or n.start % 2 for r in runs.values() for n in r.notes):
        warn("some note times are odd unit counts; mid2agb's 24 clocks/beat will round them")

    # ---- conductor track
    cond = [(0, 0, meta(0x03, song.encode("ascii", "replace")))]
    bar = PPQN * 4
    pickup = (loop_start or 0) % bar
    if pickup and pickup % PPQN == 0:
        cond.append((0, 1, meta(0x58, bytes([pickup // PPQN, 2, 24, 8]))))
        cond.append((pickup, 1, meta(0x58, bytes([4, 2, 24, 8]))))
    else:
        cond.append((0, 1, meta(0x58, bytes([4, 2, 24, 8]))))
    for t, v in tempos:
        # The GBA player stores BPM/2, and mid2agb truncates, so write the
        # nearest even BPM ourselves (125.7 would otherwise become 124).
        even_bpm = max(2, 2 * int(round(crystal_bpm(v) / 2.0)))
        cond.append((t, 2, meta(0x51, struct.pack(">I", 60000000 // even_bpm)[1:])))
    if loop_start is not None:
        cond.append((loop_start, 3, meta(0x06, b"[")))
        cond.append((end, 3, meta(0x06, b"]")))
    else:
        cond.append((end, 3, meta(0x01, b"end")))
    tracks = [track_chunk(cond)]

    bpm0 = crystal_bpm(tempos[0][1])
    report = {"song": song, "tempo": tempos[0][1], "bpm": bpm0, "ppqn": PPQN,
              "loop_start": loop_start, "end": end, "channels": {}}

    for no in sorted(runs):
        if no in profile.get("mute_channels", []):
            continue
        cfg = profile["channels"].get(str(no))
        if cfg is None:
            raise ConvertError("profile has no entry for channel %d" % no)
        r = runs[no]
        notes = extend_channel(r, end)
        tb = TrackBuilder(no - 1, cfg.get("name", "Channel %d" % no))
        pan_width = profile.get("pan_width", 40)
        vib_scale = profile.get("vibrato_scale", 1.0)
        vib_mode = profile.get("vibrato", "lfodl")
        vib_explicit = profile.get("vibrato_explicit", {})
        gate_scale = profile.get("gate_scale", 1.0)
        gate_min = profile.get("gate_min", 12)

        frames_per_tick = 48.0 * tempos[0][1] / 256.0 / PPQN
        clocks_per_frame = bpm0 / 150.0              # m4a: 150 BPM == 1 clock per frame

        def emit_state(tick: int, n: Note, force: bool) -> tuple[int, int, int | None, int]:
            program, key, vel, vol, gate = resolve_voice(cfg, n, no, drumkits)
            tb.program(tick, program, force)
            tb.cc(tick, 7, vol, force)
            pan_cfg = cfg.get("pan", "auto")
            if pan_cfg == "auto":
                left, right = n.attrs[4]
                pan = 0 if left == right else (-pan_width if left else pan_width)
            else:
                pan = pan_cfg
            tb.cc(tick, 10, 64 + pan, force)
            # Vibrato -> the player's own LFO: LFODL is Crystal's per-note
            # delay, LFOS its rate, MOD the depth this note would get on the
            # Game Boy (the register nudge is a bigger pitch change the higher
            # the note).  Notes too short to reach the delay leave MOD alone.
            delay, extent, rate = n.attrs[3]
            if vib_mode == "off":
                pass                                 # no MOD / LFOS / LFODL at all
            elif vib_mode == "explicit":
                # the way FireRed's own songs are written: one fixed LFO speed,
                # no LFODL, MOD switched on part-way through a long note and
                # off again at its end (see the note loop below)
                if force:
                    tb.cc(tick, 0x15, vib_explicit.get("lfos", 44), True)
                    tb.cc(tick, 1, 0, True)
            elif n.drum is not None or extent == 0:
                tb.cc(tick, 1, 0, force)
            else:
                lfos = clamp(int(round(256.0 / (2 * (rate + 1) * clocks_per_frame))), 1, 127)
                tb.cc(tick, 0x15, lfos, force)                                   # LFOS
                tb.cc(tick, 0x1A, clamp(int(round(delay * clocks_per_frame)), 0, 127), force)  # LFODL
                if force or n.dur * frames_per_tick > delay:
                    cents = vib_cents(extent, n.key, no == 3)
                    tb.cc(tick, 1, clamp(int(round(cents / 6.25 * vib_scale)), 0, 127), force)  # MOD
            return key, vel, gate, program

        restated = loop_start is None
        count = 0
        for i, n in enumerate(notes):
            if i == 0 and n.start > 0 and (loop_start is None or n.start < loop_start or loop_start > 0):
                emit_state(0, n, True)               # set the track up at the very start
            if not restated and n.start >= loop_start:
                # the player keeps its state across the jump back, so restate
                # everything right at the loop point
                restated = True
                emit_state(loop_start, n, True)
            key, vel, gate, program = emit_state(n.start, n, False)
            if vel > 0:
                dur = n.dur if gate is None else min(n.dur, gate)
                if gate is None and gate_scale != 1.0 and dur > gate_min:
                    dur = max(gate_min, int(dur * gate_scale) // 2 * 2)
                tb.note(n.start, dur, key, vel)
                count += 1
                if (vib_mode == "explicit" and n.drum is None and n.attrs[3][1]
                        and program in vib_explicit.get("programs", [program])
                        and n.dur >= vib_explicit.get("min_ticks", 48)):
                    on = n.start + max(2, int(round(n.attrs[3][0] * clocks_per_frame)) * 2)
                    if on < n.start + n.dur:
                        tb.cc(on, 1, vib_explicit.get("mod", 5))
                        tb.cc(n.start + n.dur, 1, 0)
        tracks.append(track_chunk(tb.ev))
        report["channels"][no] = {
            "notes": count,
            "loop_start": r.loop_start, "loop_end": r.loop_end,
            "own_loop_len": None if r.loop_start is None else r.loop_end - r.loop_start,
        }

    with open(out_path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQN))
        for t in tracks:
            f.write(t)

    if not quiet:
        print("%s -> %s" % (song, out_path))
        print("  tempo %d -> %.2f BPM, written as %d (PPQN %d, 1 tick = 1 Crystal length*speed unit)"
              % (report["tempo"], bpm0, 2 * int(round(bpm0 / 2.0)), PPQN))
        for no, c in report["channels"].items():
            if c["loop_start"] is None:
                print("  channel %d: %d notes, no loop" % (no, c["notes"]))
            else:
                print("  channel %d: %d notes written, own loop %d..%d ticks (%.2f beats long)"
                      % (no, c["notes"], c["loop_start"], c["loop_end"], c["own_loop_len"] / PPQN))
        if loop_start is not None:
            print("  song loop: ticks %d..%d = beats %.2f..%.2f (loop length %.2f beats, total %.2f beats)"
                  % (loop_start, end, loop_start / PPQN, end / PPQN, (end - loop_start) / PPQN, end / PPQN))
        else:
            print("  no loop; total %.2f beats" % (end / PPQN))
        if "midi_cfg" in profile:
            print("  suggested midi.cfg options: %s" % profile["midi_cfg"])
    return report


# --------------------------------------------------------------------------
# Reading a MIDI back (independent check)
# --------------------------------------------------------------------------

def check_midi(path: str) -> dict[str, object]:
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"MThd":
        raise ConvertError("not a MIDI file")
    hlen, fmt, ntrk, div = struct.unpack(">IHHH", data[4:14])
    pos = 8 + hlen
    print("%s: format %d, %d tracks, %d ticks per quarter" % (path, fmt, ntrk, div))
    loop_a = loop_b = None
    song_end = 0
    for ti in range(ntrk):
        if data[pos:pos + 4] != b"MTrk":
            raise ConvertError("bad track header at %d" % pos)
        (tlen,) = struct.unpack(">I", data[pos + 4:pos + 8])
        p, stop = pos + 8, pos + 8 + tlen
        pos = stop
        tick, status = 0, 0
        name, notes, on, programs, last_off = "", 0, {}, [], 0
        hanging = 0
        while p < stop:
            d = 0
            while True:
                b = data[p]
                p += 1
                d = (d << 7) | (b & 0x7F)
                if not b & 0x80:
                    break
            tick += d
            b = data[p]
            if b == 0xFF:
                kind = data[p + 1]
                p += 2
                ln = 0
                while True:
                    c = data[p]
                    p += 1
                    ln = (ln << 7) | (c & 0x7F)
                    if not c & 0x80:
                        break
                payload = data[p:p + ln]
                p += ln
                if kind == 0x03:
                    name = payload.decode("ascii", "replace")
                elif kind in (1, 6) and payload == b"[":
                    loop_a = tick
                elif kind in (1, 6) and payload == b"]":
                    loop_b = tick
                elif kind == 0x51:
                    us = int.from_bytes(payload, "big")
                    print("  tempo at tick %d: %d us/quarter = %.2f BPM" % (tick, us, 60000000.0 / us))
                elif kind == 0x58:
                    print("  time signature at tick %d: %d/%d" % (tick, payload[0], 1 << payload[1]))
                elif kind == 0x2F:
                    song_end = max(song_end, tick)
                continue
            if b in (0xF0, 0xF7):
                raise ConvertError("sysex not expected")
            if b & 0x80:
                status = b
                p += 1
            hi = status & 0xF0
            if hi in (0xC0, 0xD0):
                if hi == 0xC0:
                    programs.append(data[p])
                p += 1
            else:
                k, v = data[p], data[p + 1]
                p += 2
                if hi == 0x90 and v > 0:
                    if k in on:
                        hanging += 1
                    on[k] = tick
                    notes += 1
                elif hi == 0x80 or (hi == 0x90 and v == 0):
                    on.pop(k, None)
                    last_off = max(last_off, tick)
        uniq = []
        for pr in programs:
            if pr not in uniq:
                uniq.append(pr)
        print("  track %d %-18s notes %4d  programs %s  last note-off tick %d%s%s"
              % (ti, repr(name), notes, uniq, last_off,
                 "  UNFINISHED NOTES %d" % len(on) if on else "",
                 "  OVERLAPPING SAME-KEY NOTES %d" % hanging if hanging else ""))
    print("  total length: %d ticks = %.2f beats" % (song_end, song_end / div))
    if loop_a is not None and loop_b is not None:
        print("  loop: '[' at tick %d (beat %.2f), ']' at tick %d (beat %.2f), loop length %.2f beats"
              % (loop_a, loop_a / div, loop_b, loop_b / div, (loop_b - loop_a) / div))
    else:
        print("  loop: none")
    return {"div": div, "end": song_end, "loop": (loop_a, loop_b)}


def cmd_music(argv: Sequence[str] = ()) -> int:
    """Convert a pokecrystal music .asm file to a Standard MIDI File for mid2agb.

    Usage:
    crystal_music_to_midi.py SONG.asm OUT.mid --profile gb|firered|FILE.json
                             [--song Music_Label] [--report]
    crystal_music_to_midi.py --check OUT.mid      (parse a MIDI back, print stats)

    Only the Python standard library is used; the MIDI bytes are written by hand.

    Timing model
    ------------
    Crystal: a note lasts  length * speed * tempo / 256  video frames, where
    `speed` is the first argument of note_type / drum_speed and `tempo` the
    argument of the tempo command.  A quarter note is 48 "units" (length*speed,
    e.g. length 4 at speed 12), so with PPQN = 48 one MIDI tick is exactly one
    unit and nothing is rounded.  BPM = 60 * 59.7275 * 256 / (48 * tempo)
    = 19113.6 / tempo (the docs' 19200 / tempo assumes 60.0 fps).
    mid2agb rescales to 24 clocks per quarter and stores tempo as BPM/2, so the
    converter writes the nearest even BPM into the MIDI.

    Pitch model
    -----------
    Crystal's FrequencyTable row 1 (C_ = $F82C) is register 44 -> 65.4 Hz = MIDI 36
    and `octave n` shifts it up n-1 octaves, so on the square channels
    midi = 24 + 12 * octave + (pitch - 1)        (C_ = 1 ... B_ = 12)
    The wave channel plays the same register one octave lower (32-step wave).
    The converter always works in sounding pitch; a profile can transpose a part
    (the "gb" profile adds 12 back on the wave channel because the GBA's PSG wave
    channel has the same one-octave drop built in, which makes the frequency
    registers identical to Crystal's).

    Profiles
    --------
    A profile says how each Crystal channel becomes a MIDI track.  See PROFILES
    below; a JSON file with the same structure can be passed instead of a name.
    Per channel:
    name       track name
    volume     CC7 (0-127)
    pan        CC10 offset from centre (-64..63), or "auto" to follow the
               song's stereo_panning commands scaled by profile["pan_width"]
    transpose  semitones added to every note
    velocity   {"base": b, "per": p}  -> velocity = b + p * level, where level
               is the Crystal volume as a 0-15 nibble (wave channel volumes
               1/2/3 count as 15/8/4);  or "gb" -> 8 * level + 4, which makes
               the GBA PSG envelope start at exactly that nibble when the
               track volume and the song master volume are both 127
    program    fixed MIDI program, or
    gb         {"square_base": n, "swell_base": n} / {"wave_base": n}: pick the
               program from duty cycle + envelope (see voicegroup191), or
    rules      list of dicts; the first one whose conditions all match a note
               wins.  Conditions: duty, if_volume, fade, fade_min, fade_max,
               fade_negative, wave,
               key_min, key_max (sounding MIDI key before transpose).
               Results: program, transpose, volume, velocity, level_add.
    drums      (noise channel) {drum name from drumkits.asm: {"program", "key",
               "velocity", "gate" (ticks)} or {"drop": true}}; an exact name
               wins over a name-prefix entry ("Snare"), then "default".  With
               no match the conversion stops rather than guessing.
    """
    ap = argparse.ArgumentParser(prog='tools/tbd.py music', description=cmd_music.__doc__.split("\n\n")[0])
    ap.add_argument("input", nargs="?")
    ap.add_argument("output", nargs="?")
    ap.add_argument("--profile", default="gb",
                    help="one of: %s; or a JSON file" % ", ".join(sorted(PROFILES)))
    ap.add_argument("--song", help="song header label if the file holds several")
    ap.add_argument("--check", metavar="MID", help="parse a MIDI file back and print stats")
    args = ap.parse_args(argv)
    try:
        if args.check:
            check_midi(args.check)
            return 0
        if not args.input or not args.output:
            ap.error("input .asm and output .mid are required")
        if args.profile in PROFILES:
            profile = PROFILES[args.profile]
        elif os.path.exists(args.profile):
            with open(args.profile, encoding="utf-8") as f:
                profile = json.load(f)
        else:
            ap.error("unknown profile %r" % args.profile)
        convert(args.input, args.output, profile, args.song)
    except ConvertError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------------------------------------
# Command tables (after every function they name)

# Subcommands that hand their arguments straight to a tool function.
PASSTHROUGH = {
    'encounters': cmd_encounters,
    'render': cmd_render,
    'render-crystal': cmd_render_crystal,
    'metatiles': cmd_metatiles,
    'seams': cmd_seams,
    'music': cmd_music,
}

# `gen NAME` generators, in `gen all` order: tilesets first, then maps, then art.
GENERATORS = {
    'tower_tiles': gen_tower_tiles,
    'ruins_tiles': gen_ruins_tiles,
    'new_bark_town': gen_new_bark_town,
    'route29': gen_route29,
    'route30': gen_route30,
    'route31': gen_route31,
    'route32': gen_route32,
    'route33': gen_route33,
    'route46': gen_route46,
    'cherrygrove': gen_cherrygrove,
    'violet': gen_violet,
    'violet_gym': gen_violet_gym,
    'azalea': gen_azalea,
    'azalea_gym': gen_azalea_gym,
    'sprout_tower': gen_sprout_tower,
    'slowpoke_well': gen_slowpoke_well,
    'union_cave': gen_union_cave,
    'ruins_of_alph': gen_ruins_of_alph,
    'ilex_forest': gen_ilex_forest,
    'route34': gen_route34,
    'goldenrod': gen_goldenrod,
    'goldenrod_gym': gen_goldenrod_gym,
    'goldenrod_game_corner': gen_goldenrod_game_corner,
    'prof_elm_sprite': gen_prof_elm_sprite,
    'rival_sprites': gen_rival_sprites,
    'falkner_sprite': gen_falkner_sprite,
    'bugsy_sprite': gen_bugsy_sprite,
    'farfetchd_sprite': gen_farfetchd_sprite,
    'whitney_sprite': gen_whitney_sprite,
    'unown_puzzle_art': gen_unown_puzzle_art,
    'unown_puzzle_ui': gen_unown_puzzle_ui,
}
GEN_ORDER = list(GENERATORS)
GEN_ALL_ARGS = {'ruins_of_alph': ['--events']}

if __name__ != '__main__':
    raise ImportError('tools/tbd.py is a program, not a module (inside `tbd.py py`, `import tbd` works)')
sys.exit(main(sys.argv[1:]))

