"""Tree edges: whole trees where a map meets what lies past its top or bottom edge."""
import os
import re
import struct
import reclamation
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_tree_edges
#
# A generator draws one map and cannot see what the game shows past its edge: the next map, or
# the border block repeated for ever (forest, on most maps). Where the map's edge row does not
# carry that forest on, the player sees trees cut in half (`tools/reclamation.py lint`: "cut tree").
# This mends every such finding on the maps this project made, and runs after every generator
# (tools/reclamation.py cmd_gen), so a redrawn map is mended again. It changes nothing on a clean map.
#
# A tree is two cells tall, two wide, and overlaps the tree above it:
#   crown, free   00E 00F            sky above
#   crown, over   01C 01D (01E 01F)  the trunk of the tree above is drawn in the same cell
#   trunk, cont   014 015 (016 017)  the crown of the tree below starts in the same cell
#   trunk, end    024 025 (026 027)  stands on the ground
# (in brackets: the forest's left and right edge, with no tree beside that half)
#
# First the mends that only swap one tree piece for another, on every map: a trunk with no crown
# under it becomes a trunk on the ground, a crown with no trunk over it a free crown. Then, where
# the forest outside needs a tree the map does not have, a whole tree is planted on the map's two
# edge rows, on plain cells only (PLAIN) and never on a person, a door or a sign. What cannot be
# mended stays a lint finding, to be looked at.

KIND = {0x0E: 'free', 0x0F: 'free', 0x1C: 'over', 0x1D: 'over', 0x1E: 'over', 0x1F: 'over',
        0x14: 'cont', 0x15: 'cont', 0x16: 'cont', 0x17: 'cont', 0x24: 'end', 0x25: 'end', 0x26: 'end', 0x27: 'end'}
TILE = {'free': ((0x0E, 0x0E), (0x0F, 0x0F)), 'over': ((0x1C, 0x1E), (0x1D, 0x1F)),     # kind -> half -> (inside, edge)
        'cont': ((0x14, 0x16), (0x15, 0x17)), 'end': ((0x24, 0x26), (0x25, 0x27))}
PLAIN = {0x005, 0x008, 0x009, 0x00D, 0x010, 0x011, 0x12B, 0x12C}    # bush, grass, sea
SOLID = 0x400                                                        # a block's "cannot walk here" bit
FINDING = re.compile(r'cut tree at \((-?\d+), (-?\d+)\)')


def half(tile: int) -> int:
    """0 for a tree's left half, 1 for its right."""
    return tile & 1


def mend(rec: 'reclamation.MapRecord', findings: list[tuple[int, int]], plant: bool) -> list[str]:
    """Mend the findings on one map; returns what it did, one line each."""
    taken = {(e['x'], e['y']) for k in ('object_events', 'warp_events', 'coord_events', 'bg_events')
             for e in rec.json.get(k) or []}
    new: dict[tuple[int, int], tuple[str, int]] = {}                 # cell -> (kind, half)

    def tile(x: int, y: int) -> int:
        return rec.view(x, y)[0] & 0x3FF

    def kind(x: int, y: int) -> str | None:
        return new[x, y][0] if (x, y) in new else KIND.get(tile(x, y))

    def inside(x: int, y: int) -> bool:
        return rec.own(x, y) is not None

    def free_cell(x: int, y: int) -> bool:
        return inside(x, y) and tile(x, y) in PLAIN and (x, y) not in taken

    def room_below(x: int, y: int) -> bool:
        """Can a tree stand on (x, y) and (x, y + 1), under a trunk past the top edge?"""
        return kind(x, y) == 'over' or (free_cell(x, y) and (kind(x, y + 1) in ('cont', 'end') or free_cell(x, y + 1)))

    def room_above(x: int, y: int) -> bool:
        """Can a tree stand on (x, y - 1) and (x, y), over a crown past the bottom edge?"""
        return kind(x, y) == 'cont' or (free_cell(x, y) and (kind(x, y - 1) in ('free', 'over') or free_cell(x, y - 1)))

    for x, y in findings:
        up, down = kind(x, y), kind(x, y + 1)
        if up == 'cont' and down != 'over':
            if inside(x, y):
                new[x, y] = ('end', half(tile(x, y)))
            elif plant and room_below(x, y + 1) and room_below(x ^ 1, y + 1):      # a whole tree: both halves, or none
                new[x, y + 1] = ('over', half(tile(x, y)))
                if kind(x, y + 2) not in ('cont', 'end'):
                    new[x, y + 2] = ('end', half(tile(x, y)))
        elif down == 'over' and up != 'cont':
            if inside(x, y + 1):
                new[x, y + 1] = ('free', half(tile(x, y + 1)))
            elif plant and room_above(x, y) and room_above(x ^ 1, y):
                new[x, y] = ('cont', half(tile(x, y + 1)))
                if kind(x, y - 1) not in ('free', 'over'):
                    new[x, y - 1] = ('over' if kind(x, y - 2) == 'cont' else 'free', half(tile(x, y + 1)))
    if not new:
        return []
    # the trees beside a changed cell may have gained or lost a neighbour: their edge pieces follow
    for (x, y) in list(new):
        for nx in (x - 1, x + 1):
            if inside(nx, y) and (nx, y) not in new and kind(nx, y):
                new[nx, y] = (kind(nx, y), half(tile(nx, y)))
    blocks, done = list(rec.blocks), []
    for (x, y), (k, h) in sorted(new.items()):
        beside = kind(x + 1, y) if h else kind(x - 1, y)
        block = TILE[k][h][beside is None] | SOLID
        if blocks[y * rec.w + x] != block:
            done.append(f'{rec.name} ({x}, {y}): {blocks[y * rec.w + x]:03X} -> {block:03X}')
            blocks[y * rec.w + x] = block
    if done:
        with open(os.path.join(GAME, rec.layout['blockdata_filepath']), 'wb') as f:
            f.write(struct.pack(f'<{len(blocks)}H', *blocks))
    return done


class Everywhere:
    """A set that holds every cell: the lint's "a player can stand near here", switched off."""
    def __contains__(self, cell: object) -> bool:
        return True


def cut_pairs(problems: list[str], rec: 'reclamation.MapRecord') -> set[tuple[int, int]]:
    """The upper cell of every cut-tree finding among a map's lint problems, those marked intended left out."""
    return {(int(m[1]), int(m[2])) for p in problems if (m := FINDING.search(p))
            and not any(re.fullmatch(name, rec.name) and re.search(pat, p) for name, pat, _ in reclamation.LINT_INTENDED)}


def gen_tree_edges(argv: list[str]) -> int:
    """Whole trees where a map meets the forest past its top or bottom edge (after every generator)."""
    total = 0
    for plant in (False, True, True):                                # planting can show the next row's finding
        reclamation._MAP_TABLE.clear()
        table = reclamation.map_table()
        by_id = {r.id: r for r in table if r.group is not None}
        ours = reclamation.project_maps()
        for rec in table:
            if rec.group is None or rec.name not in ours:
                continue
            findings = cut_pairs(reclamation.lint_map(rec, by_id), rec)
            if findings:
                # The lint judges only what a player can come near, which can stop half way across a tree:
                # along the same row, the mend runs on to where the cut ends.
                every = cut_pairs(reclamation.cut_trees(rec, Everywhere()), rec)
                grown = True
                while grown:
                    more = {c for c in every - findings if (c[0] - 1, c[1]) in findings or (c[0] + 1, c[1]) in findings}
                    grown = bool(more)
                    findings |= more
            findings = sorted(findings)
            done = mend(rec, findings, plant) if findings else []
            total += len(done)
            if '--list' in argv:
                print('\n'.join(done)) if done else None
    print(f'tree edges: {total} cell(s) mended')
    return 0
