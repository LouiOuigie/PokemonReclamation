"""The Johto League: its tileset, the rooms of Will, Dori and Karen, and the League's six maps."""
import colorsys, json, os, shutil, struct
from collections.abc import Callable, Sequence
from gen.common import SOLID, append_tileset, layout_entry, layouts_json_upsert, load, write_layout_bins
from gen.route27 import add_to_group, warp
from gen.route45 import obj
from reclamation import GAME, Renderer, Tileset, tileset_dirs

# ---------------------------------------------------------------------------------------------
# The tileset
#
# The Johto League stands in the same Indigo Plateau as Kanto's, but the rooms are its own maps
# (the Lockout decides which League the Center's door leads to). Andrew's room is Bruno's and the
# Champion's room and Hall of Fame are FireRed's, layouts and all. Will, Dori and Karen have rooms
# after Crystal's (the project owner, 2026-12-09): a platform over a pool, a garden, a walkway over
# a dark pit. They are drawn with gTileset_JohtoLeague, a copy of FireRed's League tileset:
#   - without the Champion's room's metatiles (0x380 on), whose numbers ours take;
#   - palette 8 (Lorelei's blue) turned violet for Will, 10 (Agatha's purple) with a stone floor
#     for Dori, 11 a dark copy of Lorelei's for Karen;
#   - palette 9: Will's pool (the outdoor water, turned violet) and Karen's pit;
#   - palette 12: Dori's garden (the outdoor grass, flowers and round bush, in their own colours).
SRC = 'data/tilesets/secondary/pokemon_league'
DST = 'data/tilesets/secondary/johto_league'
ORIG_TILES, KEEP_METATILES = 352, 0x100      # tiles.png's 22 rows (340 tiles and 12 blank)
FIRST = 0x280 + KEEP_METATILES
PAL_WILL, PAL_POOL, PAL_DORI, PAL_KAREN, PAL_GARDEN = 8, 9, 10, 11, 12
GRASS, GRASS_TUFT, FLOWER, BUSH, WATER = 0x011, 0x001, 0x004, 0x005, 0x12B      # gTileset_General
POOL_SHADE, PIT_SHADE, PIT = 12, 13, 14                                         # palette 9's own colours
RGB = tuple[int, int, int]


def recolour(cols: Sequence[RGB], fn: Callable[[float, float, float], tuple[float, float, float]]) -> list[RGB]:
    """Every coloured (not grey) entry of a palette through fn(h, s, v) -> (h, s, v)."""
    out = []
    for c in cols:
        h, s, v = colorsys.rgb_to_hsv(*(k / 255 for k in c))
        if s > 0.12:
            c = tuple(round(k * 255) for k in colorsys.hsv_to_rgb(*fn(h, s, v)))
        out.append(c)
    return out


def write_pal(n: int, cols: Sequence[RGB]) -> None:
    assert len(cols) == 16
    with open(os.path.join(GAME, DST, 'palettes/%02d.pal' % n), 'w', newline='') as fh:
        fh.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % tuple(c) for c in cols))


def flat(r: Renderer, mid: int) -> list[list[RGB]]:
    """A metatile's 16x16 pixels, both layers flattened."""
    img = r.metatile(mid)
    return [[img.getpixel((x, y)) for x in range(16)] for y in range(16)]


def build_tileset() -> dict[str, int]:
    """Write gTileset_JohtoLeague's files; return its new metatiles by name (and 'karen': {old: new})."""
    src, dst = os.path.join(GAME, SRC), os.path.join(GAME, DST)
    os.makedirs(os.path.join(dst, 'palettes'), exist_ok=True)
    for f in ('tiles.png', 'metatiles.bin', 'metatile_attributes.bin'):
        shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    for n in range(16):
        shutil.copyfile(os.path.join(src, 'palettes/%02d.pal' % n), os.path.join(dst, 'palettes/%02d.pal' % n))
    d = tileset_dirs()
    league = Tileset(SRC)
    outdoor = Renderer(Tileset(d['gTileset_General']), Tileset(d['gTileset_FuchsiaCity']))

    tiles, metas, attrs, names = [], [], [], {}

    def tile(g: list[list[int]]) -> int:
        if g not in tiles:
            tiles.append(g)
        return 640 + ORIG_TILES + tiles.index(g)

    def add(name: str, pal: int, g: list[list[int]]) -> None:
        names[name] = FIRST + len(attrs)
        metas.extend(tile([row[qx:qx + 8] for row in g[qy:qy + 8]]) | pal << 12 for qy in (0, 8) for qx in (0, 8))
        metas.extend([0, 0, 0, 0])
        attrs.append(0)

    # Dori's garden: outdoor metatiles in their own colours
    garden = {'grass': flat(outdoor, GRASS), 'tuft': flat(outdoor, GRASS_TUFT), 'flower': flat(outdoor, FLOWER),
              'bush': flat(outdoor, BUSH)}
    gcols = sorted({c for g in garden.values() for row in g for c in row})
    assert len(gcols) <= 15, len(gcols)
    write_pal(PAL_GARDEN, [(255, 0, 255)] + gcols + [(0, 0, 0)] * (15 - len(gcols)))
    for name, g in garden.items():
        add(name, PAL_GARDEN, [[1 + gcols.index(c) for c in row] for row in g])

    # Will's pool (the outdoor water turned violet) and Karen's pit, with the shadow of the floor above
    water = flat(outdoor, WATER)
    wcols = sorted({c for row in water for c in row})
    assert len(wcols) < POOL_SHADE, len(wcols)
    violet = recolour(wcols, lambda h, s, v: (h + 0.19, s * 0.85, v * 0.92))
    pal = [(255, 0, 255)] + violet + [(0, 0, 0)] * (15 - len(violet))
    pal[POOL_SHADE], pal[PIT_SHADE], pal[PIT] = (74, 49, 123), (49, 41, 74), (16, 16, 24)
    write_pal(PAL_POOL, pal)
    pool = [[1 + wcols.index(c) for c in row] for row in water]
    shade = lambda g, k, plain: [[k if y < 3 or (y == 3 and x % 2) or (y == 4 and x % 4 == 0) else plain or g[y][x]
                                  for x in range(16)] for y in range(16)]
    add('pool', PAL_POOL, pool)
    add('pool_top', PAL_POOL, shade(pool, POOL_SHADE, 0))
    add('pit', PAL_POOL, [[PIT] * 16 for _ in range(16)])
    add('pit_top', PAL_POOL, shade(None, PIT_SHADE, PIT))

    # Karen's room is Lorelei's drawn with palette 11
    names['karen'] = {}
    for i in range(KEEP_METATILES):
        e = league.metatiles[i * 8:i * 8 + 8]
        if any(v >> 12 == PAL_WILL for v in e):
            names['karen'][0x280 + i] = FIRST + len(attrs)
            metas.extend((v & 0xFFF) | PAL_KAREN << 12 if v >> 12 == PAL_WILL else v for v in e)
            attrs.append(league.attrs[i])
    assert FIRST + len(attrs) <= 0x400 and ORIG_TILES + len(tiles) <= 384, (len(attrs), len(tiles))
    append_tileset(dst, ORIG_TILES, KEEP_METATILES, tiles, metas, attrs)

    ice = league.pals[PAL_WILL]
    write_pal(PAL_WILL, recolour(ice, lambda h, s, v: (h + 0.2, s, v)))
    dark = recolour(ice, lambda h, s, v: (0.72, s * 0.55, v * 0.42))
    dark[11], dark[12] = (164, 49, 74), (123, 33, 57)                      # the court's emblem
    write_pal(PAL_KAREN, dark)
    stone = list(league.pals[PAL_DORI])
    stone[13], stone[14], stone[15] = (230, 226, 197), (213, 205, 172), (189, 180, 148)
    write_pal(PAL_DORI, stone)
    print('johto_league tileset: %d new tiles, %d new metatiles from %s' % (len(tiles), len(attrs), hex(FIRST)))
    return names


# ---------------------------------------------------------------------------------------------
# The rooms
#
# A room is FireRed's 13x13 League room three rows deeper (13x16): rows 0-2 the top wall with the
# door at (6,1) (6,2), rows 3-12 the floor, rows 13-15 the bottom wall with the entry at (6,15).
# Plans are the floor's ten rows, x 1-11 (x 0 and 12 are the wall lights): '.' floor, '~' pool or
# pit (solid), 'g' grass, 't' grass tuft, 'f' flowers, 'B' bush (solid). The court (the battle
# markings, FireRed's rows 4-9, x 4-8) is drawn wherever the plan has floor.
W = 13
WILL_MOAT = ['~~~~...~~~~'] * 3
KAREN = ['...........',
         '...........',
         '~.........~',
         '~.........~',
         '~.........~',
         '~.........~',
         '~.........~',
         '~~~~...~~~~',
         '~~~~...~~~~',
         '~~~~...~~~~']
DORI = ['gt.......gf',
        'Bg.......gB',
        'gf.......tg',
        'tg.......gf',
        'fg.......gt',
        'Bt.......fB',
        'gg.......gg',
        'gftg...gtfg',
        'tgBg...gBgt',
        'gfgt...tgfg']


def room(src_name: str, plan: list[str], names: dict, pool: str = 'pool', keep_rows: int = 0) -> list[list[int]]:
    """keep_rows: how many of the source room's floor rows (from row 3) are kept as they are."""
    src = load(src_name, W)
    floor, top = src[5][1], src[3][1]
    rows = [list(r) for r in src[:3]]
    rows[2][2], rows[2][10] = src[12][2], src[12][10]            # no pillars: plain wall where their tops were
    for j, line in enumerate(plan):
        y = 3 + j
        row = [src[min(y, 4)][0]]
        for x in range(1, 12):
            c = line[x - 1]
            if c == '.':
                row.append((src[3][x] if x in (5, 6, 7) else top) if y == 3 else src[y][x] if 4 <= y <= 9 and 4 <= x <= 8 else floor)
            elif c == '~':
                above = plan[j - 1][x - 1] if j else '.'
                row.append(names[pool + ('' if above == '~' else '_top')] | SOLID)
            else:
                row.append(names[{'g': 'grass', 't': 'tuft', 'f': 'flower', 'B': 'bush'}[c]] | (SOLID if c == 'B' else 3 << 12))
        row.append(src[min(y, 4)][12])
        rows.append(row)
    if keep_rows:
        rows[2] = list(src[2])
        rows[3:3 + keep_rows] = [list(r) for r in src[3:3 + keep_rows]]
    return rows + [list(r) for r in src[10:13]]


def league_map(name: str, layout: str, music: str, scene: str, objects: list[dict], warps: list[dict]) -> None:
    m = {"id": 'MAP_JOHTO_LEAGUE_' + name.upper(), "name": 'JohtoLeague_' + NAMES[name], "layout": layout, "music": music,
         "region_map_section": "MAPSEC_POKEMON_LEAGUE", "requires_flash": False, "weather": "WEATHER_NONE",
         "map_type": "MAP_TYPE_INDOOR", "allow_cycling": False, "allow_escaping": False, "allow_running": False,
         "show_map_name": False, "floor_number": 0, "battle_scene": scene, "connections": None,
         "object_events": objects, "warp_events": warps, "coord_events": [], "bg_events": []}
    d = os.path.join(GAME, 'data/maps', m['name'])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.json'), 'w') as fh:
        json.dump(m, fh, indent=2)
        fh.write('\n')
    add_to_group(m['name'])


NAMES = {'wills_room': 'WillsRoom', 'doris_room': 'DorisRoom', 'andrews_room': 'AndrewsRoom', 'karens_room': 'KarensRoom',
         'champions_room': 'ChampionsRoom', 'hall_of_fame': 'HallOfFame'}
# Walking sprites are FireRed stand-ins (none of the four has one of their own).
MEMBERS = [('wills_room', 'Will', 'COOLTRAINER_M', 'MUS_GYM', 'LORELEI'),
           ('doris_room', 'Dori', 'DORI', 'MUS_GYM', 'LANCE'),
           ('andrews_room', 'Andrew', 'ANDREW', 'MUS_ROCKET_HIDEOUT', 'BRUNO'),
           ('karens_room', 'Karen', 'BEAUTY', 'MUS_VICTORY_ROAD', 'AGATHA')]


def gen_johto_league(argv: Sequence[str] = ()) -> None:
    """Generate gTileset_JohtoLeague, the rooms of Will, Dori and Karen, and the League's six map.json files."""
    names = build_tileset()
    will = room('PokemonLeague_LoreleisRoom', ['...........'] * 7 + WILL_MOAT, names, keep_rows=7)
    dori = room('PokemonLeague_AgathasRoom', DORI, names)
    karen = [[names['karen'].get(b & 0x3FF, b & 0x3FF) | (b & ~0x3FF) for b in row]
             for row in room('PokemonLeague_LoreleisRoom', KAREN, names, pool='pit')]
    entries = []
    for key, rows in (('wills_room', will), ('doris_room', dori), ('karens_room', karen)):
        lname = 'JohtoLeague_' + NAMES[key]
        write_layout_bins(lname, rows, 'PokemonLeague_LoreleisRoom')
        entries.append(layout_entry(lname, 'LAYOUT_JOHTO_LEAGUE_' + key.upper(), rows, 'gTileset_Building', 'gTileset_JohtoLeague'))
    layouts_json_upsert(entries)

    for i, (key, who, gfx, music, scene) in enumerate(MEMBERS):
        own = key != 'andrews_room'
        back = ('MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F', 1) if i == 0 else ('MAP_JOHTO_LEAGUE_' + MEMBERS[i - 1][0].upper(), 1)
        on = 'MAP_JOHTO_LEAGUE_' + (MEMBERS[i + 1][0] if i < 3 else 'champions_room').upper()
        league_map(key, 'LAYOUT_JOHTO_LEAGUE_' + key.upper() if own else 'LAYOUT_POKEMON_LEAGUE_BRUNOS_ROOM', music,
                   'MAP_BATTLE_SCENE_' + scene,
                   [obj(gfx, 6, 5, f'JohtoLeague_{NAMES[key]}_EventScript_{who}') | {"elevation": 3}],
                   [warp(6, 15 if own else 12, *back), warp(6, 2, on, 0)])
    league_map('champions_room', 'LAYOUT_POKEMON_LEAGUE_CHAMPIONS_ROOM', 'MUS_VICTORY_ROAD', 'MAP_BATTLE_SCENE_NORMAL',
               [obj('SILVER', 6, 8, '0x0', flag='FLAG_TEMP_6') | {"elevation": 3, "local_id": "LOCALID_JOHTO_CHAMPIONS_ROOM_SILVER"},
                obj('PROF_OAK', 6, 15, '0x0', 'FACE_UP', flag='FLAG_HIDE_OAK_IN_CHAMP_ROOM')
                | {"elevation": 0, "local_id": "LOCALID_JOHTO_CHAMPIONS_ROOM_PROF_OAK"}],
               [warp(6, 19, 'MAP_JOHTO_LEAGUE_KARENS_ROOM', 1) | {"elevation": 3},
                warp(6, 2, 'MAP_JOHTO_LEAGUE_HALL_OF_FAME', 0) | {"elevation": 3}])
    league_map('hall_of_fame', 'LAYOUT_POKEMON_LEAGUE_HALL_OF_FAME', 'MUS_SLOW_PALLET', 'MAP_BATTLE_SCENE_NORMAL',
               [obj('PROF_OAK', 6, 4, '0x0') | {"elevation": 3, "local_id": "LOCALID_JOHTO_HALL_OF_FAME_PROF_OAK"}],
               [warp(5, 12, 'MAP_JOHTO_LEAGUE_CHAMPIONS_ROOM', 1) | {"elevation": 3}])
