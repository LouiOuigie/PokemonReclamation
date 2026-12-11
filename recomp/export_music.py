#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.5"]
# ///
"""Record the ROM hack's Johto songs for the native mod.

    recomp/export_music.py           writes recomp/mod/music/NAME_intro.wav and NAME_loop.wav,
                                     and hgss_NAME_intro.wav and hgss_NAME_loop.wav

The engine plays a mod's song from audio files, not from GBA song data, so each song is
recorded from the ROM hack itself in the headless emulator (three minutes on its map), the
length of its loop is measured from the recording, and it is cut into the part played once
and the part that repeats. The files are large and can be made again, so they stay out of Git.
Needs a built debug ROM in roms/ (any one: the song's map is reached with `warp`).
"""
import os
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, '.tbd', 'music')
OUT = os.path.join(ROOT, 'recomp', 'mod', 'music')
ROM = 'violetcity'
RATE = 48000
FRAMES = 10800  # three minutes of game time
# The engine plays a mod's song file at 0.7 of full volume, which left these songs about half as
# loud as its own music (measured in a recorded clip: RMS 0.037 against 0.08). Doubled here.
GAIN = 2.0
# song -> where it plays in the ROM hack
SONGS = {'new_bark_town': 'NewBarkTown 6 8', 'route29': 'Route29 50 12'}


def record(name: str, place: str) -> np.ndarray:
    raw = os.path.join(WORK, name)
    if not os.path.exists(raw + '.pcm'):
        subprocess.check_call([os.path.join(ROOT, 'tools', 'tbd.py'), 'emu', 'run', ROM, 'boot', f'warp {place}',
                               'frames 30', f'record {raw} 600', f'frames {FRAMES}', 'record stop', '--no-save'],
                              stdout=subprocess.DEVNULL)
    return np.fromfile(raw + '.pcm', dtype='<i2').reshape(-1, 2)


def loop_length(sound: np.ndarray) -> int:
    """The song's period in samples: the shift at which the recording best matches itself."""
    mono = sound.astype(np.float64).mean(axis=1)
    # Coarse: the loudness curve at 100 values a second, compared with itself shifted 15 to 80 s.
    step = RATE // 100
    loud = np.abs(mono[:len(mono) // step * step]).reshape(-1, step).mean(axis=1)
    loud = loud[3000:] - loud[3000:].mean()  # skip the first 30 s: a song may open with a part played once
    scores = {lag: float(np.dot(loud[:-lag], loud[lag:]) / (len(loud) - lag)) for lag in range(1500, 8000)}
    coarse = max(scores, key=scores.get) * step
    # Fine: five seconds of samples from the middle, slid around the coarse answer.
    start, length = 60 * RATE, 5 * RATE
    piece = mono[start:start + length]
    best = max(range(coarse - 2 * step, coarse + 2 * step),
               key=lambda lag: float(np.dot(piece, mono[start + lag:start + lag + length])))
    return best


def write(path: str, sound: np.ndarray) -> None:
    with wave.open(path, 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(np.clip(sound * GAIN, -32768, 32767).astype('<i2').tobytes())


def main() -> None:
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, place in SONGS.items():
        sound = record(name, place)
        period = loop_length(sound)
        assert 2 * period + RATE < len(sound), f'{name}: the recording is too short for two loops of {period / RATE:.1f} s'
        # The first pass may hold an opening that is played once; the second pass is pure loop.
        write(os.path.join(OUT, f'{name}_intro.wav'), sound[:period])
        write(os.path.join(OUT, f'{name}_loop.wav'), sound[period:2 * period])
        a, b = sound[period:period + RATE].astype(float).ravel(), sound[2 * period:2 * period + RATE].astype(float).ravel()
        match = float(np.corrcoef(a, b)[0, 1])
        print(f'{name}: loop {period / RATE:.2f} s; the second and third pass match {match:.3f} (1.000 is identical)')


# song -> HeartGold's sequence for the same place (pokeheartgold/src/data/map_headers.h)
HGSS = {'new_bark_town': 'SEQ_GS_T_WAKABA', 'route29': 'SEQ_GS_R_1_29'}


def heartgold() -> None:
    """HeartGold's own arrangement of each song, rendered by recomp/sdat.py from the sound archive
    in the pokeheartgold reference and matched in loudness to the ROM hack's recording."""
    for name, sequence in HGSS.items():
        ours = [os.path.join(OUT, f'{name}_{part}.wav') for part in ('intro', 'loop')]
        subprocess.check_call([os.path.join(ROOT, 'recomp', 'sdat.py'), 'render', sequence,
                               os.path.join(OUT, f'hgss_{name}'), '--match', *ours])


if __name__ == '__main__':
    main()
    heartgold()
