"""CHUCK's Gym: the boulders can spoil the puzzle but never shut the player in (issue #83).

Run (no ROM needed; it reads the map): tools/reclamation.py py tools/tests/check_chucks_gym.py
Tries every push of every boulder from every arrangement that can come about, with the trainers where
they stand and where they stop after walking up to the player. The player must always be able to get
back to the door, and from the start CHUCK must be reachable. A push moves a boulder one cell onto a
free cell (src/field_player_avatar.c TryPushBoulder).
"""
import collections, json
from reclamation import Grid, find_map, game

GYM = find_map('CianwoodCity_Gym')
FREE = {cell for cell, free in Grid.of(GYM).free.items() if free}
PEOPLE = json.load(open(game('data/maps/CianwoodCity_Gym/map.json')))['object_events']
BOULDERS = [(o['x'], o['y']) for o in PEOPLE if 'BOULDER' in o['graphics_id'] and o['script'] != '0x0']
TOP_BOULDER = next((o['x'], o['y']) for o in PEOPLE if 'BOULDER' in o['graphics_id'] and o['script'] == '0x0')   # CHUCK's own
DOOR, CHUCK, START = {(4, 17), (5, 17)}, (4, 2), (4, 16)
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


def explore(people: set, boulders: list) -> tuple[dict, dict]:
    """Every arrangement (boulders, the cells the player can walk to) and the pushes between them."""
    def walk(start: tuple, rocks: frozenset) -> frozenset:
        seen, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for dx, dy in STEPS:
                n = (x + dx, y + dy)
                if n in FREE and n not in rocks and n not in people and n not in seen:
                    seen.add(n)
                    todo.append(n)
        return frozenset(seen)

    first = (frozenset(boulders), walk(START, frozenset(boulders)))
    pushes, todo = {first: []}, collections.deque([first])
    while todo:
        state = rocks, reach = todo.popleft()
        for x, y in reach:
            for dx, dy in STEPS:
                rock, to = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
                if rock in rocks and to in FREE and to not in rocks and to not in people:
                    moved = rocks - {rock} | {to}
                    after = (moved, walk((x, y), moved))
                    pushes[state].append(after)
                    if after not in pushes:
                        pushes[after] = []
                        todo.append(after)
    return first, pushes


def can_still(pushes: dict, goal) -> set:
    """The arrangements from which some pushes lead to one where `goal` holds."""
    good, grew = {s for s in pushes if goal(s)}, True
    while grew:
        grew = False
        for s in pushes:
            if s not in good and any(n in good for n in pushes[s]):
                good.add(s)
                grew = True
    return good


for nob in ((3, 9), (4, 9)):                                             # where he starts, or beside a player he saw
    # YOSHI and LAO each see three cells and stop beside the player. Not both in the doorway at (4,12) and
    # (5,12): each gets there only while the player stands on the other's cell.
    for yoshi, lao in ((y, l) for y in ((2, 12), (3, 12), (4, 12)) for l in ((7, 12), (6, 12), (5, 12)) if (y[0], l[0]) != (4, 5)):
        for top in ([], [TOP_BOULDER]):
            people = {nob, yoshi, lao, (5, 5), (4, 1)}                   # LUNG and CHUCK do not move
            first, pushes = explore(people, BOULDERS + top)
            shut_in = len(pushes) - len(can_still(pushes, lambda s: s[1] & DOOR))
            solvable = first in can_still(pushes, lambda s: CHUCK in s[1])
            check(f"NOB {nob}, YOSHI {yoshi}, LAO {lao}, CHUCK's boulder {'there' if top else 'gone'}: "
                  f"{len(pushes)} arrangements, the door always in reach, CHUCK reachable from the start",
                  not shut_in and solvable, (shut_in, solvable))
raise SystemExit(bool(bad))
