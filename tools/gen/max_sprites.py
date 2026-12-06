"""Convert Max's supplied artwork to FireRed's indexed overworld and battle graphics."""
from pathlib import Path

from PIL import Image
from tbd import GAME, TOOLS

ART = Path(TOOLS) / 'gen/max'
GFX = Path(GAME) / 'graphics'
# One transparent entry plus fifteen visible colours. Reserve small details explicitly
# so the dark suit cannot consume the colours needed by the tie, flower and Poké Ball.
PALETTE = bytes.fromhex(
    '70c0a0 181820 303038 505060 807880 402820 704028 a06848 '
    'c88860 e8a878 f8c898 f8f0e8 787838 a8a048 c83030 f86848'
)


def indexed_figure(source, height):
    alpha = source.getchannel('A')
    bounds = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
    figure = source.crop(bounds)
    width = round(figure.width * height / figure.height)
    figure = figure.resize((width, height), Image.Resampling.BOX)
    # Quantize against opaque entries only; the silhouette determines transparency.
    colors = Image.new('P', (1, 1))
    colors.putpalette(PALETTE[3:] + PALETTE[3:6] * 241)
    indices = figure.convert('RGB').quantize(palette=colors, dither=Image.Dither.NONE)
    result = indices.point([min(i + 1, 15) for i in range(256)])
    # A brown edge averaged with skin can be closer to the olive tie shade
    # than to either brown. Only admit olive for yellow-green source pixels.
    for y in range(height):
        for x in range(width):
            if result.getpixel((x, y)) in (12, 13):
                r, g, b, _ = figure.getpixel((x, y))
                if g - b < 12 or r - g > (g - b) / 2:
                    regular = range(1, 12)  # outlines, suit, hair, skin and shirt
                    nearest = min(regular, key=lambda i: sum(
                        (v - c) ** 2 for v, c in zip((r, g, b), PALETTE[3*i:3*i+3])))
                    result.putpixel((x, y), nearest)
    result.putpalette(PALETTE)
    result.paste(0, mask=figure.getchannel('A').point(lambda a: 255 if a < 128 else 0))
    return result


def save(image, picture, palette):
    image.putpalette(PALETTE)
    image.save(GFX / picture, bits=4, transparency=0)
    lines = ['JASC-PAL', '0100', '16']
    for i in range(0, len(PALETTE), 3):
        lines.append(' '.join(map(str, PALETTE[i:i + 3])))
    (GFX / palette).write_bytes(('\r\n'.join(lines) + '\r\n').encode('ascii'))


def detail(image, x, y, rows):
    """Place native-pixel accents that fall between samples when the art is reduced."""
    for dy, row in enumerate(rows):
        for dx, color in enumerate(row):
            if color != ' ':
                image.putpixel((x + dx, y + dy), int(color, 16))


def gen_max_pic(argv=()):
    figure = indexed_figure(Image.open(ART / 'portrait.png').convert('RGBA'), 64)
    out = Image.new('P', (64, 64))
    out.paste(figure, ((64 - figure.width) // 2, 0))
    detail(out, 30, 6, [
        '9aaaaa99', 'a655aa65', 'aab1aa1a', 'aab1aa1a',
        '9aaa98aa', '69965665', '669bbbb6', '56789976', ' 566665 ',
    ])
    detail(out, 17, 12, [' 1eee1', '1ebfee1', '1eeeee1', '111b111',
                          '1bb4bb1', ' 4bbb4', '  111'])
    # Outline the tiny knot and blade explicitly so brown skin tones do not
    # bleed into the olive tie when the collar is downsampled.
    detail(out, 33, 17, ['bb4b', '3dccb', '4bc4b', '34dc4',
                         ' 4cdc', '  cdc', '  2cdc', '   cc', '   2c',
                         '    c', '    2'])
    detail(out, 39, 19, [' b ', 'bbb', ' 4 '])
    save(out, 'trainers/front_pics/executive_max_front_pic.png', 'trainers/palettes/executive_max.pal')


# --- The overworld sprite: drawn by hand to FireRed's conventions --------------------------------
# Shrinking walking.png (the design reference) to 16x32 gave a lopsided face, noisy hair and a
# black suit that merged with its own outline. So the head is drawn here pixel by pixel, and the
# body and walking poses are FireRed's GIOVANNI (the one man in a suit FireRed draws), recoloured.
# FireRed's rules, kept here: facing-down and facing-up frames are mirror-symmetric (only the left
# half is written below), a closed near-black outline, clothes lighter than the outline, shading
# in clusters of two or three tones, eyes as two-pixel black bars.
# Palette: 1 outline, 2-4 suit dark to light, 5-7 hair dark to light, 8-A skin, B white, C-D tie.
SPRITE_HEAD_TOP = 10   # one row above GIOVANNI's: Max's hair is bigger
HALF_HEADS = {         # rows 10-21, left half; the right half is its mirror image
    'down': ['......11', '....1176', '...17667', '..176676', '.1566666', '.1565AAA',
             '.1559AAA', '..19A1AA', '..19A1AA', '..1569A5', '..1556BB', '...15566'],
    'up':   ['......11', '....1176', '...17667', '..176676', '.1566656', '.1567666',
             '.1566676', '.1556666', '.1555666', '..155566', '...15556', '....1899'],
}
SIDE_HEAD = [          # rows 10-22, facing west (FireRed flips it for east)
    '......1111......', '....11767711....', '...1767667671...', '..176676676661..',
    '..1566676666651.', '..15AAA96676651.', '..5AAAA96666651.', '..5A1AA98666551.',
    '..5A1AA99866551.', '..55AA9555661...', '..15B55555551...', '...155555551....',
    '....1111111.....',
]
# GIOVANNI's npc_white index -> Max's: f outline; d/c/b suit grey -> charcoal 2/3 and white;
# e (shirt front) the olive tie; skin 1-3 -> A-8 and its dark edge 4 -> hair brown 5;
# brown shoes 9/8 -> dark brown 5/6.
SPRITE_BODY = {0: 0, 1: 0xA, 2: 9, 3: 8, 4: 5, 5: 7, 6: 6, 7: 5, 8: 6, 9: 5, 0xA: 1,
               0xB: 0xB, 0xC: 3, 0xD: 2, 0xE: 0xD, 0xF: 1}
SPRITE_FACING = ['down', 'up', 'left', 'down', 'down', 'up', 'up', 'left', 'left']


def sprite_head(facing):
    if facing == 'left':
        rows = SIDE_HEAD
    else:
        rows = [half + half[::-1] for half in HALF_HEADS[facing]]
    assert all(len(r) == 16 for r in rows), facing
    return rows


def gen_max_sprite(argv=()):
    """Generate graphics/object_events/pics/people/executive_max.png (9 frames of 16x32) and its
    palette: Max's hand-drawn head on GIOVANNI's recoloured body."""
    body = Image.open(GFX / 'object_events/pics/people/giovanni.png')
    out = Image.new('P', body.size)
    for f, facing in enumerate(SPRITE_FACING):
        x0 = 16 * f
        top = min(y for y in range(32) for x in range(16) if body.getpixel((x0 + x, y)))
        drop = top - 11                           # GIOVANNI's walking frames sit a row lower
        for y in range(32):
            for x in range(16):
                out.putpixel((x0 + x, y), SPRITE_BODY[body.getpixel((x0 + x, y))])
        head = sprite_head(facing)
        y0 = SPRITE_HEAD_TOP + drop
        for y in range(y0, y0 + len(head)):     # clear GIOVANNI's head, then draw Max's
            for x in range(16):
                out.putpixel((x0 + x, y), 0)
        detail(out, x0, y0, [r.replace('.', ' ') for r in head])
        if facing == 'down':                      # beard tip over the neck, white collar, tie knot
            detail(out, x0 + 5, 22 + drop, ['155551', ' BDDB '])
    save(out, 'object_events/pics/people/executive_max.png', 'object_events/palettes/executive_max.pal')
