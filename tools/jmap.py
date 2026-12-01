"""Shared ASCII-plan -> FireRed block compiler for the Johto maps.

Tilesets: gTileset_General (primary) + gTileset_PalletTown (secondary).
Legend:  T tree (aligned 2x2 blocks)   . grass   " tall grass   ~ water (auto shore)
         : Pallet-style light town ground (auto edges)
         v south ledge   > east ledge   < west ledge   e / w bottom corner of a > / < column
         S sign   F fruit tree (bush)
Buildings are stamped afterwards from rectangles of existing FireRed maps, so every
block keeps a metatile id / collision / elevation that the original game uses.
"""
import os, struct

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokefirered')
WALK = 3 << 12
SOLID = 1 << 10
WATER = 1 << 12


def load(layout_dir, w):
    d = open(os.path.join(ROOT, 'data/layouts', layout_dir, 'map.bin'), 'rb').read()
    b = struct.unpack('<%dH' % (len(d) // 2), d)
    return [list(b[i:i + w]) for i in range(0, len(b), w)]


# ':' ground styles: tile for (edge/corner case) -> metatile id
GROUND = {
    # Pallet Town's light ground (secondary gTileset_PalletTown)
    'pallet': dict(nw=0x2A6, ne=0x28F, sw=0x2B6, se=0x29F, n=0x28E, s=0x29E, w=0x295, w_tree=0x2AE, e=0x297,
                   d_nw=0x2BE, d_ne=0x2BF, d_sw=0x2C6, d_se=0x2C7, full=0x296),
    # grey pavement of the General tileset (as in Viridian City)
    'pavement': dict(nw=0x165, ne=0x167, sw=0x175, se=0x177, n=0x166, s=0x176, w=0x16D, w_tree=0x16D, e=0x16F,
                     d_nw=0x195, d_ne=0x196, d_sw=0x19D, d_se=0x19E, full=0x16E),
}


class Map:
    def __init__(self, plan, ground='pallet'):
        self.g = GROUND[ground]
        self.plan = plan
        self.W, self.H = len(plan[0]), len(plan)
        for i, r in enumerate(plan):
            assert len(r) == self.W, ('row length', i, len(r))
        self.pathlike = set()
        self.warnings = []
        self.m = None

    def at(self, x, y, outside='T'):
        if not (0 <= x < self.W and 0 <= y < self.H):
            return outside
        return self.plan[y][x]

    # --- trees -----------------------------------------------------------
    def is_tree(self, x, y):
        return self.at(x, y) == 'T'

    def tree(self, x, y):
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
    def is_path(self, x, y):
        return self.at(x, y, '#') == ':' or (x, y) in self.pathlike

    def path(self, x, y):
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
    def land(self, x, y):
        return self.at(x, y, '~') != '~'

    def water(self, x, y):
        L = self.land
        n, w, e = L(x, y - 1), L(x - 1, y), L(x + 1, y)
        if L(x, y + 1) and self.at(x, y + 1) != '.':
            self.warnings.append(('water above non-grass', x, y))
        if w and e:
            self.warnings.append(('1-wide water', x, y))
        if n and w: return 0x122
        if n and e: return 0x121
        if n: return 0x123
        if w: return 0x12A
        if e: return 0x12C
        if L(x - 1, y - 1): return 0x131
        if L(x + 1, y - 1): return 0x130
        if not L(x, y + 1):
            if L(x - 1, y + 1): return 0x129
            if L(x + 1, y + 1): return 0x128
        return 0x12B

    # --- everything ------------------------------------------------------------
    def cell(self, x, y):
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

    def build(self):
        self.m = [[self.cell(x, y) for x in range(self.W)] for y in range(self.H)]
        return self.m

    def stamp(self, src, sx, sy, w, h, x, y):
        for j in range(h):
            for i in range(w):
                self.m[y + j][x + i] = src[sy + j][sx + i]

    def write(self, name):
        out = os.path.join(ROOT, 'data/layouts', name)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'map.bin'), 'wb') as f:
            for row in self.m:
                f.write(struct.pack('<%dH' % self.W, *row))
        with open(os.path.join(out, 'border.bin'), 'wb') as f:
            f.write(struct.pack('<4H', 0x01C | SOLID, 0x01D | SOLID, 0x014 | SOLID, 0x015 | SOLID))
        for w in self.warnings:
            print('WARNING', w)
        print('wrote', out, self.W, 'x', self.H)


_pallet = None
_viridian = None


def pallet():
    global _pallet
    _pallet = _pallet or load('PalletTown', 24)
    return _pallet


def viridian():
    global _viridian
    _viridian = _viridian or load('ViridianCity', 48)
    return _viridian


def house(mp, x, y):
    """Pallet house + mailbox with its path ring, 8x6. Door at (x+3, y+4), mailbox (x+1, y+4)."""
    mp.stamp(pallet(), 3, 3, 8, 6, x, y)


def center(mp, x, y):
    """Pokemon Center exterior 5x5 on grass. Door at (x+2, y+4)."""
    for i, t in enumerate((0x17B, 0x17C, 0x17D, 0x17E, 0x17F)):
        mp.m[y][x + i] = t | WALK
    mp.stamp(viridian(), 24, 23, 5, 4, x, y + 1)


def mart(mp, x, y):
    """Poke Mart exterior 4x4 on grass. Door at (x+2, y+3)."""
    mp.stamp(viridian(), 34, 16, 4, 4, x, y)


def fence_sign(mp, x, y):
    """Sign with fence ends on a grass lip (as below Oak's lab); sign block at (x, y)."""
    for i, t in enumerate((0x2C7, 0x29E, 0x2C6)):
        mp.m[y - 1][x - 1 + i] = t | WALK
    p = pallet()
    mp.m[y][x - 1], mp.m[y][x], mp.m[y][x + 1] = p[16][12], p[16][16], p[16][19]


def house_v(mp, x, y):
    """Viridian-style house on grass, 6x4 (left column is hedge/gap). Door at (x+2, y+3)."""
    v = viridian()
    mp.stamp(v, 24, 15, 5, 1, x + 1, y)     # roof-top row of the school: same roof, grass behind it
    mp.stamp(v, 23, 9, 6, 3, x, y + 1)


def school_v(mp, x, y):
    """Viridian's school building on grass, 6x5 (last row is its flower bed). Door at (x+2, y+3)."""
    mp.stamp(viridian(), 23, 15, 6, 5, x, y)


def gym_v(mp, x, y):
    """Viridian's Gym on grass, 6x5. Door at (x+3, y+4); Gym sign block at (x-1, y+4)."""
    v = viridian()
    mp.stamp(v, 33, 6, 6, 5, x, y)
    mp.stamp(v, 32, 9, 1, 2, x - 1, y + 3)


def gate_ew(mp, x, y):
    """East-west gate building from Route 8, 8x6 (last row is the fence). The side entrance
    tiles are (x, y+3) on the west face and (x+7, y+3) on the east face."""
    mp.stamp(load('Route8', 72), 0, 7, 8, 6, x, y)


def tall_building(mp, x, y):
    """The big striped-roof building from Route 22 (League gate), 9x7; the roof has no top
    edge, so it must run off the top of the map. Door at (x+4, y+5); row y+6 is the steps."""
    mp.stamp(load('Route22', 48), 4, 0, 9, 7, x, y)


def cave_mound(mp, x, y):
    """5x3 rock mound with a cave mouth at (x+2, y+2) (made solid: not enterable)."""
    rows = ((0x068, 0x069, 0x069, 0x069, 0x06A), (0x070, 0x071, 0x071, 0x071, 0x072), (0x078, 0x079, 0x0A9, 0x079, 0x07A))
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            mp.m[y + j][x + i] = t | SOLID


def seg(*parts):
    """Build a plan row from (char, count) pairs / strings."""
    return ''.join(p if isinstance(p, str) else p[0] * p[1] for p in parts)


def reach(m, start, jumps=True):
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
