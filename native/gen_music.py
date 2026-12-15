#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.5"]
# ///
"""HeartGold's arrangements of the songs the ROM hack took from Crystal, for the native game.

    native/gen_music.py [NAME ...] [--force] [--jobs N]
        writes native/mod/music/NAME_intro.wav and NAME_loop.wav (out of Git: 229 MB for the 25 songs)
        and native/mod/data/music.lua (the table the mod reads), and prints the coverage

Every song the ROM hack added is one of Crystal's on FireRed's instruments (ADR 0002). HeartGold
has its own arrangement of each; recomp/sdat.py renders them from the sound archive of the
pokeheartgold reference. The mod replaces a song by its number while START > BGM says HeartGold,
so maps, battles and scripts that start it by number all get the other arrangement.
FireRed's own songs are never replaced.

Which sequence: for a place, the one HeartGold's map header gives the map the song is named
after (checked here against pokeheartgold/src/data/map_headers.h); for a battle or encounter
theme, by name. A song is rendered once and kept; NAME or --force renders again.

Checks printed with each song:
  seam    the second after the loop file's end, as the song really goes on, against the loop
          file's first second (1.000: repeating the file is the song)
  notes   how alike the two arrangements' use of the twelve pitch classes is (the ROM hack's
          MIDI against HeartGold's sequence, both as note lengths; 1.00 identical), and at which
          transposition they are most alike (0 = the same key)
"""
import argparse
import importlib.util
import json
import os
import re
import struct
import sys
import time
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'pokeTBD')
HG = os.path.join(ROOT, 'pokeheartgold')
OUT = os.path.join(ROOT, 'native', 'mod', 'music')
DATA = os.path.join(ROOT, 'native', 'mod', 'data', 'music.lua')
RATE = 32000   # a DS mixes at 32768 Hz: nothing above that is in the source
# The engine plays a mod's song file at 0.7 of full volume. This level puts it beside the
# engine's own music (measured in the experiment: recomp/export_music.py).
LEVEL = 0.09
# The ROM hack's song -> (HeartGold's sequence, the HeartGold map whose header names it, or None
# for a theme no map plays). In the order of the journey.
SONGS = {
    'MUS_NEW_BARK_TOWN': ('SEQ_GS_T_WAKABA', 'NEW_BARK'),
    'MUS_ROUTE29': ('SEQ_GS_R_1_29', 'ROUTE_29'),
    'MUS_ELMS_LAB': ('SEQ_GS_UTSUGI_RABO', 'NEW_BARK_ELMS_LAB_1F'),
    'MUS_CHERRYGROVE_CITY': ('SEQ_GS_C_YOSHINO', 'CHERRYGROVE'),
    'MUS_ROUTE30': ('SEQ_GS_R_1_30', 'ROUTE_30'),
    'MUS_ENCOUNTER_JOHTO_RIVAL': ('SEQ_GS_E_RIVAL1', None),
    'MUS_VS_JOHTO_RIVAL': ('SEQ_GS_VS_RIVAL', None),
    'MUS_VIOLET_CITY': ('SEQ_GS_C_KIKYOU', 'VIOLET'),
    'MUS_SPROUT_TOWER': ('SEQ_GS_TO_MADATSUBOMI1', 'SPROUT_TOWER_1F'),
    'MUS_VS_JOHTO_GYM_LEADER': ('SEQ_GS_VS_GYMREADER', None),
    'MUS_UNION_CAVE': ('SEQ_GS_D_CHIKATSUURO', 'UNION_CAVE_1F'),
    'MUS_AZALEA_TOWN': ('SEQ_GS_T_HIWADA', 'AZALEA'),
    'MUS_DARK_CAVE': ('SEQ_GS_D_KOORINONUKE', 'DARK_CAVE_ROUTE_31_SIDE'),
    'MUS_VS_JOHTO_ROCKET': ('SEQ_GS_VS_ROCKET', None),
    'MUS_ROUTE36': ('SEQ_GS_R_5_34', 'ROUTE_36'),
    'MUS_GOLDENROD_CITY': ('SEQ_GS_C_KOGANE', 'GOLDENROD'),
    'MUS_GAME_CORNER_JOHTO': ('SEQ_GS_GAME', 'GOLDENROD_GAME_CORNER'),
    'MUS_NATIONAL_PARK': ('SEQ_GS_D_KOUEN', 'NATIONAL_PARK'),
    'MUS_BUG_CATCHING_CONTEST': ('SEQ_GS_TAIKAI', None),
    'MUS_ECRUTEAK_CITY': ('SEQ_GS_C_ENJU', 'ECRUTEAK'),
    'MUS_BURNED_TOWER': ('SEQ_GS_TO_YAKETA', 'BURNED_TOWER_1F'),
    'MUS_DANCING_HALL': ('SEQ_GS_KABURENJOU', 'ECRUTEAK_DANCE_THEATER'),
    'MUS_LIGHTHOUSE': ('SEQ_GS_TO_TOUDAI', 'OLIVINE_LIGHTHOUSE_1F'),
    'MUS_ROUTE26': ('SEQ_GS_R_1_26', 'ROUTE_26'),
    'MUS_VS_JOHTO_CHAMPION': ('SEQ_GS_VS_CHAMP', None),
}


def read(*path: str) -> str:
    with open(os.path.join(*path), encoding='utf-8') as f:
        return f.read()


def renderer():
    """recomp/sdat.py as a module (it is a program; its functions are what is wanted)."""
    spec = importlib.util.spec_from_file_location('sdat', os.path.join(ROOT, 'recomp', 'sdat.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_wav(path: str, sound: np.ndarray) -> None:
    with wave.open(path, 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(sound, -1, 1) * 32767).astype('<i2').tobytes())


def read_wav(path: str) -> np.ndarray:
    with wave.open(path, 'rb') as f:
        assert f.getsampwidth() == 2 and f.getnchannels() == 2 and f.getframerate() == RATE, path
        return np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').reshape(-1, 2) / 32768


def midi_classes(path: str) -> np.ndarray:
    """Ticks sounded on each of the twelve pitch classes in a MIDI file (all tracks)."""
    with open(path, 'rb') as f:
        data = f.read()
    classes, at = np.zeros(12), 14
    while at < len(data):
        assert data[at:at + 4] == b'MTrk', path
        end = at + 8 + struct.unpack_from('>I', data, at + 4)[0]
        at += 8
        tick, status, sounding = 0, 0, {}
        while at < end:
            delta = 0
            while True:
                byte = data[at]; at += 1
                delta = delta << 7 | byte & 0x7F
                if byte < 0x80:
                    break
            tick += delta
            if data[at] >= 0x80:
                status = data[at]; at += 1
            kind = status & 0xF0
            if status == 0xFF:  # meta: type, length, payload
                length = data[at + 1]
                assert length < 0x80, path
                at += 2 + length
            elif kind in (0x80, 0x90):
                key, velocity = data[at], data[at + 1]
                at += 2
                held = (status & 0x0F, key)
                if kind == 0x90 and velocity > 0:
                    sounding.setdefault(held, tick)
                elif held in sounding:
                    classes[key % 12] += tick - sounding.pop(held)
            else:
                at += 1 if kind in (0xC0, 0xD0) else 2
    return classes


def sequence_classes(sdat, number: int) -> np.ndarray:
    """The same for a HeartGold sequence: ticks of note length on each pitch class, one pass."""
    classes = np.zeros(12)

    class Listener(sdat.Player):
        def note_on(self, tr, key, velocity, length):
            classes[min(max(key + tr.transpose, 0), 127) % 12] += length

    player = Listener(sdat.Sdat(), number, audio=False)
    start, length = sdat.measure(player.sdat, number)
    player.run(until=(start or 0) + length)
    return classes


def alike(a: np.ndarray, b: np.ndarray) -> tuple[float, int, float]:
    """(how alike at the same key, the transposition at which they are most alike, how alike there)."""
    def cosine(x, y):
        return float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) or 1))
    scores = [cosine(a, np.roll(b, shift)) for shift in range(12)]
    best = int(np.argmax(scores))
    return scores[0], best if best <= 6 else best - 12, scores[best]


def loop_times(sdat, archive, number: int) -> tuple[float, float, float] | None:
    """(where the loop begins, when the song first jumps back, when it jumps back again), in
    seconds; None for a song that ends. The first pass can be longer or shorter than the later
    ones (a tempo set late in the loop still holds when the song jumps back: Violet City's
    first pass is 0.4 s shorter), so the length that repeats is the second pass's."""
    player = sdat.Player(archive, number, audio=False)
    player.run(stop_at_loop=True)
    if not player.loop():
        return None
    start, first = player.loop()
    player = sdat.Player(archive, number, audio=False)
    player.run(until=start + 3.5 * first + 5)
    track = next(tr for _, tr in sorted(player.tracks.items()) if tr.jumps)
    jumps = [time for time, _ in track.jumps]
    assert len(jumps) >= 3 and abs((jumps[2] - jumps[1]) - (jumps[1] - jumps[0])) < 0.005, jumps  # steady from pass 2 on
    return start, jumps[0], jumps[1]


def render_one(name: str) -> dict:
    """Render one song to its two files and measure it. Runs in its own process."""
    started = time.time()
    sdat = renderer()
    archive = sdat.Sdat()
    number = archive.find(SONGS[name][0])
    times = loop_times(sdat, archive, number)
    player = sdat.Player(archive, number, RATE)
    out = {'name': name}
    if times is None:
        sound = player.run()
        parts = {'intro': sound}
        out |= {'loop': 0.0, 'intro': len(sound) / RATE, 'seam': None, 'first': 0.0}
    else:
        start, again, third = (round(t * RATE) for t in times)
        sound = player.run(until=times[2] + 1.0)
        loop, after = sound[again:third], sound[third:third + RATE]
        # The loop file is the second pass: it begins with the last notes of the loop still
        # ringing, which is what repeats without a seam. The intro is everything before it that
        # is not the same as the loop: the opening alone when the first pass is as long as the
        # second, the opening and the first pass otherwise. A loop from the very first tick
        # has its first pass (from silence) as the intro.
        same = abs((again - start) - (third - again)) <= RATE // 500
        parts = {'intro': sound[:start] if same and start else sound[:again], 'loop': loop}
        seam = float(np.corrcoef(loop[:len(after)].ravel(), after.ravel())[0, 1])
        out |= {'loop': len(loop) / RATE, 'intro': len(parts['intro']) / RATE, 'seam': seam,
                'first': (again - start) / RATE}
    out |= {'stolen': player.stolen, 'dropped': player.dropped}
    level = float(np.sqrt(np.mean(np.square(np.concatenate(list(parts.values())), dtype=np.float64))))
    peak = max(float(np.abs(p).max()) for p in parts.values())
    gain = min(LEVEL / level, 0.98 / peak)
    for part, samples in parts.items():
        write_wav(os.path.join(OUT, f'{name}_{part}.wav'), samples * gain)
    if 'loop' not in parts and os.path.exists(os.path.join(OUT, f'{name}_loop.wav')):
        os.remove(os.path.join(OUT, f'{name}_loop.wav'))
    out |= {'rms': level * gain, 'peak': peak * gain, 'took': time.time() - started}
    with open(os.path.join(OUT, f'{name}.json'), 'w') as f:
        json.dump(out, f)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('names', nargs='*', help='songs to render again (MUS_ROUTE29); default: those not yet rendered')
    parser.add_argument('--force', action='store_true', help='render every song again')
    parser.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = parser.parse_args()
    started = time.time()
    os.makedirs(OUT, exist_ok=True)
    ids = {name: int(value) for name, value in re.findall(r'#define (MUS_\w+)\s+(\d+)', read(GAME, 'include/constants/songs.h'))}
    headers = dict(re.findall(r'\[MAP_(\w+)\] = \{.*?\.dayMusicId = (\w+),', read(HG, 'src/data/map_headers.h'), re.S))
    nights = dict(re.findall(r'\[MAP_(\w+)\] = \{.*?\.nightMusicId = (\w+),', read(HG, 'src/data/map_headers.h'), re.S))
    for name, (sequence, hg_map) in SONGS.items():
        assert name in ids, name
        assert os.path.exists(os.path.join(GAME, 'sound/songs/midi', name.lower() + '.mid')), name
        if hg_map:  # the header is the evidence; HeartGold never plays another song there at night
            assert headers[hg_map] == sequence == nights[hg_map], (name, hg_map, headers[hg_map], nights[hg_map])
    unknown = [n for n in args.names if n not in SONGS]
    assert not unknown, f'not songs of the ROM hack: {unknown}'
    todo = [name for name in SONGS if args.force or name in args.names
            or not os.path.exists(os.path.join(OUT, f'{name}.json'))]
    if todo:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            for result in pool.map(render_one, todo):
                print(f'rendered {result["name"]} in {result["took"]:.0f} s', flush=True)

    sdat = renderer()
    archive = sdat.Sdat()
    rows = []
    for name, (sequence, hg_map) in SONGS.items():
        with open(os.path.join(OUT, f'{name}.json')) as f:
            info = json.load(f)
        for part in ('intro', 'loop') if info['loop'] else ('intro',):  # the files decode and are what was measured
            assert abs(len(read_wav(os.path.join(OUT, f'{name}_{part}.wav'))) / RATE - info[part]) < 0.01, (name, part)
        same, shift, best = alike(midi_classes(os.path.join(GAME, 'sound/songs/midi', name.lower() + '.mid')),
                                  sequence_classes(sdat, archive.find(sequence)))
        rows.append((name, sequence, hg_map, info, same, shift, best))
    with open(DATA, 'w', encoding='utf-8') as f:
        f.write('-- Written by native/gen_music.py. Do not edit.\n')
        f.write('-- The ROM hack\'s songs that have a HeartGold arrangement: number, name, HeartGold\'s sequence,\n')
        f.write('-- whether it loops. The sound is in music/NAME_intro.wav and NAME_loop.wav (made by the generator).\nreturn {\n')
        for name, sequence, _, info, *_ in rows:
            f.write(f'  {{ id = {ids[name]}, name = "{name}", sequence = "{sequence}", loops = {"true" if info["loop"] else "false"} }},\n')
        f.write('}\n')
    print(f'{"no.":>4} {"ROM hack song":<26} {"HeartGold sequence":<24} {"from map header":<24} {"intro":>6} {"loop":>6} '
          f'{"seam":>6} {"RMS":>6} {"peak":>5} {"notes":>5} {"key":>4}')
    for name, sequence, hg_map, info, same, shift, best in rows:
        seam = f'{info["seam"]:.3f}' if info['seam'] is not None else '-'
        print(f'{ids[name]:4} {name:<26} {sequence:<24} {hg_map or "(by name)":<24} {info["intro"]:6.1f} {info["loop"]:6.1f} '
              f'{seam:>6} {info["rms"]:6.3f} {info["peak"]:5.2f} {same:5.2f} {shift:+4d}' + (f' ({best:.2f})' if shift else ''))
    size = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith('.wav'))
    print(f'{len(rows)} songs, {size / 1e6:.0f} MB in {os.path.relpath(OUT, ROOT)}; rendered {len(todo)} now; {time.time() - started:.0f} s')


if __name__ == '__main__':
    main()
