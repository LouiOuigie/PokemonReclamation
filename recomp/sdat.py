#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.5"]
# ///
"""Render songs from HeartGold's Nintendo DS sound archive to WAV files.

    recomp/sdat.py list
    recomp/sdat.py render NAME_OR_NUMBER OUT_BASE [--loops 2] [--rate 48000] [--match WAV ...]

`render` writes OUT_BASE_intro.wav (the start of the song up to where its loop begins) and
OUT_BASE_loop.wav (one pass of the part that repeats): the two files the native mod's engine
wants (it plays `file` once, then repeats `loopFile`). A song without a loop gets only the
intro file. A song whose loop starts at the very beginning gets its first pass as the intro.

The loop file is cut from pass number --loops (default: the second), not the first. The first
pass begins after silence or after the intro; a later pass begins with the last notes of the
loop still ringing, which is what the file has to contain to repeat without a seam.

How the archive is built (the "Nitro composer" formats, one file in four layers):

    SDAT  the archive: names (SYMB), what each song uses (INFO), where each file is (FAT)
    SSEQ  a song: one stream of events per track (note, wait, volume, tempo, jump, ...)
    SBNK  a bank: for every instrument number, which sample to play and its envelope
    SWAR  a wave archive: the recorded samples (SWAV), 8-bit, 16-bit or ADPCM-compressed

The DS has no synthesizer beyond "play this sample at this speed and volume" on 16 channels
(plus square waves and noise), so rendering a song is: run the event streams against a clock,
and for every note resample the instrument's recording at the note's pitch.

What is simplified compared with a real DS is listed in APPROXIMATIONS below.
"""
import argparse
import math
import os
import random
import struct
import sys
import wave
from dataclasses import dataclass, field

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SDAT_PATH = os.path.join(ROOT, 'pokeheartgold', 'files', 'data', 'sound', 'gs_sound_data.sdat')
SEQ_HEADER = os.path.join(ROOT, 'pokeheartgold', 'include', 'constants', 'sndseq.h')

APPROXIMATIONS = """\
approximated: the 16-channel limit steals the quietest of the lowest-priority notes, as the
DS driver does, but from one pool (a DS reserves channels 8-15 for square waves and noise)
and with a 5 ms fade instead of a hard cut; samples are resampled with linear interpolation
(a DS repeats the nearest sample, which is harsher); volume is computed as exact decibels
instead of through the DS's 0..127 volume register; the sequence clock is exact instead of
rounded to the DS's 5.2 ms sound frame; square waves are box-filtered; "random" event
arguments use a fixed seed. Not modelled: the DS's output filtering and 10-bit DAC, track
mute/allocation masks."""

# The DS sound driver runs once per "sound frame": 64 * 2728 cycles of the 33.5 MHz bus clock,
# about 5.2 ms (192 Hz). Envelopes, vibrato and slides advance once per frame.
FRAME = 64 * 2728 / 33513982
# A sequence tick: every frame the driver adds the tempo to a counter and plays one tick for
# each 240 it holds. So tempo is beats per minute at 48 ticks a beat, and a tick lasts:
TICKS_PER_BEAT = 48
# Sample playback speed is a hardware timer counting this clock.
TIMER_CLOCK = 16756991
PSG_TIMER = 8006          # timer of square/noise channels at their base key: 8 steps * 261.6 Hz
CHANNELS = 16             # notes a DS can sound at once
SILENT = -723             # the driver's volume floor, in tenths of a decibel
ENV_SILENT = SILENT * 128  # the envelope counts in 1/128ths of that unit


def u16(d, o): return struct.unpack_from('<H', d, o)[0]
def u32(d, o): return struct.unpack_from('<I', d, o)[0]


# ---------------------------------------------------------------- the archive

@dataclass
class Wave:
    data: np.ndarray   # samples in -1..1, plus guard samples at the end for interpolation
    end: int           # number of real samples
    loop_start: int    # where playback returns to on reaching `end`, or -1: play once
    timer: int         # hardware timer at the recorded pitch: rate = TIMER_CLOCK / timer


@dataclass
class Region:
    """One playable instrument: what a note on some key of some program sounds like."""
    kind: int          # 1 sample, 2 square wave, 3 noise
    wave: int          # sample number in the wave archive, or the square wave's duty cycle
    archive: int       # which of the bank's four wave archives
    base_key: int      # the key at which the sample plays at its recorded pitch
    attack: int
    decay: int
    sustain: int
    release: int
    pan: int


class Sdat:
    def __init__(self, path=SDAT_PATH):
        self.d = d = open(path, 'rb').read()
        assert d[:4] == b'SDAT', 'not a Nitro sound archive'
        symb, info, fat = u32(d, 0x10), u32(d, 0x18), u32(d, 0x20)
        assert d[info:info + 4] == b'INFO' and d[fat:fat + 4] == b'FAT '
        # FAT: (offset, size) of every file, 16 bytes a record.
        self.files = [(u32(d, fat + 12 + 16 * i), u32(d, fat + 16 + 16 * i)) for i in range(u32(d, fat + 8))]

        # INFO: eight tables (sequences, sequence archives, banks, wave archives, ...); each is
        # a count and that many offsets to entries, 0 for an unused number.
        def entries(table):
            base = info + u32(d, info + 8 + 4 * table)
            return {i: info + u32(d, base + 4 + 4 * i) for i in range(u32(d, base)) if u32(d, base + 4 + 4 * i)}
        # sequence number -> (file, bank, volume, channel priority)
        self.seqs = {i: (u16(d, o), u16(d, o + 4), d[o + 6], d[o + 7]) for i, o in entries(0).items()}
        # bank number -> (file, its four wave archive numbers; 0xFFFF = none)
        self.banks = {i: (u16(d, o), struct.unpack_from('<4H', d, o + 4)) for i, o in entries(2).items()}
        self.wave_archives = {i: u16(d, o) for i, o in entries(3).items()}

        # SYMB: the same tables, of names. An archive may ship without it.
        self.names = {}
        if u32(d, 0x14):
            base = symb + u32(d, symb + 8)
            for i in range(u32(d, base)):
                o = u32(d, base + 4 + 4 * i)
                if o:
                    self.names[i] = d[symb + o:d.index(b'\0', symb + o)].decode('ascii')
        self._bank_cache, self._wave_cache = {}, {}

    def file(self, n):
        off, size = self.files[n]
        return self.d[off:off + size]

    def find(self, key):
        """A sequence number from a number, a SYMB name, or a constant in sndseq.h."""
        if key.isdigit():
            return int(key)
        for n, name in self.names.items():
            if name == key:
                return n
        for line in open(SEQ_HEADER):
            parts = line.split()
            if len(parts) == 3 and parts[0] == '#define' and parts[1] == key:
                return int(parts[2])
        sys.exit(f'no sequence called {key}')

    def bank(self, n):
        """Bank n as {program: instrument}; an instrument is a Region, or a list of
        (lowest key, highest key, Region) for drum sets and key splits."""
        if n in self._bank_cache:
            return self._bank_cache[n]
        b = self.file(self.banks[n][0])
        assert b[:4] == b'SBNK'

        def region(kind, o):
            wav, arc, key, a, dc, s, r, pan = struct.unpack_from('<HHBBBBBB', b, o)
            return Region(kind, wav, arc, key, a, dc, s, r, pan)
        out = {}
        for prog in range(u32(b, 0x38)):
            kind, o = b[0x3C + 4 * prog], u16(b, 0x3D + 4 * prog)
            if kind in (1, 2, 3):
                out[prog] = region(kind, o)
            elif kind == 16:    # drum set: one instrument per key from `low` to `high`
                low, high = b[o], b[o + 1]
                out[prog] = [(k, k, region(b[o + 2 + 12 * (k - low)], o + 4 + 12 * (k - low)))
                             for k in range(low, high + 1)]
            elif kind == 17:    # key split: up to 8 ranges, each given by its highest key
                tops = [t for t in b[o:o + 8] if t]
                out[prog] = [(tops[i - 1] + 1 if i else 0, top, region(b[o + 8 + 12 * i], o + 10 + 12 * i))
                             for i, top in enumerate(tops)]
            # kind 0 is an empty slot; other kinds (4, 5: unused test types) make no sound
        self._bank_cache[n] = out
        return out

    def wave(self, bank, archive, n):
        """Sample n of the bank's wave archive `archive`, decoded (and cached: ADPCM is slow)."""
        arc_no = self.banks[bank][1][archive]
        key = (arc_no, n)
        if key in self._wave_cache:
            return self._wave_cache[key]
        w = self.file(self.wave_archives[arc_no])
        assert w[:4] == b'SWAR'
        if n >= u32(w, 0x38):
            return None   # a bank entry pointing past the archive: the game would be silent too
        o = u32(w, 0x3C + 4 * n)
        fmt, looped, timer, loop_words, len_words = w[o], w[o + 1], u16(w, o + 4), u16(w, o + 6), u32(w, o + 8)
        raw = w[o + 12:o + 12 + 4 * (loop_words + len_words)]   # lengths are in 4-byte words
        if fmt == 0:
            pcm = np.frombuffer(raw, dtype=np.int8).astype(np.float32) / 128
            loop_start = loop_words * 4
        elif fmt == 1:
            pcm = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768
            loop_start = loop_words * 2
        else:
            assert fmt == 2, f'unknown sample format {fmt}'
            pcm = decode_adpcm(raw)
            loop_start = (loop_words * 4 - 4) * 2   # the 4-byte ADPCM header counts as data
        end = len(pcm)
        # Guard samples so that interpolating at the last sample reads what really comes next.
        tail = pcm[loop_start:loop_start + 2] if looped else np.zeros(2, np.float32)
        result = Wave(np.concatenate([pcm, tail, np.zeros(2, np.float32)]), end, loop_start if looped else -1, timer)
        if looped and loop_start >= end:
            result = None
        self._wave_cache[key] = result
        return result


ADPCM_INDEX = [-1, -1, -1, -1, 2, 4, 6, 8]
ADPCM_STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66,
              73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449,
              494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272,
              2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442,
              11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767]


def decode_adpcm(raw):
    """IMA-ADPCM as the DS plays it: 4 bits a sample, low nibble first, after a 4-byte header
    holding the first sample and step index. Each nibble is a signed step relative to the
    previous sample, and also moves the step size up or down."""
    sample, index = struct.unpack_from('<hH', raw, 0)
    index = min(index & 0x7F, 88)
    out = np.empty((len(raw) - 4) * 2, np.float32)
    i = 0
    for byte in raw[4:]:
        for nibble in (byte & 15, byte >> 4):
            step = ADPCM_STEP[index]
            diff = step >> 3
            if nibble & 1: diff += step >> 2
            if nibble & 2: diff += step >> 1
            if nibble & 4: diff += step
            sample = max(sample - diff, -32767) if nibble & 8 else min(sample + diff, 32767)
            index = min(max(index + ADPCM_INDEX[nibble & 7], 0), 88)
            out[i] = sample
            i += 1
    return out / 32768


# ---------------------------------------------------------------- volume and envelope tables

def square_db(x):
    """A 0..127 volume as tenths of a decibel. The driver squares every such control
    (20*log10((x/127)^2) dB), so half way down the range is a quarter of the amplitude."""
    if x <= 0:
        return -32768
    return max(round(400 * math.log10(x / 127)), -723 + x) if x < 3 else round(400 * math.log10(x / 127))


def attack_rate(a):
    """Attack 0..127 -> the fraction (of 256) of the remaining distance to full volume that is
    left after each frame. 127 is instant."""
    table = [0, 1, 5, 14, 26, 38, 51, 63, 73, 84, 92, 100, 109, 116, 123, 127, 132, 137, 143]
    return table[127 - a] if a >= 109 else 255 - a


def fall_rate(x):
    """Decay or release 0..127 -> how far the envelope drops per frame (1/128ths of 0.1 dB)."""
    if x == 127:
        return 65535
    if x == 126:
        return 120 * 128
    return 2 * x + 1 if x < 50 else 0x1E00 // (126 - x)


# The DS noise channel: a 15-bit shift register; its whole 32767-step output, precomputed.
def _noise():
    out, x = np.empty(32767, np.float32), 0x7FFF
    for i in range(32767):
        carry = x & 1
        x >>= 1
        if carry:
            x ^= 0x6000
        out[i] = -1 if carry else 1
    return out


NOISE = _noise()


# ---------------------------------------------------------------- the player

@dataclass
class Track:
    pos: int
    wait: int = 0
    done: bool = False
    program: int = 0
    volume: int = 127
    expression: int = 127
    pan: int = 0              # -64..63
    bend: int = 0             # -128..127
    bend_range: int = 2       # semitones at full bend
    transpose: int = 0
    priority: int = 64        # which notes survive when the 16 channels run out
    note_wait: bool = True    # a note also waits for its own length (off: chords)
    tie: bool = False         # notes run into each other without a new attack
    porta_key: int = 60
    porta_on: bool = False
    porta_time: int = 0
    sweep: int = 0
    mod_depth: int = 0
    mod_speed: int = 16
    mod_type: int = 0         # 0 pitch (vibrato), 1 volume (tremolo), 2 pan
    mod_range: int = 1
    mod_delay: int = 0
    adsr: list = field(default_factory=lambda: [None] * 4)   # track overrides of the instrument's envelope
    calls: list = field(default_factory=list)
    loops: list = field(default_factory=list)
    compare: bool = True
    voices: list = field(default_factory=list)
    seen: dict = field(default_factory=dict)    # event offset -> time it was first played
    jumps: list = field(default_factory=list)   # (time, target offset) of each backwards jump


@dataclass
class Voice:
    track: Track
    region: Region
    wave: Wave | None
    key: int
    velocity: int
    length: int               # ticks left before release; -1: held until told otherwise
    pos: float = 0.0          # position in the sample (or in cycles, for square and noise)
    env: int = ENV_SILENT
    state: str = 'attack'
    sweep_pitch: int = 0
    sweep_length: int = 0
    sweep_count: int = 0
    lfo_count: int = 0
    lfo_delay: int = 0
    priority: int = 0
    amp: float = 0.0          # current volume, for choosing which note to steal
    gains: tuple | None = None   # (left, right) at the end of the last block, to ramp from
    dead: bool = False


class Player:
    def __init__(self, sdat, number, rate=48000, audio=True):
        self.sdat, self.rate, self.audio = sdat, rate, audio
        file_no, self.bank_no, volume, self.priority = sdat.seqs[number]
        d = sdat.file(file_no)
        assert d[:4] == b'SSEQ'
        self.d = d[u32(d, 0x18):]      # event offsets count from the start of the data
        self.bank = sdat.bank(self.bank_no) if audio else {}
        self.seq_db = square_db(volume)
        self.master = 127
        self.tempo = 120
        self.time = 0.0                # seconds
        self.tracks = {0: Track(0)}
        self.vars = [-1] * 32
        self.rng = random.Random(0)
        self.out = np.zeros((0, 2), np.float32)
        self.rendered = 0              # samples of self.out that are final

    # -- reading events

    def step(self, tr):
        """Play one event of a track."""
        d = self.d
        tr.seen.setdefault(tr.pos, self.time)   # so that a jump back here knows when "here" was
        here = tr.pos

        def byte():
            tr.pos += 1
            return d[tr.pos - 1]

        def read(kind):
            if kind == 'u8':
                return byte()
            if kind == 's8':
                return struct.unpack('b', bytes([byte()]))[0]
            if kind in ('u16', 's16'):
                tr.pos += 2
                return struct.unpack_from('<H' if kind == 'u16' else '<h', d, tr.pos - 2)[0]
            if kind == 'u24':
                tr.pos += 3
                return d[tr.pos - 3] | d[tr.pos - 2] << 8 | d[tr.pos - 1] << 16
            value = 0      # 'var': 7 bits a byte, most significant first, top bit = more follow
            while True:
                b = byte()
                value = value << 7 | b & 0x7F
                if not b & 0x80:
                    return value

        cmd = byte()
        live = True
        if cmd == 0xA2:        # "if": play the next event only when the last comparison held
            live, cmd = tr.compare, byte()
        mode = None
        if cmd == 0xA0:        # the next event's last argument is random between two values
            mode, cmd = 'random', byte()
        elif cmd == 0xA1:      # ... or is read from a variable
            mode, cmd = 'variable', byte()

        def last(kind):
            if mode == 'random':
                low, high = read('s16'), read('s16')
                return self.rng.randint(min(low, high), max(low, high))
            if mode == 'variable':
                return self.vars[byte() & 31]
            return read(kind)

        if cmd < 0x80:                                   # note: key, velocity, length in ticks
            velocity, length = byte(), last('var')
            if live:
                self.note_on(tr, cmd, velocity, length)
                if tr.note_wait:
                    tr.wait = length
        elif cmd == 0x80:                                # rest
            n = last('var')
            if live: tr.wait = n
        elif cmd == 0x81:                                # program change
            n = last('var')
            if live: tr.program = n
        elif cmd == 0x93:                                # start another track at an offset
            number, target = byte(), read('u24')
            if live: self.tracks[number] = Track(target)
        elif cmd == 0x94:                                # jump: a backwards one is the song's loop
            target = read('u24')
            if live:
                if target <= here:
                    tr.jumps.append((self.time, target))
                tr.pos = target
        elif cmd == 0x95:                                # call
            target = read('u24')
            if live:
                tr.calls.append(tr.pos)
                tr.pos = target
        elif 0xB0 <= cmd <= 0xBD:                        # variables: arithmetic and comparisons
            var, value = byte() & 31, last('s16')
            if live:
                v = self.vars
                match cmd:
                    case 0xB0: v[var] = value
                    case 0xB1: v[var] += value
                    case 0xB2: v[var] -= value
                    case 0xB3: v[var] *= value
                    case 0xB4: v[var] = int(v[var] / value) if value else v[var]
                    case 0xB5: v[var] = v[var] << value if value >= 0 else v[var] >> -value
                    case 0xB6: v[var] = self.rng.randint(min(0, value), max(0, value))
                    case 0xB8: tr.compare = v[var] == value
                    case 0xB9: tr.compare = v[var] >= value
                    case 0xBA: tr.compare = v[var] > value
                    case 0xBB: tr.compare = v[var] <= value
                    case 0xBC: tr.compare = v[var] < value
                    case 0xBD: tr.compare = v[var] != value
        elif 0xC0 <= cmd <= 0xD6:                        # one-byte controls
            n = last('s8' if cmd in (0xC3, 0xC4) else 'u8')
            if live:
                match cmd:
                    case 0xC0: tr.pan = n - 64
                    case 0xC1: tr.volume = n
                    case 0xC2: self.master = n
                    case 0xC3: tr.transpose = n
                    case 0xC4: tr.bend = n
                    case 0xC5: tr.bend_range = n
                    case 0xC6: tr.priority = n
                    case 0xC7: tr.note_wait = bool(n)
                    case 0xC8:
                        tr.tie = bool(n)
                        self.release_all(tr)
                    case 0xC9: tr.porta_key, tr.porta_on = n + tr.transpose, True
                    case 0xCA: tr.mod_depth = n
                    case 0xCB: tr.mod_speed = n
                    case 0xCC: tr.mod_type = n
                    case 0xCD: tr.mod_range = n
                    case 0xCE: tr.porta_on = bool(n)
                    case 0xCF: tr.porta_time = n
                    case 0xD0 | 0xD1 | 0xD2 | 0xD3: tr.adsr[cmd - 0xD0] = n
                    case 0xD4: tr.loops.append([tr.pos, n])    # repeat block n times (0: forever)
                    case 0xD5: tr.expression = n
                    # 0xD6 prints a variable: nothing to do
        elif cmd in (0xE0, 0xE1, 0xE3):
            n = last('s16')
            if live:
                if cmd == 0xE0: tr.mod_delay = n
                elif cmd == 0xE1: self.tempo = n & 0xFFFF
                else: tr.sweep = n
        elif cmd == 0xFC:                                # end of a repeat block
            if live and tr.loops:
                start, count = tr.loops[-1]
                if count == 0:
                    tr.jumps.append((self.time, start))
                    tr.pos = start
                elif count > 1:
                    tr.loops[-1][1] -= 1
                    tr.pos = start
                else:
                    tr.loops.pop()
        elif cmd == 0xFD:                                # return
            if live and tr.calls:
                tr.pos = tr.calls.pop()
        elif cmd == 0xFE:                                # which tracks the song uses
            read('u16')
        elif cmd == 0xFF:
            if live:
                tr.done = True
                self.release_all(tr)
        else:
            raise ValueError(f'unknown sequence event {cmd:#x} at {here:#x}')

    # -- notes

    def note_on(self, tr, key, velocity, length):
        key = min(max(key + tr.transpose, 0), 127)
        if not self.audio:
            return
        if tr.tie and tr.voices:
            # A tied note changes the pitch of the one already sounding; no new attack.
            v = tr.voices[-1]
            v.key, v.velocity = key, velocity
            return
        inst = self.bank.get(tr.program)
        if isinstance(inst, list):
            inst = next((r for low, high, r in inst if low <= key <= high), None)
        if inst is None or inst.kind not in (1, 2, 3):
            return
        wav = None
        if inst.kind == 1:
            wav = self.sdat.wave(self.bank_no, inst.archive, inst.wave)
            if wav is None:
                return
        v = Voice(tr, inst, wav, key, velocity, -1 if tr.tie or length == 0 else length,
                  lfo_delay=tr.mod_delay, priority=min(self.priority + tr.priority, 255))
        if not self.take_channel(v):
            return
        if tr.porta_on:
            # Portamento: start at the previous key and slide to this one. A slide time of 0
            # means "over the whole note"; otherwise the time grows with the distance.
            v.sweep_pitch = (tr.porta_key - key) * 64 + tr.sweep
            if tr.porta_time == 0:
                v.sweep_length = round(length * 240 / self.tempo)
            else:
                v.sweep_length = tr.porta_time * tr.porta_time * abs(v.sweep_pitch) >> 11
        tr.porta_key = key
        self.envelope(v)      # the driver updates a new channel in the frame that starts it
        tr.voices.append(v)

    def take_channel(self, new):
        """Make room among the 16 channels the way the driver does: the victim is the note of
        lowest priority, and among equals the quietest. A released note has priority 1, so
        dying tails go first. False: everything sounding outranks the new note; it is dropped."""
        sounding = [v for tr in self.tracks.values() for v in tr.voices if v.state != 'stolen']
        if len(sounding) < CHANNELS:
            return True
        victim = min(sounding, key=lambda v: (v.priority, v.amp))
        if new.priority < victim.priority:
            self.dropped += 1
            return False
        self.stolen += victim.state != 'release'
        victim.state = 'stolen'     # faded out over the next block (5 ms at most), then removed
        return True

    dropped = stolen = 0    # notes not played / cut while still held, for lack of a channel

    def release(self, v):
        if v.state != 'stolen':
            v.state, v.length, v.priority = 'release', -1, 1

    def release_all(self, tr):
        for v in tr.voices:
            self.release(v)

    def adsr(self, v, i):
        override = v.track.adsr[i]
        return override if override is not None else (v.region.attack, v.region.decay, v.region.sustain, v.region.release)[i]

    def envelope(self, v):
        """One frame of a voice's envelope, in 1/128ths of 0.1 dB below full volume.
        Attack closes a fixed fraction of the gap each frame; decay and release fall at a
        constant rate in decibels (so exponentially in amplitude)."""
        if v.state == 'attack':
            v.env = -((-v.env * attack_rate(self.adsr(v, 0))) >> 8)
            if v.env == 0:
                v.state = 'decay'
        elif v.state == 'decay':
            floor = square_db(self.adsr(v, 2)) * 128
            v.env -= fall_rate(self.adsr(v, 1))
            if v.env <= floor:
                v.env, v.state = floor, 'sustain'
        elif v.state == 'release':
            v.env -= fall_rate(self.adsr(v, 3))
            if v.env <= ENV_SILENT:
                v.dead = True

    def frame(self):
        """What the driver does every 5.2 ms: envelopes, slides and vibrato move one step."""
        for tr in self.tracks.values():
            for v in tr.voices:
                self.envelope(v)
                if v.sweep_count < v.sweep_length:
                    v.sweep_count += 1
                if v.lfo_delay > 0:
                    v.lfo_delay -= 1
                else:
                    v.lfo_count = (v.lfo_count + (tr.mod_speed << 6)) & 0x7FFF
            tr.voices = [v for v in tr.voices if not v.dead]

    # -- sound

    def render_to(self, time):
        """Mix every sounding voice up to `time`, with the controls as they stand now."""
        end = round(time * self.rate)
        n = end - self.rendered
        if n <= 0:
            return
        if end > len(self.out):
            self.out = np.concatenate([self.out, np.zeros((end - len(self.out) + self.rate * 30, 2), np.float32)])
        block = self.out[self.rendered:end]
        steps = np.arange(n)
        common_db = self.seq_db + square_db(self.master)
        for tr in self.tracks.values():
            track_db = common_db + square_db(tr.volume) + square_db(tr.expression)
            for v in tr.voices:
                # The LFO (vibrato, tremolo or auto-pan): a sine of period 512/speed frames.
                lfo = 0.0
                if tr.mod_depth and v.lfo_delay == 0:
                    lfo = math.sin(2 * math.pi * v.lfo_count / 0x8000) * 127 * tr.mod_depth * tr.mod_range
                # Pitch in 1/64ths of a semitone away from the sample's recorded key.
                pitch = (v.key - v.region.base_key) * 64 + (tr.bend * tr.bend_range >> 1)
                if v.sweep_count < v.sweep_length:
                    pitch += v.sweep_pitch * (v.sweep_length - v.sweep_count) // v.sweep_length
                if tr.mod_type == 0:
                    pitch += lfo / 256
                ratio = 2 ** (pitch / 768)

                db = square_db(v.velocity) + v.env / 128 + track_db
                if tr.mod_type == 1:
                    db += lfo * 60 / 16384
                v.amp = amp = 0.0 if db <= SILENT or v.state == 'stolen' else 10 ** (db / 200)
                if v.state == 'stolen':
                    v.dead = True
                pan = tr.pan + v.region.pan - 64 + (lfo / 256 if tr.mod_type == 2 else 0)
                pan = min(max(pan + 64, 0), 127)
                # The DS pans linearly: centre is half volume on each side.
                gains = (amp * (127 - pan) / 127, amp * pan / 127)

                if v.region.kind == 1:
                    w = v.wave
                    step = TIMER_CLOCK / w.timer * ratio / self.rate
                    idx = v.pos + step * steps
                    v.pos += step * n
                    if w.loop_start >= 0:
                        span = w.end - w.loop_start
                        over = idx >= w.end
                        idx[over] = w.loop_start + (idx[over] - w.loop_start) % span
                        if v.pos >= w.end:
                            v.pos = w.loop_start + (v.pos - w.loop_start) % span
                    else:
                        np.minimum(idx, w.end, out=idx)     # past the end: the zero guard samples
                        if v.pos >= w.end:
                            v.dead = True
                    whole = idx.astype(np.int64)
                    part = (idx - whole).astype(np.float32)
                    mono = w.data[whole] * (1 - part) + w.data[whole + 1] * part
                elif v.region.kind == 2:
                    # Square wave, high for (duty+1)/8 of each cycle. Each output sample is the
                    # wave's average over that sample's time span, which removes most aliasing.
                    duty = (v.region.wave + 1) / 8
                    step = TIMER_CLOCK / PSG_TIMER / 8 * ratio / self.rate
                    edges = v.pos + step * np.arange(n + 1)
                    v.pos = (v.pos + step * n) % 1
                    high = np.floor(edges) * duty + np.minimum(edges % 1, duty)   # time spent high so far
                    mono = (2 * np.diff(high) / step - 1).astype(np.float32)
                else:
                    step = TIMER_CLOCK / PSG_TIMER * ratio / self.rate
                    mono = NOISE[(v.pos + step * steps).astype(np.int64) % 32767]
                    v.pos = (v.pos + step * n) % 32767

                # Volume moves once a frame; ramp across the block so that it does not click.
                start = v.gains or gains
                v.gains = gains
                for side in (0, 1):
                    if start[side] or gains[side]:
                        block[:, side] += mono * np.linspace(start[side], gains[side], n, dtype=np.float32)
            tr.voices = [v for v in tr.voices if not v.dead]
        self.rendered = end

    # -- the clock

    def run(self, until=None, stop_at_loop=False):
        """Play until `until` seconds (or the end of a song that ends; `stop_at_loop`: or until
        the song's first jump back). The sequence clock and the 5.2 ms frame clock run side by
        side; sound is mixed up to each moment at which either changes something."""
        next_tick, next_frame = 0.0, 0.0
        limit = until if until is not None else 1800
        while True:
            if next_tick <= next_frame or not self.audio:
                self.time = next_tick
                if self.time >= limit:
                    break
                if self.audio:
                    self.render_to(self.time)
                # Every track and note moves on by `ticks`: as many as pass before any does anything.
                events = 0
                for number in sorted(self.tracks):
                    tr = self.tracks[number]
                    for v in tr.voices:
                        if v.length > 0:
                            v.length -= self.ticks
                            if v.length == 0:
                                self.release(v)
                    if tr.done:
                        continue
                    tr.wait -= min(self.ticks, tr.wait)
                    while tr.wait == 0 and not tr.done:
                        self.step(tr)
                        events += 1
                        assert events < 100000, 'a track loops without ever waiting'
                playing = [tr for tr in self.tracks.values() if not tr.done]
                loop = self.loop()
                if not playing or (stop_at_loop and loop):
                    break
                waits = [tr.wait for tr in playing] + [v.length for tr in self.tracks.values()
                                                       for v in tr.voices if v.length > 0]
                self.ticks = min(waits)
                next_tick = self.time + self.ticks * 240 / self.tempo * FRAME
            else:
                self.render_to(next_frame)
                self.frame()
                next_frame += FRAME
        if self.audio and until is None:
            # A song that ends: let the last notes die away (at most 5 s).
            end = self.time + 5
            while self.time < end and any(tr.voices for tr in self.tracks.values()):
                self.time += FRAME
                self.render_to(self.time)
                self.frame()
        elif self.audio:
            self.render_to(limit)
        return self.out[:self.rendered]

    ticks = 0

    def loop(self):
        """(start, length) in seconds of the song's loop, once a track has jumped back.
        The first track decides; a song whose first track just ends is judged by the next
        track that loops."""
        for number in sorted(self.tracks):
            tr = self.tracks[number]
            if tr.jumps:
                time, target = tr.jumps[0]
                start = tr.seen[target]
                return (start, time - start) if time > start else None
            if not tr.done:
                return None
        return None


PLAYED = None   # the last Player that made sound, for the report after rendering


def measure(sdat, number):
    """(loop start, loop length) or (None, total length) in seconds, without making sound."""
    p = Player(sdat, number, audio=False)
    p.run(stop_at_loop=True)
    return p.loop() or (None, p.time)


# ---------------------------------------------------------------- commands

def write_wav(path, sound, rate):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes((np.clip(sound, -1, 1) * 32767).astype('<i2').tobytes())


def read_wav(path):
    with wave.open(path, 'rb') as f:
        assert f.getsampwidth() == 2
        return np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').reshape(-1, f.getnchannels()) / 32768


def rms(sound):
    return float(np.sqrt(np.mean(np.square(sound, dtype=np.float64))))


def db(x):
    return 20 * math.log10(max(x, 1e-9))


def render(sdat, number, loops=2, rate=48000, extra=0.0):
    """(sound, loop start sample or None, loop length in samples). The sound runs to the end
    of loop pass `loops` plus `extra` seconds (or to the end of a song without a loop)."""
    start, length = measure(sdat, number)
    global PLAYED
    PLAYED = player = Player(sdat, number, rate)
    if start is None:
        return player.run(), None, 0
    sound = player.run(until=start + loops * length + extra)
    return sound, round(start * rate), round(length * rate)


def cmd_list(args):
    sdat = Sdat()
    header = {}
    for line in open(SEQ_HEADER):
        parts = line.split()
        if len(parts) == 3 and parts[0] == '#define' and parts[2].isdigit():
            header.setdefault(int(parts[2]), parts[1])
    print(f'{len(sdat.seqs)} sequences ({"with" if sdat.names else "no"} SYMB names; names below marked * come from sndseq.h)')
    print(f'{"no.":>5} {"name":34} {"bank":>5} {"length":>8}  loop')
    for n in sorted(sdat.seqs):
        name = sdat.names.get(n) or (header[n] + '*' if n in header else '-')
        try:
            start, length = measure(sdat, n)
            if start is None:
                text = f'{length:7.1f}s  none'
            else:
                text = f'{start + length:7.1f}s  from {start:.2f}s, {length:.2f}s long'
        except (ValueError, AssertionError, IndexError, struct.error) as e:
            text = f'       ?  ({e})'
        print(f'{n:5} {name:34} {sdat.seqs[n][1]:5} {text}')


def cmd_render(args):
    sdat = Sdat()
    number = sdat.find(args.song)
    sound, start, length = render(sdat, number, args.loops, args.rate)
    peak = float(np.abs(sound).max())
    # Fixed headroom: the mix of all channels at full scale would clip, as it would on a DS
    # without its master volume. Scale so that the loudest moment sits just under full scale.
    sound = sound * (0.89 / peak)
    if start is None:
        parts = {'intro': sound}
        print(f'no loop: {len(sound) / args.rate:.3f} s')
    else:
        begin = start + (args.loops - 1) * length
        loop = sound[begin:begin + length]
        # A loop from the first tick has no separate intro: its first pass (from silence) is it.
        parts = {'intro': sound[:start] if start else sound[:length], 'loop': loop}
        print(f'loop start {start / args.rate:.4f} s, loop length {length / args.rate:.4f} s '
              f'({start} + {length} samples at {args.rate} Hz); loop file is pass {args.loops}')
    if args.match:
        # Level-match to existing recordings: same RMS over everything, unless that would clip.
        target = rms(np.concatenate([read_wav(p) for p in args.match]))
        ours = rms(np.concatenate(list(parts.values())))
        gain = min(target / ours, 0.999 / max(float(np.abs(p).max()) for p in parts.values()))
        print(f'RMS {db(ours):.1f} dBFS, reference {db(target):.1f} dBFS: gain {db(gain):+.1f} dB')
        parts = {k: v * gain for k, v in parts.items()}
    for name, part in parts.items():
        path = f'{args.out}_{name}.wav'
        write_wav(path, part, args.rate)
        print(f'{path}: {len(part) / args.rate:.2f} s, peak {db(float(np.abs(part).max())):.1f} dBFS, RMS {db(rms(part)):.1f} dBFS')
        for i in range(0, len(part), 5 * args.rate):
            window = part[i:i + 5 * args.rate]
            print(f'   {i // args.rate:4}s  peak {db(float(np.abs(window).max())):6.1f}  RMS {db(rms(window)):6.1f}')
    print(f'out of channels: {PLAYED.stolen} held notes cut short, {PLAYED.dropped} notes not played')
    print(APPROXIMATIONS)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list', help='every sequence: number, name, bank, length').set_defaults(run=cmd_list)
    r = sub.add_parser('render', help='write OUT_intro.wav and OUT_loop.wav')
    r.add_argument('song', help='sequence number, SYMB name, or constant from sndseq.h (SEQ_GS_T_WAKABA)')
    r.add_argument('out', help='output path without the _intro.wav / _loop.wav ending')
    r.add_argument('--loops', type=int, default=2, help='which pass of the loop to write (default 2)')
    r.add_argument('--rate', type=int, default=48000)
    r.add_argument('--match', nargs='+', metavar='WAV', help='scale to the RMS level of these recordings')
    r.set_defaults(run=cmd_render)
    args = parser.parse_args()
    args.run(args)


if __name__ == '__main__':
    main()
