"""The Tin Tower can be climbed: search the whole tower at once, gaps, ladders and warp panels together.

Run: tools/reclamation.py py tools/tests/check_tin_tower.py [--route]
From the 1F door the roof is reached, every item is reached, and from every cell the player can come to
there is a way back to the door (the gaps are one-way, so a pocket could trap them). --route also prints
the shortest climb, floor by floor, as scenario `walk` lines.
"""
import sys
from reclamation import MB_WARPS, STEPS, Grid, find_map

NAMES = ['TinTower_1F'] + [f'TinTower_{n}F' for n in range(2, 10)] + ['TinTower_Roof']
RECS = {find_map(n).id: find_map(n) for n in NAMES}
WARPS = {i: r.json['warp_events'] for i, r in RECS.items()}
LADDER_1F = ('MAP_TIN_TOWER_1F', 10, 2)     # drawn by the map's script with the RAINBOW WING
Node = tuple[str, int, int]


def leads(node: Node) -> Node | None:
    """Where stepping onto this cell takes the player, if it is a warp inside the tower."""
    m, x, y = node
    for w in WARPS[m]:
        if (w['x'], w['y']) == (x, y) and (Grid.of(RECS[m]).mb[x, y] in MB_WARPS or node == LADDER_1F):
            if w['dest_map'] in RECS:
                d = WARPS[w['dest_map']][int(w['dest_warp_id'])]
                return w['dest_map'], d['x'], d['y']
    return None


def moves(node: Node) -> list[tuple[Node, tuple[int, int]]]:
    """Each step from here: where it ends (a warp taken), and how far it moves (two cells over a gap)."""
    m, x, y = node
    people = {(o['x'], o['y']) for o in RECS[m].json['object_events'] if any(k in o['graphics_id'] for k in ('ITEM_BALL', 'OLD_MAN'))}     # balls and the sages
    out = []
    for n in Grid.of(RECS[m]).steps(x, y, people):
        out.append((leads((m, *n)) or (m, *n), (n[0] - x, n[1] - y)))
    return out


def search(start: Node) -> dict[Node, tuple[Node, tuple[int, int]] | None]:
    came, todo = {start: None}, [start]
    for node in todo:
        for n, step in moves(node):
            if n not in came:
                came[n] = (node, step)
                todo.append(n)
    return came


door = ('MAP_TIN_TOWER_1F', 9, 14)
came = search(door)
bad = []
roof = [n for n in came if n[0] == 'MAP_TIN_TOWER_ROOF']
if not any(y == 9 for _, _, y in roof):
    bad.append("the roof's ridge cannot be reached")
items = 0
for m, r in RECS.items():
    for o in [o for o in r.json['object_events'] if 'ITEM_BALL' in o['graphics_id']] + \
             [b for b in r.json['bg_events'] if b['type'] == 'hidden_item']:
        items += 1
        if not any((m, o['x'] + dx, o['y'] + dy) in came for dx, dy in STEPS):
            bad.append(f"{r.name}: the item at {(o['x'], o['y'])} cannot be reached")
back: dict[Node, set[Node]] = {}
for n in came:
    for k, _ in moves(n):
        back.setdefault(k, set()).add(n)
home, todo = {door}, [door]
for n in todo:
    for k in back.get(n, ()):
        if k not in home:
            home.add(k)
            todo.append(k)
bad += [f'no way back down from {n}' for n in came if n not in home]
print(f'{len(came)} cells on {len({n[0] for n in came})} maps, {items} items')
if '--route' in sys.argv:
    node = min((n for n in roof if n[2] == 10), key=lambda n: n[1], default=None)
    steps = []
    while node and came[node]:
        prev, step = came[node]
        steps.append((prev, step, node))
        node = prev
    run, n = '', 0
    for prev, (dx, dy), node in reversed(steps):
        word = 'right' if dx > 0 else 'left' if dx < 0 else 'down' if dy > 0 else 'up'
        if run and word != run:
            print(f'walk {run} {n}')
            n = 0
        run, n = word, n + abs(dx + dy)
        if (prev[0], prev[1] + dx, prev[2] + dy) != node:       # through a warp
            print(f'walk {run} {n}\nfrom {node[0][4:]} {node[1:]}'.replace('from', '#'))
            run, n = '', 0
    if run:
        print(f'walk {run} {n}')
print('\n'.join('FAILED ' + b for b in bad) or 'ok: the roof and every item are reached, and there is always a way back')
sys.exit(1 if bad else 0)
