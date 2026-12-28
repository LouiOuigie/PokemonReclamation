"""ASH's battle portrait and overworld sheet, from StreakOfSprites' "Ash Ketchum Sprite Set".

https://www.deviantart.com/streakofsprites/art/Ash-Ketchum-Sprite-Set-435950341 : whoever uses it is asked to
credit the original artists: akuma-tsubasa (the battle portrait's base) and Metapod23 (the overworld's base).
`tools/gen/ash/` holds the two pieces used, cut from the sheet unchanged, on white. Here the background goes,
the colours come down to FireRed's 15, and the portrait loses six rows of trousers to fit 64 pixels.
"""
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from PIL import Image

from reclamation import GAME, TOOLS

ART = Path(TOOLS) / 'gen/ash'
GFX = Path(GAME) / 'graphics'
WHITE = (255, 255, 255)                 # the background; the figures' own whites are bluish
KEY = (112, 192, 160)                   # colour 0, transparent
SHORTER = (44, 47, 50, 53, 56, 58)      # rows of the trousers left out
POSES = (6, 24, 41, 59, 77, 94, 113, 132, 150)      # the sheet's columns: south, west and north, each standing and two steps
FRAMES = (0, 6, 3, 1, 2, 7, 8, 4, 5)    # FireRed's order: south, north, west, then the steps


def reduced(image: Image.Image) -> tuple[Image.Image, list[tuple[int, int, int]]]:
    """IMAGE with at most 15 colours and the background: the two whose merging shows least become one until it fits."""
    count = Counter(image.get_flattened_data())
    del count[WHITE]
    into = {c: c for c in count}
    while len(count) > 15:
        few, many = min(((a, b) for a in count for b in count if a != b and (count[a], a) <= (count[b], b)),
                        key=lambda p: count[p[0]] ** 0.5 * sum((x - y) ** 2 for x, y in zip(*p)))
        count[many] += count.pop(few)
        into = {c: many if to == few else to for c, to in into.items()}
    palette = [KEY] + sorted(count, key=sum)
    out = Image.new('P', image.size)
    out.putdata([0 if c == WHITE else palette.index(into[c]) for c in image.get_flattened_data()])
    return out, palette + [(0, 0, 0)] * (16 - len(palette))


def save(image: Image.Image, colors: list[tuple[int, int, int]], picture: str, palette: str) -> None:
    image.putpalette([v for c in colors for v in c])
    image.save(GFX / picture, bits=4, transparency=0)
    (GFX / palette).write_bytes(('\r\n'.join(['JASC-PAL', '0100', '16'] + ['%d %d %d' % c for c in colors]) + '\r\n').encode('ascii'))
    print('wrote', picture)


def gen_ash_pic(argv: Sequence[str] = ()) -> None:
    source = Image.open(ART / 'portrait.png').convert('RGB')
    rows = [y for y in range(source.height) if y not in SHORTER]
    assert len(rows) == 64
    figure = Image.new('RGB', (source.width, 64))
    for to, y in enumerate(rows):
        figure.paste(source.crop((0, y, source.width, y + 1)), (0, to))
    figure.putdata([(0, 0, 0) if max(c) < 67 and max(c) - min(c) < 3 else c for c in figure.get_flattened_data()])     # his hair stays black, not blue
    figure, colors = reduced(figure)
    out = Image.new('P', (64, 64))
    out.paste(figure, ((64 - figure.width) // 2, 0))
    save(out, colors, 'trainers/front_pics/ash_front_pic.png', 'trainers/palettes/ash.pal')


def gen_ash_sprite(argv: Sequence[str] = ()) -> None:
    sheet, colors = reduced(Image.open(ART / 'walking.png').convert('RGB'))
    out = Image.new('P', (9 * 16, 32))
    for frame, pose in enumerate(FRAMES):
        figure = sheet.crop((POSES[pose] - POSES[0], 0, POSES[pose] - POSES[0] + 16, sheet.height))
        figure = figure.crop((0, figure.getbbox()[1], 16, sheet.height))
        out.paste(figure, (16 * frame, 12 if frame < 3 else 13))
    save(out, colors, 'object_events/pics/people/ash.png', 'object_events/palettes/ash.pal')
