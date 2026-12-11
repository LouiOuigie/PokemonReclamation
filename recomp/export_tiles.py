#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# ///
"""Tilesets of the ROM hack (pokeTBD/) for the native mod, in the form the engine's importer reads.

    recomp/export_tiles.py         writes recomp/mod/tilesets/NAME.bin and recomp/mod/tiles_demo_map.lua

The engine builds its tile pictures from FireRed's ROM and has no tilesets for mods. The ROM hack
appends its own metatiles to FireRed's tilesets (from Route 35 on), so the mod builds those
tilesets itself at load (recomp/mod/tilesets.lua) with the importer's own functions. They read a
ROM; this writes each tileset as a small stand-in for one:

    "TBDT"  u32 tile bytes  u32 metatile bytes  u32 attribute bytes
    tiles        4 bits a pixel, 32 bytes a tile, as on the cartridge (not compressed)
    palettes     16 palettes of 16 colours, 2 bytes each (blue-green-red, 5 bits each)
    metatiles    metatiles.bin as it is (8 two-byte tile entries each)
    attributes   metatile_attributes.bin as it is (4 bytes each)

The files are small (33 KB for a primary tileset, 5 to 18 KB for a secondary one) and made only from pokeTBD/: commit them, or
run this again after the ROM hack's tilesets change.

The second output is the spot check's maps, through recomp/export_maps.py's own `export`, without
their people, signs and step triggers, which that exporter cannot carry yet: Route 35 (the first
map with an appended metatile) and Will's room (a tileset that is entirely the ROM hack's).
"""
import importlib.util
import json
import os
import struct

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'pokeTBD')
OUT = os.path.join(ROOT, 'recomp', 'mod', 'tilesets')
DEMO_OUT = os.path.join(ROOT, 'recomp', 'mod', 'tiles_demo_map.lua')

# The name the mod loads a tileset by -> its folder in the ROM hack.
TILESETS = {'general': 'primary/general', 'pallet_town': 'secondary/pallet_town',
            'building': 'primary/building', 'johto_league': 'secondary/johto_league'}
# The spot check's maps: ROM hack map name -> (engine map id, the mod's tileset pair).
DEMOS = {'Route35': ('FR_ROUTE35', 'tbd_pallet_outdoor'),
         'JohtoLeague_WillsRoom': ('FR_JOHTO_LEAGUE_WILLS_ROOM', 'tbd_johto_league')}


def tiles_4bpp(path: str) -> bytes:
    """tiles.png (16 colours, 8x8 tiles in rows) -> 32 bytes a tile: 4 bytes a row, the left
    pixel of each two in the low half of its byte."""
    image = Image.open(path)
    assert image.mode == 'P' and image.width % 8 == 0 and image.height % 8 == 0, (path, image.mode, image.size)
    pixels = image.load()
    out = bytearray()
    for tile_y in range(0, image.height, 8):
        for tile_x in range(0, image.width, 8):
            for y in range(8):
                for x in range(0, 8, 2):
                    left, right = pixels[tile_x + x, tile_y + y], pixels[tile_x + x + 1, tile_y + y]
                    assert left < 16 and right < 16, path
                    out.append(left | right << 4)
    return bytes(out)


def palette(path: str) -> bytes:
    """A JASC .pal file (16 lines of "red green blue") -> 16 colours of 5 bits a channel."""
    with open(path, encoding='ascii') as f:
        lines = f.read().split()
    assert lines[:3] == ['JASC-PAL', '0100', '16'], path
    values = [int(v) for v in lines[3:]]
    assert len(values) == 48, path
    return b''.join(struct.pack('<H', values[i] >> 3 | values[i + 1] >> 3 << 5 | values[i + 2] >> 3 << 10)
                    for i in range(0, 48, 3))


def export_tileset(name: str, folder: str) -> int:
    base = os.path.join(GAME, 'data', 'tilesets', folder)
    tiles = tiles_4bpp(os.path.join(base, 'tiles.png'))
    palettes = b''.join(palette(os.path.join(base, 'palettes', f'{i:02d}.pal')) for i in range(16))
    with open(os.path.join(base, 'metatiles.bin'), 'rb') as f:
        metatiles = f.read()
    with open(os.path.join(base, 'metatile_attributes.bin'), 'rb') as f:
        attributes = f.read()
    assert len(metatiles) // 16 == len(attributes) // 4, name
    data = b'TBDT' + struct.pack('<3I', len(tiles), len(metatiles), len(attributes)) + tiles + palettes + metatiles + attributes
    with open(os.path.join(OUT, name + '.bin'), 'wb') as f:
        f.write(data)
    print(f'{name}: {len(tiles) // 32} tiles, {len(metatiles) // 16} metatiles, {len(data)} bytes')
    return len(metatiles) // 16


def export_demo_maps() -> None:
    spec = importlib.util.spec_from_file_location('export_maps', os.path.join(ROOT, 'recomp', 'export_maps.py'))
    maps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(maps)
    read = maps.read

    def read_without_events(path: str) -> str:
        """A map's own file without the things the exporter asserts on (trainers, hidden items)."""
        text = read(path)
        if path.endswith('/map.json') and path.split('/')[-2] in DEMOS:
            info = json.loads(text)
            info['object_events'], info['bg_events'], info['coord_events'] = [], [], []
            text = json.dumps(info)
        return text

    maps.read = read_without_events
    maps.scripts = lambda name: ({}, {}, [])
    maps.texts = lambda name: {}
    layouts = {entry['id']: entry for entry in json.loads(read('data/layouts/layouts.json'))['layouts'] if entry}
    out = {}
    for name, (map_id, pair) in DEMOS.items():
        layout = layouts[json.loads(read(f'data/maps/{name}/map.json'))['layout']]
        # The exporter knows only FireRed's own pairs; the pair is replaced below.
        maps.PAIRS[(layout['primary_tileset'], layout['secondary_tileset'])] = (pair, None)
        record = maps.export(name, layouts)[0]
        del record['tileset']  # the engine names it after the pair (tilesets.lua)
        record['showMapName'] = 0  # its landmark is not registered in this spot check
        out[map_id] = record
        print(f'{map_id}: {record["width"]}x{record["height"]} on {pair}')
    with open(DEMO_OUT, 'w', encoding='utf-8') as f:
        f.write('-- Written by recomp/export_tiles.py from pokeTBD/ (the tileset spot check). Do not edit.\n')
        f.write('return ' + maps.lua(out) + '\n')


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    for name, folder in TILESETS.items():
        export_tileset(name, folder)
    export_demo_maps()


if __name__ == '__main__':
    main()
