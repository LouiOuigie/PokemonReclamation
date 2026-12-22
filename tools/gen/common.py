"""What the map generators share: reading and writing layout blocks (jmap), plan letters,
the Map drawing helper, reachability, and appending tiles to a FireRed tileset."""
import json, os, shutil, struct
from collections.abc import Iterable, Sequence
from reclamation import GAME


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
    def __init__(self, plan: list[str], ground: str = 'pallet',
                 up: tuple[list[str], int] | None = None, down: tuple[list[str], int] | None = None,
                 left: tuple[list[str], int] | None = None, right: tuple[list[str], int] | None = None) -> None:
        """up/down/left/right: the plan of the connected map on that side and its connection offset
        (as in map.json: above or below, its x 0 is our x OFFSET; left or right, its y 0 is our y
        OFFSET), so trees and shores at the seam continue into it or end, as they do on the map."""
        self.g = GROUND[ground]
        self.plan = plan
        self.up, self.down, self.left, self.right = up, down, left, right
        self.W, self.H = len(plan[0]), len(plan)
        for i, r in enumerate(plan):
            assert len(r) == self.W, ('row length', i, len(r))
        self.pathlike = set()
        self.warnings = []
        self.stamped = set()     # cells a building was stamped over
        self.m = None

    def at(self, x: int, y: int, outside: str = 'T') -> str:
        if 0 <= x < self.W and 0 <= y < self.H:
            return self.plan[y][x]
        side, ny = (self.up, y + len(self.up[0])) if y < 0 and self.up else \
            (self.down, y - self.H) if y >= self.H and self.down else (None, 0)
        if side and 0 <= x < self.W:
            plan, off = side
            if 0 <= ny < len(plan) and 0 <= x - off < len(plan[0]):
                return plan[ny][x - off]
        side, nx = (self.left, x + len(self.left[0][0])) if x < 0 and self.left else \
            (self.right, x - self.W) if x >= self.W and self.right else (None, 0)
        if side and 0 <= y < self.H:
            plan, off = side
            if 0 <= y - off < len(plan) and 0 <= nx < len(plan[0]):
                return plan[y - off][nx]
        return outside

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
                self.stamped.add((x + i, y + j))

    def check(self) -> None:
        """Stop if the plan has a spot FireRed's tiles can't draw cleanly. These used to be printed
        and ignored, and reached play-tests as missing shorelines. Water above a stamped building
        is fine: the building hides where the lip would be."""
        bad = [w for w in self.warnings
               if not (w[0] == 'water above non-grass' and (w[1], w[2] + 1) in self.stamped)]
        if bad:
            raise SystemExit(f'the map plan needs fixing at (problem, x, y): {bad}')

    def write(self, name: str) -> None:
        self.check()
        out = write_layout_bins(name, self.m, TREE_BORDER)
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


def gate_ew(mp: Map, x: int, y: int) -> None:
    """East-west gate building from Route 8, 8x6 (last row is the fence). The side entrance
    tiles are (x, y+3) on the west face and (x+7, y+3) on the east face."""
    mp.stamp(load('Route8', 72), 0, 7, 8, 6, x, y)


def shore_lips(plan: list[str], boxes: Iterable[tuple[int, int, int, int]] = ()) -> list[str]:
    """FireRed draws water's south shore as a lip on the grass cell below the water. Crystal's
    water often ends straight onto trees or bushes, which have no lip: the bottom water cell of
    each such column becomes grass, so the lip has somewhere to go. Cells under a building to be
    stamped (BOXES: x, y, w, h) are left alone."""
    boxes = list(boxes)
    inside = lambda x, y: any(x0 <= x < x0 + w and y0 <= y < y0 + h for x0, y0, w, h in boxes)
    out = [list(r) for r in plan]
    for y in range(len(out) - 1):
        for x, c in enumerate(out[y]):
            if c == '~' and out[y + 1][x] not in '.~RW' and not inside(x, y) and not inside(x, y + 1):
                out[y][x] = '.'
    return [''.join(r) for r in out]


def no_cut_trees(plan: list[str], boxes: Iterable[tuple[int, int, int, int]]) -> list[str]:
    """Plan 'T' cells whose 2x2 tree overlaps a box (x, y, w, h) that a building will be stamped
    over become bushes 'F', so no half tree is left beside the building."""
    def hit(x: int, y: int) -> bool:
        bx, by = x & ~1, y & ~1
        return any(bx + 1 >= x0 and bx <= x0 + w - 1 and by + 1 >= y0 and by <= y0 + h - 1
                   for x0, y0, w, h in boxes)
    return [''.join('F' if c == 'T' and hit(x, y) else c for x, c in enumerate(row))
            for y, row in enumerate(plan)]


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


# The metatiles our (finished) Sprout Tower generator appended to the Pewter Gym tileset, in order
# from metatile 0x2E5. Their pixels are committed data now; Goldenrod Gym draws with the GYM_ ones.
TOWER_TILE_NAMES = ('TOWER_FLOOR', 'TOWER_DAIS', 'TOWER_POSTS', 'TOWER_VOID', 'TOWER_PILLAR_TL', 'TOWER_PILLAR_TR',
                    'TOWER_PILLAR_L', 'TOWER_PILLAR_R', 'TOWER_PILLAR_BL', 'TOWER_PILLAR_BR', 'TOWER_LADDER', 'TOWER_STATUE',
                    'TOWER_MAT', 'GYM_SKY_A', 'GYM_SKY_B', 'GYM_SKY_PLAIN', 'GYM_SKY_SHADOW',
                    'GYM_WALKWAY', 'GYM_WALL', 'GYM_STATUE', 'GYM_MAT')
tower_tiles_METATILE = {name: 0x2E5 + i for i, name in enumerate(TOWER_TILE_NAMES)}
