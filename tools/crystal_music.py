"""Crystal music (.asm) to MIDI for FireRed's instruments: `tools/reclamation.py music`."""
import argparse, math, os, re, struct, sys
from collections.abc import Sequence
from typing import NoReturn
from reclamation import Json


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
    "toggle_perfect_pitch": "one register step (2 to 8 cents) up is not reproduced",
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

# A drum part written for this project, for a Crystal song that has none (profile key "drums_added").
# Three tracks, as FireRed's own battle themes have: the sampled kit (program 0: kick 36, rim 37,
# snare 38, toms 41-50), hats on the 7-bit noise voice (127) and crashes on the 15-bit one (126).
# One string per lane per bar, sixteen steps to the bar ('.' rest):
#   K kick, S snare, R rim, H hat, C crash   x = full, o = soft
#   T toms                                   1 (high) to 5 (low)
# Champion SILVER's theme (the project owner asked for drums in the style of FireRed's Champion
# battle, 2026-12-22): that song's syncopated kick under a snare on beats 2 and 4, eighth-note hats,
# a crash at each new section, snare rolls and tom runs at the ends of phrases. Bar numbers are the
# song's (0-17 the introduction, 18-51 the loop).
def _bars(*groups: tuple[Sequence[int], dict[str, str]]) -> dict[int, dict[str, str]]:
    out: dict[int, dict[str, str]] = {}
    for bars, lanes in groups:
        for b in bars:
            assert b not in out and all(len(v) == 16 for v in lanes.values()), (b, lanes)
            out[b] = lanes
    return out


_HAT = "x.o.x.o.x.o.x.o."
CHAMPION_DRUMS = {
    "kit": {"name": "Drum kit", "program": 0, "volume": 100, "gate": 12,
            "K": {"key": 36, "x": 120, "o": 92}, "S": {"key": 38, "x": 120, "o": 64}, "R": {"key": 37, "x": 120},
            "T": {"keys": {"1": 50, "2": 47, "3": 45, "4": 43, "5": 41}, "velocity": 120}},
    "hat": {"name": "Noise hats", "program": 127, "volume": 60, "gate": 6, "H": {"key": 84, "x": 100, "o": 48}},
    "crash": {"name": "Noise crash", "program": 126, "volume": 68, "gate": 36, "C": {"key": 91, "x": 112, "o": 64}},
    "bars": _bars(
        # the introduction's stabs: the kick lands with each, hats between, a snare on the odd bars' pickup
        ([0], {"K": "x.......x.......", "C": "x...............", "H": "....o.o.....o.o."}),
        ([1], {"K": "x.......x...x...", "S": "............x...", "H": "....o.o.....o.o."}),
        ([2, 4, 6], {"K": "x.x.....x.x.....", "H": "....o.o.....o.o."}),
        ([3, 5], {"K": "x.x.....x.x.x...", "S": "............x...", "H": "....o.o.....o.o."}),
        ([7], {"K": "x.x.....x.x.....", "S": "............ooxx", "H": "....o.o........."}),
        # the riff, all three parts together: the beat comes in
        ([8, 12], {"K": "x.x.....x.x.....", "S": "....x.......x...", "H": _HAT, "C": "x..............."}),
        ([9, 10, 11, 13, 14], {"K": "x.x.....x.x.....", "S": "....x.......x...", "H": _HAT}),
        ([15], {"K": "x.x.....x.x.....", "S": "....x.......xxxx", "H": "x.o.x.o.x.o....."}),
        # two held chords, then the run up into the loop
        ([16], {"K": "x.......x.......", "C": "x...............", "H": "....o.o.....o.o."}),
        ([17], {"K": "x.......x.......", "T": "....5...4...3...", "S": "..............xx", "H": "....o.o.....o..."}),
        # the loop. The theme
        ([18, 22], {"K": "x..x....x.x.....", "S": "....x.......x...", "H": _HAT, "C": "x..............."}),
        ([19, 23], {"K": "x..x....x.x...x.", "S": "....x.......x...", "H": _HAT}),
        ([20, 24], {"K": "x..x....x.x.....", "S": "....x.......x...", "H": _HAT}),
        ([21], {"K": "x..x....x.x.....", "S": "....x.......x.xx", "H": _HAT}),
        ([25], {"K": "x..x....x.......", "S": "....x...........", "T": "........1.2.3.4.", "H": "x.o.x.o........."}),
        # its syncopated hits: the kick plays them
        ([26, 28], {"K": "x.x...x...x...x.", "S": "....x.......x...", "H": _HAT, "C": "x..............."}),
        ([27], {"K": "..x...x.x.......", "S": "....x.......x...", "H": _HAT}),
        ([29], {"K": "..x...x.x.......", "S": "....x.......xxxx", "H": "x.o.x.o.x.o....."}),
        # held chords: the kit steps back
        ([30], {"K": "x.......x.......", "C": "x...............", "H": "o.o.o.o.o.o.o.o."}),
        ([31], {"K": "x.......x.......", "S": "..........ooxxxx", "H": "o.o.o.o.o......."}),
        # a long note over the bass: rim clicks, as under FireRed's Champion theme's quiet passage
        ([32], {"K": "x..x...x....x...", "R": "......x.......x.", "H": _HAT, "C": "x..............."}),
        ([33, 34], {"K": "x..x...x....x...", "R": "......x.......x.", "H": _HAT}),
        ([35], {"K": "x..x...x....x...", "R": "......x.........", "S": "........o.o.x.xx", "H": "x.o.x.o........."}),
        # four chords to the bar: four kicks to the bar
        ([36], {"K": "x...x...x...x...", "S": "....x.......x...", "H": "x.x.x.x.x.x.x.x.", "C": "x..............."}),
        ([37, 38], {"K": "x...x...x...x...", "S": "....x.......x...", "H": "x.x.x.x.x.x.x.x."}),
        ([39], {"K": "x...x...x...x...", "S": "....x.......x.xx", "H": "x.x.x.x.x.x....."}),
        # the lead holds; the bass breaks off in the second and fourth bars
        ([40], {"K": "x..x....x.x.....", "S": "....x.......x...", "H": _HAT, "C": "x..............."}),
        ([41], {"K": "x..x....x...x...", "S": "....x.......x...", "H": _HAT}),
        ([42], {"K": "x..x....x.x.....", "S": "....x.......x...", "H": _HAT}),
        ([43], {"K": "x..x....x.......", "S": "....x...x...xxxx", "H": "x.o.x.o.x.o....."}),
        # the riff again
        ([44, 48], {"K": "x.x.....x.x.....", "S": "....x.......x...", "H": _HAT, "C": "x..............."}),
        ([45, 46, 49, 50], {"K": "x.x.....x.x.....", "S": "....x.......x...", "H": _HAT}),
        ([47], {"K": "x.x.....x.x.....", "S": "....x.......x.xx", "H": _HAT}),
        ([51], {"K": "x.x.....x.......", "S": "....x.......xxxx", "T": "......1.2.3.4...", "H": "x.o.x.o........."}),
    ),
}

# Crystal's Kanto gym theme, with the beat of FireRed's own gym theme (mus_vs_gym_leader), which arranges the same tune:
# kicks with the riff's two short notes and a snare roll under its long one; then a kick and a rim click trading
# sixteenths under crash-cymbal eighths for the melody.  The song's phrases do not keep to the bar (the riff is seven
# beats long and the loop ends on a half bar), so the part is written phrase by phrase and cut into bars.
def _phrases(*phrases: dict[str, str]) -> dict[int, dict[str, str]]:
    lanes = {k: "" for p in phrases for k in p}
    for p in phrases:
        length = max(map(len, p.values()))
        assert all(len(v) == length for v in p.values()), p
        for k in lanes:
            lanes[k] += p.get(k, "." * length)
    steps = max(map(len, lanes.values()))
    return {b: {k: v[b * 16:b * 16 + 16].ljust(16, ".") for k, v in lanes.items()} for b in range(-(-steps // 16))}


KANTO_GYM_DRUMS = {
    **{k: CHAMPION_DRUMS[k] for k in ("kit", "hat")},
    "crash": {"name": "Noise crash", "program": 126, "volume": 80, "gate": 18,
              "C": {"key": 91, "x": 120, "o": 92}, "E": {"key": 91, "x": 104, "o": 60}},
    "bars": _phrases(
        # the opening run: the kick with the bass, a snare roll into the riff
        {"K": "..x...x...x...x...x...x...x.x.x.", "S": "........................o.o.ooxx"},
        # the riff, four times seven beats
        {"K": "x.x.....x.x.....x.x.....x.x.", "S": "....x.o.....x.o.....x.oo....", "H": "....x.x.....x.x.....x.x.....",
         "C": "x.........................o."},
        {"K": "x.x.....x.x.....x.x.....x.x.", "S": "....xoxo....xoxo....xoxo....", "H": "....xxxx....xxxx....xxxx....",
         "C": "x.........................o."},
        {"K": "x.x.....x.x.....x.x.....x.x.", "S": "....xoxo....xoxo....xoxo....", "H": "....xxxx....xxxx....xxxx....",
         "C": "x.........................o."},
        {"K": "x.x.....x.x.....x.x.....x.x.", "S": "....xxxx....xxxx............", "H": "....xxxx....xxxx............",
         "T": "....................1.2.3.45", "C": "x..........................."},
        # the loop.  The melody, twice: two bars, then two of held notes
        {"K": "x...xx..x..x.x..x...xx..x..x.x..", "R": "..x...x...x...x...x...x...x...x.",
         "E": "..o.o.o.x.o.o.o.x.o.o.o.x.o.o.o.", "C": "x..............................."},
        {"K": "x...xx..x..x.x..x...xx..x..x....", "R": "..x...x...x...x...x...x...x.....", "S": "............................xoxx",
         "E": "x.o.o.o.x.o.o.o.x.o.o.o.x.o.o.o."},
        {"K": "x...xx..x..x.x..x...xx..x..x.x..", "R": "..x...x...x...x...x...x...x...x.",
         "E": "..o.o.o.x.o.o.o.x.o.o.o.x.o.o.o.", "C": "x..............................."},
        {"K": "x...xx..x..x.x..x...xx..x.......", "R": "..x...x...x...x...x...x.........", "T": "..........................1.2345",
         "E": "x.o.o.o.x.o.o.o.x.o.o.o.x......."},
        # the riff again, twice
        {"K": "x.x.....x.x.....x.x.....x.x.", "S": "....xoxo....xoxo....xoxo....", "H": "....xxxx....xxxx....xxxx....",
         "C": "x.........................o."},
        {"K": "x.x.....x.x.....x.x.....x.x.", "S": "....xoxo....xoxo....xxxx....", "H": "....xxxx....xxxx....xxxx....",
         "C": "x.........................o."},
        # the second melody: a plain beat
        {"K": "x..x....x.x.....x..x....x.x.....", "S": "....x.......x.......x.......x...",
         "H": "x.o.x.o.x.o.x.o.x.o.x.o.x.o.x.o.", "C": "x..............................."},
        {"K": "x..x....x.x.....x..x....x.x.....", "S": "....x.......x.......x.......x.xx",
         "H": "x.o.x.o.x.o.x.o.x.o.x.o.x.o....."},
        {"K": "x..x....x.x.....x..x....x.x.....", "S": "....x.......x.......x.......x...",
         "H": "x.o.x.o.x.o.x.o.x.o.x.o.x.o.x.o.", "C": "x..............................."},
        {"K": "x...x...x...x...x...x...x...x...", "S": "....x.......x...........oooooxxx", "R": "..................x...x.........",
         "H": "x.x.x.x.x.x.x.x.x.x.x.x........."},
        # two short notes and a long one, a step higher the second time
        {"K": "x.x.x...x.x.....x..x....x.x.....", "S": "....x.......x.......x.......x...",
         "H": "....x.o.x.o.x.o.x.o.x.o.x.o.x.o.", "C": "x...o..........................."},
        {"K": "x.x.x...x.x.....x..x....x.......", "S": "....x.......x.......x.......xxxx", "T": "........................1.2.....",
         "H": "....x.o.x.o.x.o.x.o.x.o.........", "C": "x...o..........................."},
    ),
}

PROFILES = {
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
    # Route 26 (the road to the League: Routes 26 and 27), a march like Route 36:
    # the same band on voicegroup152, with drum kit 4's own instruments.
    "firered-route26": {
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
                      # kit 4: Snare13 (soft) and Snare14 are the march's snare here, not
                      # the noise tick other songs use them for; Drum33 the accent
                      "Snare13": {"program": 0, "key": 40, "velocity": 60, "gate": 12},
                      "Snare14": {"program": 0, "key": 40, "velocity": 84, "gate": 12},
                      "Drum33": {"program": 0, "key": 40, "velocity": 104, "gate": 12},
                      "Crash1": {"program": 0, "key": 49, "velocity": 64, "gate": 48},
                  }},
        },
    },
    # The Magnet Train's ride (a jingle of 80 steps that ends, no loop) on voicegroup152, Route 36's band:
    # the arpeggios on PSG squares as in Crystal, the low F a square bass, trumpets for the tune, a real kit.
    "firered-magnettrain": {
        "midi_cfg": "-E -R50 -G152 -V090",
        "pan_width": 24,
        "vibrato_scale": 0.6,
        "channels": {
            "1": {"name": "Arpeggio", "volume": 64, "pan": 20,
                  "velocity": {"base": 64, "per": 4},
                  "program": 80},
            "2": {"name": "Bass / Trumpet", "volume": 92, "pan": 0,
                  "velocity": {"base": 56, "per": 4},
                  "rules": [
                      {"key_max": 55, "program": 81, "volume": 84},
                      {"program": 56},
                  ]},
            "3": {"name": "Run / Bass", "volume": 80, "pan": -8,
                  "velocity": {"base": 100, "per": 0},
                  "program": 81},
            "4": {"name": "Drum kit", "volume": 84, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 108, "gate": 12},
                      "Kick2": {"program": 0, "key": 36, "velocity": 96, "gate": 12},
                      "Snare14": {"program": 0, "key": 40, "velocity": 92, "gate": 12},
                      "Drum27": {"program": 126, "key": 79, "velocity": 92, "gate": 8},
                      "Drum28": {"program": 126, "key": 80, "velocity": 76, "gate": 4},
                      "Drum29": {"program": 126, "key": 78, "velocity": 92, "gate": 8},
                      "Crash2": {"program": 0, "key": 49, "velocity": 80, "gate": 48},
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
    # Champion battle (Crystal's Lance and Red; ours is Champion Silver) on
    # voicegroup158 (mus_vs_champion's), with that song's own lead voices:
    # trumpet for the short stabs and overdrive guitar for the held lead,
    # low distortion guitar / strings harmony, PSG square bass.  Three channels
    # in Crystal and no noise channel: the percussion is this project's own (CHAMPION_DRUMS).
    "firered-championbattle": {
        "midi_cfg": "-E -R50 -G158 -V090",
        "drums_added": CHAMPION_DRUMS,
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [29]},
        "channels": {
            "1": {"name": "Dist guitar / Strings", "volume": 56, "pan": -24,
                  "velocity": {"base": 72, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 48, "volume": 72, "level_add": 6,
                       "velocity": {"base": 56, "per": 4}},
                      {"fade_min": 1, "fade_max": 5, "program": 62},
                      {"program": 48, "volume": 72, "velocity": {"base": 56, "per": 4}},
                  ]},
            "2": {"name": "Trumpet / Overdrive", "volume": 88, "pan": 8,
                  "velocity": {"base": 56, "per": 4},
                  "rules": [
                      {"fade_negative": True, "program": 29, "level_add": 6},
                      {"fade_min": 1, "fade_max": 5, "program": 56, "volume": 92},
                      {"program": 29},
                  ]},
            "3": {"name": "Square bass", "volume": 84, "pan": 0,
                  "velocity": {"base": 120, "per": 0},
                  "program": 81},
        },
    },
    # Kanto gym leader battle (Crystal's) on voicegroup155 (mus_vs_gym_leader's), arranged as FireRed arranged the same
    # theme from Red and Blue: organ and square for the opening run over timpani, overdrive guitar on the riff with a
    # distortion guitar doubling the bass, trumpet and horn on the melody, strings under it, PSG square bass.  Three
    # channels in Crystal and no noise channel: the percussion is this project's own (KANTO_GYM_DRUMS).
    "firered-kantogym": {
        "midi_cfg": "-E -R50 -G155 -V090",
        "drums_added": KANTO_GYM_DRUMS,
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 5, "min_ticks": 48, "programs": [60]},
        "doubles": [
            {"channel": 3, "name": "Timpani", "volume": 92, "pan": 0, "velocity": {"base": 112, "per": 0},
             "program": 47, "spans": [(0, 384)]},
            {"channel": 3, "name": "Bass guitar double", "volume": 58, "pan": 24, "velocity": {"base": 116, "per": 0},
             "program": 62, "transpose": 12, "spans": [(384, 1728), (3264, 3936)]},
        ],
        "channels": {
            "1": {"name": "Dist guitar / Strings", "volume": 58, "pan": -24,
                  "velocity": {"base": 72, "per": 4},
                  "rules": [
                      {"before": 384, "program": 17, "volume": 84},
                      {"fade_negative": True, "program": 48, "volume": 72, "level_add": 6},
                      {"fade_min": 1, "fade_max": 5, "program": 62},
                      {"program": 48, "volume": 72},
                  ]},
            "2": {"name": "Overdrive / Trumpet / Horn", "volume": 90, "pan": 8,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"before": 384, "program": 80, "volume": 64},
                      {"before": 1728, "program": 29, "volume": 84},
                      {"key_min": 84, "program": 48, "volume": 84},
                      {"fade_min": 1, "fade_max": 5, "program": 56},
                      {"program": 60},
                  ]},
            "3": {"name": "Square bass", "volume": 84, "pan": 0,
                  "velocity": {"base": 116, "per": 0},
                  "program": 81},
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
    # National Park on voicegroup187 (mus_sevii_route's, FireRed's open
    # countryside): Crystal's wave melody as flute, the echoing channel-1
    # figures as harp (strings for its held notes), PSG square bass.
    "firered-nationalpark": {
        "midi_cfg": "-E -R50 -G187 -V080",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73, 60]},
        "channels": {
            "1": {"name": "Harp / Strings", "volume": 64, "pan": 24,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade": 8, "program": 48, "volume": 60},
                      {"program": 46},
                  ]},
            # Channels 2 and 3 swap roles in the middle section: channel 2's
            # bass (never above key 66) takes the tune (key 68 and up), and the
            # wave channel drops to a bass line on wave instrument 5.  The tune
            # there goes to mus_sevii_route's French horn.
            "2": {"name": "Square bass / Horn", "volume": 78, "pan": 0,
                  "velocity": {"base": 110, "per": 0},
                  "rules": [
                      {"key_min": 67, "program": 60, "volume": 84,
                       "velocity": {"base": 52, "per": 4}},
                      {"program": 81},
                  ]},
            # program 92 here is a two-cycle wave, so it sounds at the written key
            "3": {"name": "Flute / Wave bass", "volume": 100, "pan": -12,
                  "velocity": {"base": 44, "per": 4},
                  "rules": [
                      {"wave": 5, "program": 92, "volume": 72, "velocity": {"base": 110, "per": 0}},
                      {"program": 73},
                  ]},
            # Kit 3: Kick1 / Kick2 -> sampled kick, Snare14 (the backbeat here)
            # -> solo snare, as Violet City.  Drum28 stays the noise hat.
            # Crash2 (vol 8 fade 4, freq $12 = 65536 Hz clock = gNoiseTable
            # $04 = key 76) is an open-hat hiss: 15-bit noise, longer gate.
            "4": {"name": "Kit + noise hats", "volume": 72, "pan": 0,
                  "drums": {
                      "Kick1": {"program": 0, "key": 36, "velocity": 88, "gate": 12},
                      "Kick2": {"program": 0, "key": 36, "velocity": 100, "gate": 12},
                      "Snare14": {"program": 0, "key": 37, "velocity": 80, "gate": 12},
                      "Drum28": {"program": 126, "key": 80, "velocity": 84, "gate": 4},
                      "Crash2": {"program": 126, "key": 76, "velocity": 84, "gate": 24},
                  }},
        },
    },
    # Bug-Catching Contest on voicegroup141 (mus_cycling's, FireRed's other
    # jaunty theme): Crystal's wave melody as flute, channel 2's oom-pah as
    # PSG square bass (low notes) and accordion (the chord notes), channel 1's
    # off-beat stabs as nylon guitar and its held counter-line as trumpet.
    "firered-bugcontest": {
        "midi_cfg": "-E -R50 -G141 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73, 56]},
        "channels": {
            "1": {"name": "Guitar / Trumpet", "volume": 64, "pan": 24,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"fade_min": 1, "fade_max": 3, "program": 24, "volume": 70},
                      {"program": 56},
                  ]},
            "2": {"name": "Bass / Accordion", "volume": 60, "pan": -16,
                  "velocity": {"base": 64, "per": 4},
                  "rules": [
                      {"key_max": 59, "program": 81, "volume": 78, "velocity": {"base": 110, "per": 0}},
                      {"program": 21},
                  ]},
            "3": {"name": "Flute", "volume": 100, "pan": 0,
                  "velocity": {"base": 44, "per": 4},
                  "program": 73},
            # Kit 4, all short 15-bit noise like FireRed's hats: Snare14 is the
            # steady eighth-note tick (key 72), Snare13 the softer one (key 68),
            # Drum33 is Snare14 at volume 10.  Crash1 (vol 8 fade 8, long) ->
            # the kit's sampled crash cymbal.
            "4": {"name": "Noise percussion", "volume": 80, "pan": 0,
                  "drums": {
                      "Snare13": {"program": 126, "key": 68, "velocity": 81, "gate": 4},
                      "Snare14": {"program": 126, "key": 72, "velocity": 81, "gate": 4},
                      "Drum33": {"program": 126, "key": 72, "velocity": 104, "gate": 4},
                      "Crash1": {"program": 0, "key": 49, "velocity": 64, "gate": 48},
                  }},
        },
    },
    # Burned Tower on voicegroup173, Dark Cave's voices: nylon guitar for the
    # short stabs and strings for the held notes, organ lead, fretless bass.
    "firered-burnedtower": {
        "midi_cfg": "-E -R50 -G173 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [17]},
        "channels": {
            "1": {"name": "Guitar / Strings", "volume": 64, "pan": 24,
                  "velocity": {"base": 60, "per": 4},
                  "rules": [
                      {"fade": 0, "program": 48, "volume": 62},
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
            # HiHat1 as in FIRERED_NOISE_TRACK.  Snare5 (vol 8 fade 2, freq $23
            # = 524288/3/8 = 21845 Hz clock = gNoiseTable $16 = key 70).
            "4": {"name": "Noise percussion", "volume": 80, "pan": 0,
                  "drums": {
                      "HiHat1": {"program": 126, "key": 79, "velocity": 81, "gate": 4},
                      "Snare5": {"program": 126, "key": 70, "velocity": 81, "gate": 12},
                  }},
        },
    },
    # Olivine Lighthouse on voicegroup172 (Vermilion's, the seaside town):
    # harp for the decaying counter-line, flute lead, PSG wave bass.
    "firered-lighthouse": {
        "midi_cfg": "-E -R50 -G172 -V090",
        "pan_width": 32,
        "vibrato": "explicit",
        "vibrato_explicit": {"lfos": 44, "mod": 6, "min_ticks": 48, "programs": [73]},
        "channels": {
            "1": {"name": "Harp", "volume": 64, "pan": 24,
                  "velocity": {"base": 64, "per": 4},
                  "program": 46},
            "2": {"name": "Flute", "volume": 100, "pan": 0,
                  "velocity": {"base": 40, "per": 4},
                  "program": 73},
            # program 92 here is a two-cycle wave (09.pcm), so it sounds at the written key
            "3": {"name": "Wave bass", "volume": 60, "pan": -16,
                  "velocity": {"base": 110, "per": 0},
                  "program": 92},
            # Drumkit 0: Snare5/6/7 are vol 8 fade 2 hisses at freq $23/$25/$26
            # = 21845 / 13107 / 10923 Hz clock = gNoiseTable $16 / $25 / $26
            # = keys 70 / 67 / 66.  Triangle1 as in FIRERED_NOISE_TRACK.
            "4": {"name": "Noise percussion", "volume": 80, "pan": 0,
                  "drums": {
                      "Triangle1": {"program": 127, "key": 72, "velocity": 81, "gate": 4},
                      "Snare5": {"program": 126, "key": 70, "velocity": 81, "gate": 12},
                      "Snare6": {"program": 126, "key": 67, "velocity": 81, "gate": 12},
                      "Snare7": {"program": 126, "key": 66, "velocity": 81, "gate": 12},
                  }},
        },
    },
}


# Red and Blue's last battle as the Game Boy played it, for BLUE on MT. SILVER (an exception to ADR 0002): voicegroup191's
# squares and wave.  Velocity 8 * level + 4 with both volumes at 127 starts the GBA's envelope at exactly that level.
# A swell rises from silence on the GBA, so its step time is chosen to reach full volume when the Game Boy's would.
def _gameboy_square(first: int) -> list[Json]:
    swells = {-2: 1, -4: 3, -5: 3, -6: 4, -7: 7}        # the song's (4,-2) (4,-4) (5,-5) (5,-6) (1,-7)
    return ([{"fade": f, "program": first + f} for f in range(8)]
            + [{"fade": f, "program": first + 7 + t, "level_add": 15} for f, t in swells.items()])


PROFILES["gameboy-finalbattle"] = {
    "midi_cfg": "-E -R0 -G191 -V127",
    "vibrato_scale": 1.0,
    "channels": {
        "1": {"name": "Square 1", "volume": 127, "pan": 0, "velocity": {"base": 4, "per": 8}, "rules": _gameboy_square(0)},
        "2": {"name": "Square 2", "volume": 127, "pan": 0, "velocity": {"base": 4, "per": 8}, "rules": _gameboy_square(16)},
        # the GBA's wave channel has the Game Boy's octave drop built in, hence +12
        "3": {"name": "Wave", "volume": 127, "pan": 0, "transpose": 12, "velocity": {"base": 4, "per": 8}, "program": 31},
    },
}


# Crystal's Champion theme (Lance's and Red's) the same way, for PROF. OAK since 2026-12-21: both squares at 75% duty
# as in the song, its wave 4 on voice 32.
PROFILES["gameboy-championbattle"] = {
    **PROFILES["gameboy-finalbattle"],
    "channels": {**PROFILES["gameboy-finalbattle"]["channels"],
                 "3": {**PROFILES["gameboy-finalbattle"]["channels"]["3"], "program": 32}},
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
    if not songs:                                   # pokered keeps its headers in another file: Music_X_Ch1, _Ch2, ...
        for name in labels:
            if m := re.fullmatch(r"(\w+)_Ch([1-4])", name):
                songs.setdefault(m[1], {})[int(m[2])] = name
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
    if note.start >= rule.get("before", note.start + 1):
        return False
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
        raise ConvertError("profile channel %d needs 'program' or 'rules'" % chan_no)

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

    # "doubles": a channel played again by a second instrument, in the given spans of ticks only
    doubles = profile.get("doubles", [])
    parts = [(no, profile["channels"].get(str(no)), no - 1) for no in sorted(runs) if no not in profile.get("mute_channels", [])]
    parts += [(d["channel"], d, len(runs) + i) for i, d in enumerate(doubles)]
    for no, cfg, midi_chan in parts:
        if cfg is None:
            raise ConvertError("profile has no entry for channel %d" % no)
        r = runs[no]
        notes = extend_channel(r, end)
        if "spans" in cfg:
            notes = [n for n in notes if any(a <= n.start < b for a, b in cfg["spans"])]
        tb = TrackBuilder(midi_chan, cfg.get("name", "Channel %d" % no))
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
        if midi_chan < len(runs):
            report["channels"][no] = {
                "notes": count,
                "loop_start": r.loop_start, "loop_end": r.loop_end,
                "own_loop_len": None if r.loop_start is None else r.loop_end - r.loop_start,
            }

    added = profile.get("drums_added")
    if added:
        tracks += added_drum_tracks(added, len(runs) + len(doubles), end, loop_start)
        report["drums_added"] = len(added["bars"])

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


def added_drum_tracks(part: Json, first_chan: int, end: int, loop_start: int | None) -> list[bytes]:
    """The tracks of a drum part this project wrote (see CHAMPION_DRUMS): one per voice."""
    bar, step = PPQN * 4, PPQN // 4
    bars = part["bars"]
    whole = -(-end // bar)                                   # the last bar may be cut short; its lanes must rest there
    if (sorted(bars) != list(range(whole)) or (loop_start or 0) % bar
            or any(v[end % bar // step:].strip(".") for v in bars[whole - 1].values() if end % bar)):
        raise ConvertError("the added drum part has bars %d-%d; the song has %d to its end (tick %d)"
                           % (min(bars), max(bars), whole, end))
    out = []
    for i, voice in enumerate(v for k, v in part.items() if k != "bars"):
        tb = TrackBuilder(first_chan + i, voice["name"])
        for tick in sorted({0, loop_start or 0}):            # again at the loop point: the player keeps its state
            tb.program(tick, voice["program"], True)
            tb.cc(tick, 7, voice["volume"], True)
            tb.cc(tick, 10, 64, True)
        for b in sorted(bars):
            for lane, pattern in bars[b].items():
                cfg = voice.get(lane)
                if cfg is None:
                    continue
                for n, c in enumerate(pattern):
                    if c == ".":
                        continue
                    key, vel = (cfg["keys"][c], cfg["velocity"]) if "keys" in cfg else (cfg["key"], cfg[c])
                    tb.note(b * bar + n * step, voice["gate"], key, vel)
        out.append(track_chunk(tb.ev))
    return out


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
    tools/reclamation.py music SONG.asm OUT.mid [--profile NAME] [--song Music_Label]
    tools/reclamation.py music --check OUT.mid      (parse a MIDI back, print stats)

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
    The converter always works in sounding pitch; a profile can transpose a part.

    Profiles
    --------
    A profile says how each Crystal channel becomes a MIDI track (see PROFILES;
    FireRed's sampled instruments, ADR 0002).
    Per channel:
    name       track name
    volume     CC7 (0-127)
    pan        CC10 offset from centre (-64..63), or "auto" to follow the
               song's stereo_panning commands scaled by profile["pan_width"]
    transpose  semitones added to every note
    velocity   {"base": b, "per": p}  -> velocity = b + p * level, where level
               is the Crystal volume as a 0-15 nibble (wave channel volumes
               1/2/3 count as 15/8/4)
    program    fixed MIDI program, or
    rules      list of dicts; the first one whose conditions all match a note
               wins.  Conditions: duty, if_volume, fade, fade_min, fade_max,
               fade_negative, wave, before (tick),
               key_min, key_max (sounding MIDI key before transpose).
               Results: program, transpose, volume, velocity, level_add.
    drums      (noise channel) {drum name from drumkits.asm: {"program", "key",
               "velocity", "gate" (ticks)} or {"drop": true}}; an exact name
               wins over a name-prefix entry ("Snare"), then "default".  With
               no match the conversion stops rather than guessing.
    """
    ap = argparse.ArgumentParser(prog='tools/reclamation.py music', description=cmd_music.__doc__.split("\n\n")[0])
    ap.add_argument("input", nargs="?")
    ap.add_argument("output", nargs="?")
    ap.add_argument("--profile", default="firered", choices=sorted(PROFILES))
    ap.add_argument("--song", help="song header label if the file holds several")
    ap.add_argument("--check", metavar="MID", help="parse a MIDI file back and print stats")
    args = ap.parse_args(argv)
    try:
        if args.check:
            check_midi(args.check)
            return 0
        if not args.input or not args.output:
            ap.error("input .asm and output .mid are required")
        convert(args.input, args.output, PROFILES[args.profile], args.song)
    except ConvertError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    return 0
