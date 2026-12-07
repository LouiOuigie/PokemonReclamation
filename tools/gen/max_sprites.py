"""Convert Max's supplied artwork to FireRed's indexed overworld and battle graphics."""
from pathlib import Path

from PIL import Image, ImageOps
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


def gen_max_sprite(argv=()):
    source = Image.open(ART / 'walking.png').convert('RGBA')
    out = Image.new('P', (9 * 16, 32))
    # FireRed mirrors west for east. Both north steps in the reference lift the
    # same foot, so mirror one north step to complete the alternating stride.
    poses = [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 1), (1, 1), (2, 1), (2, 2)]
    for frame, (row, col) in enumerate(poses):
        box = (col * source.width // 3, row * source.height // 4,
               (col + 1) * source.width // 3, (row + 1) * source.height // 4)
        figure = indexed_figure(source.crop(box), 21)
        if frame == 6:
            figure = ImageOps.mirror(figure)
        assert figure.width <= 16, 'walking pose exceeds the FireRed frame'
        out.paste(figure, (16 * frame + (16 - figure.width) // 2, 31 - figure.height))
    # The eyes, moustache, smile and collar are only one or two pixels wide.
    # Keep their position stable while the arms and feet alternate.
    for frame in (0, 3, 4):
        x = frame * 16
        detail(out, x + 5, 16, ['9aaaa9', '65aa56', 'a1aa1a', '91aa19',
                                '665566', '6bbbb6', ' 5665 '])
        detail(out, x + 6, 23, ['b5b b', '3cb b', ' c   '])
    for frame in (2, 7, 8):
        detail(out, frame * 16 + 3, 17, ['9aa8', 'b1a9', '91a8', '6566', 'bb65'])
    # Model the jacket with a lit lapel and two hem panels above the trousers.
    for frame in (0, 3, 4):
        x = frame * 16
        detail(out, x + 2, 22, ['13       31'])
        detail(out, x + 5, 25, ['32 23', '32 22', '22122'])
    detail(out, 5, 28, ['22132', '22122'])

    # Keep a single light patch in the curls as the back walk alternates.
    for frame in (1, 5, 6):
        x = frame * 16
        detail(out, x + 4, 12, ['6777766', '7777666', '6666665',
                                 '6666555', '6555555', '5555555'])
        detail(out, x + 5, 23, ['33322', '33222', '32222', '22212'])

    # A single eye, a projecting nose and a short beard contour in profile.
    for frame in (2, 7, 8):
        x = frame * 16
        detail(out, x + 3, 16, ['69a955', '9aa955', '91aa95'])
        detail(out, x + 1, 19, [' 9aaa965', '  565655', '  5b6555'])
        # Extend the rear seam of the jacket, tapering back at the waist.
        for y in range(22, 27):
            edge = max(col for col in range(16) if out.getpixel((x + col, y)))
            out.putpixel((x + edge + 1, y), 1)
            if out.getpixel((x + edge, y)) == 1:
                out.putpixel((x + edge, y), 2)
    save(out, 'object_events/pics/people/executive_max.png', 'object_events/palettes/executive_max.pal')
