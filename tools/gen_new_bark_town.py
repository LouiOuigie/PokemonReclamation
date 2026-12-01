#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/NewBarkTown/{map,border}.bin.

The town is assembled from rectangles copied out of Pallet Town's map.bin
(same tilesets: gTileset_General + gTileset_PalletTown), so every block keeps
Pallet Town's metatile id, collision and elevation bits.
Arrangement follows Crystal's New Bark Town: Elm's lab upper left, player's
house upper right, two houses below, water on the east, Route 29 exit west.
"""
import os, struct

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokefirered')
PW, PH = 24, 20
d = open(os.path.join(ROOT, 'data/layouts/PalletTown/map.bin'), 'rb').read()
PAL = struct.unpack('<%dH' % (PW * PH), d)
W, H = 26, 20

WALK = 3 << 12          # passable, elevation 3
SOLID = 1 << 10         # impassable, elevation 0
WATER = 1 << 12         # passable (surf), elevation 1
m = [[0x296 | WALK] * W for _ in range(H)]


def put(x, y, mid, bits=WALK):
    m[y][x] = mid | bits


def copy(px, py, w, h, x, y):
    """Copy a w*h rectangle from Pallet Town (px,py) to (x,y), bits included."""
    for j in range(h):
        for i in range(w):
            m[y + j][x + i] = PAL[(py + j) * PW + px + i]


def tree(x, y, left_open=False, right_open=False):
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
def sign(x, y):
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

out = os.path.join(ROOT, 'data/layouts/NewBarkTown')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'map.bin'), 'wb') as f:
    for row in m:
        f.write(struct.pack('<%dH' % W, *row))
with open(os.path.join(out, 'border.bin'), 'wb') as f:
    f.write(open(os.path.join(ROOT, 'data/layouts/PalletTown/border.bin'), 'rb').read())
print('wrote', out, W, 'x', H)
