#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = ["numpy==2.3.5"]
# ///
"""The soundtrack of a clip, from what recomp/drivers/rec.lua wrote beside its frames.

    recomp/mix.py FRAMES_DIR      writes FRAMES_DIR/audio.pcm and prints, second by
                                  second, the map, the loudness and what was playing

rec.lua noted, for every recorded game frame, the clock and which sounds were playing
at which sample (audio.log), and saved the samples (audio-*.raw, or the mod's wav
files where they are). Here each sound is laid along that clock from where it was
heard to be, and the clock is then read off at the video's pace: a picture every two
GBA frames, the sound that belonged to each game frame under its picture.
audio.pcm is 16-bit stereo at 48000 Hz and exactly as long as the pictures.
"""
import os
import sys
import wave

import numpy as np

RATE = 48000
GBA_FRAME = 280896 / 16777216  # seconds
# OpenAL Soft plays a one-channel Source in the middle at this gain on each side.
MONO = 2 ** -0.5
# A Source reports its place to about 10 ms (stream Sources in steps of 512 samples);
# a bigger disagreement with the clock means it was restarted or moved.
JUMP = 0.05


def read_log(folder):
    sources, frames = {}, []
    for line in open(os.path.join(folder, 'audio.log')):
        word, _, rest = line.rstrip('\n').partition(' ')
        if word == 'source':
            number, kind, rest = rest.split(' ', 2)
            if kind == 'file':  # the path may have spaces
                sources[int(number)] = {'file': rest}
            else:
                name, rate, bits, channels, *first = rest.split()
                sources[int(number)] = {'raw': name, 'rate': int(rate), 'bits': int(bits),
                                        'channels': int(channels), 'first': int(first[0]) if first else 0}
        elif word == 'frame':
            update, clock, picture, place = rest.split(' ', 3)
            frames.append({'update': int(update), 'clock': float(clock), 'map': place,
                           'picture': None if picture == '-' else int(picture), 'plays': []})
        elif word == 'play':
            number, sample, volume, pitch, looping = rest.split()
            frames[-1]['plays'].append((int(number), int(sample), float(volume), float(pitch), looping == '1'))
    return sources, frames


def samples_of(folder, source):
    """(float stereo samples, rate, place in the Source's stream of the first one)"""
    if 'file' in source:
        with wave.open(source['file']) as f:  # the mod's songs are wav files
            assert f.getsampwidth() == 2, source['file']
            data = np.frombuffer(f.readframes(f.getnframes()), '<i2').reshape(-1, f.getnchannels()) / 32768
            rate, first = f.getframerate(), 0
    else:
        raw = np.fromfile(os.path.join(folder, source['raw']), '<i2' if source['bits'] == 16 else 'u1')
        data = raw / 32768 if source['bits'] == 16 else (raw - 128.0) / 128
        data = data.reshape(-1, source['channels'])
        rate, first = source['rate'], source['first']
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1) * MONO
    return data, rate, first


def video_clock(frames, pictures):
    """For every sample of the soundtrack, the clock time whose sound belongs there.

    Each picture has its time in the video and the clock of the frame it shows;
    between pictures the clock is read evenly. The game keeps to 60 frames a second
    and the video to the GBA's 59.73, so the sound comes out 0.5 % slow, as the
    pictures do; a frame that took long (a map loading) is evened out with it.
    Where the driver left game frames unrecorded (L.clipPause, L.shot) the clock jumps.
    """
    points, cut = [], False  # (video time, clock, starts a stretch)
    for i, frame in enumerate(frames):
        cut = cut or (i > 0 and frame['update'] - frames[i - 1]['update'] > 1)
        if frame['picture']:
            points.append(((frame['picture'] - 1) * 2 * GBA_FRAME, frame['clock'], cut or not points))
            cut = False
    at = np.arange(round(pictures * 2 * GBA_FRAME * RATE)) / RATE
    clock = np.empty(len(at))
    starts = [i for i, point in enumerate(points) if point[2]] + [len(points)]
    for a, b in zip(starts, starts[1:]):
        stretch = points[a:b]
        # One point every three seconds: single frames arrive a millisecond or two early
        # or late, and a long one (20 to 40 ms) spread this far is 1 % of pitch, not a click.
        knots = stretch[::90] + ([stretch[-1]] if (len(stretch) - 1) % 90 else [])
        end = points[b][0] if b < len(points) else at[-1] + 1
        knots.append((end, knots[-1][1] + end - knots[-1][0], False))  # the last picture's own time
        inside = (at >= stretch[0][0]) & (at < end)
        clock[inside] = np.interp(at[inside], [k[0] for k in knots], [k[1] for k in knots])
    return at, clock


def runs_of(frames, number, length):
    """The stretches in which Source `number` played on without a restart, each a list
    of (frame index, sample, volume, pitch); a looping Source's samples keep counting."""
    runs, turns = [], 0
    for i, frame in enumerate(frames):
        for source, sample, volume, pitch, looping in frame['plays']:
            if source != number:
                continue
            last = runs[-1][-1] if runs else None
            follows = False
            if last and last[0] == i - 1 and last[3] == pitch:
                expected = last[1] + (frame['clock'] - frames[i - 1]['clock']) * pitch * length['rate']
                if looping and sample + turns * length['samples'] < expected - length['samples'] / 2:
                    turns += 1
                follows = abs(sample + turns * length['samples'] - expected) < JUMP * length['rate']
            if not follows:
                runs.append([])
                turns = 0
            runs[-1].append((i, sample + turns * length['samples'], volume, pitch, looping))
    return runs


def mix(folder):
    sources, frames = read_log(folder)
    pictures = len([f for f in os.listdir(folder) if f.endswith('.png')])
    assert pictures == max(frame['picture'] or 0 for frame in frames), 'pictures and audio.log disagree'
    at, clock = video_clock(frames, pictures)
    out = np.zeros((len(at), 2))
    clocks = np.array([frame['clock'] for frame in frames])
    for number, source in sources.items():
        data, rate, first = samples_of(folder, source)
        for run in runs_of(frames, number, {'rate': rate, 'samples': len(data)}):
            index = np.array([r[0] for r in run])
            pitch, looping = run[0][3], run[0][4]
            # Where in the sound each frame was, counted back to the run's first frame:
            # the middle one is the run's place, whatever a single reading's error.
            began = np.median(np.array([r[1] for r in run]) / rate - (clocks[index] - clocks[index[0]]) * pitch)
            # Heard from the frame before the first (it started in between, at the
            # earliest from its sample 0) to the frame after the last.
            start = clocks[index[0]] - min(max(began, 0) / pitch,
                                           clocks[index[0]] - clocks[max(index[0] - 1, 0)])
            stop = clocks[index[-1] + 1] if index[-1] + 1 < len(frames) else np.inf
            a, b = np.searchsorted(clock, [start, stop])
            place = (began + (clock[a:b] - clocks[index[0]]) * pitch) * rate - first
            if looping:
                place %= len(data)
            whole = np.floor(place).astype(int)
            part = (place - whole)[:, None]
            heard = (whole >= 0) & (whole < len(data))
            this, following = np.clip(whole, 0, len(data) - 1), np.clip(whole + 1, 0, len(data) - 1)
            if looping:
                following = (whole + 1) % len(data)
            sound = data[this] * (1 - part) + data[following] * part
            volume = np.interp(clock[a:b], clocks[index], [r[2] for r in run])
            out[a:b] += sound * (volume * heard)[:, None]
    over = int((np.abs(out) > 1).sum())
    if over:
        print(f'{over} samples were louder than the format holds and were clipped')
    (np.clip(out, -1, 1) * 32767).astype('<i2').tofile(os.path.join(folder, 'audio.pcm'))
    report(frames, sources, at, clock, out)


def report(frames, sources, at, clock, out):
    """One line a second: what a listener hears then, beside where the player was."""
    names = {n: os.path.basename(s.get('file') or s['raw']) for n, s in sources.items()}
    clocks = np.array([frame['clock'] for frame in frames])
    print(f'{len(out) / RATE:.2f} s of sound; loudness is the RMS of the second, 1.0 = full scale')
    for second in range(0, int(np.ceil(len(out) / RATE))):
        a, b = second * RATE, min((second + 1) * RATE, len(out))
        # The frames whose clock falls in this second of the video.
        inside = [frames[i] for i in np.flatnonzero((clocks >= clock[a]) & (clocks <= clock[b - 1]))]
        maps = list(dict.fromkeys(frame['map'] for frame in inside))
        playing = list(dict.fromkeys(names[p[0]] for frame in inside for p in frame['plays']))
        loudness = np.sqrt((out[a:b] ** 2).mean())
        print(f'{second:3d} s  {loudness:.4f}  {" > ".join(maps):45s} {", ".join(playing)}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    mix(sys.argv[1])
