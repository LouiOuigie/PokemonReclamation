"""Executive Max's battle portrait and overworld sprite (gen_max_pic, gen_max_sprite).

Max is the project owner's design (2026-12-06): short curly brown hair, a beard, a broad smile, a
black suit with a white shirt, an olive-green tie and a white flower on his lapel; no Team Rocket
uniform. The project owner made both pictures with an image generator: `tools/gen/max/portrait.png`
(one full-body figure, shrunk here to the GBA's size and colours) and `tools/gen/max/walking.png` (a
3x4 grid of walking poses, the reference for the overworld head drawn below).
"""
from collections.abc import Sequence

MAX_DIR = 'max'
max_pic_SIZE = 64
max_pic_HEIGHT = 62           # the figure's height in the 64x64 frame


def figure(img):
    """The image cropped to its opaque pixels (alpha at least half)."""
    return img.crop(img.getchannel('A').point(lambda v: 255 if v >= 128 else 0).getbbox())


def palette_of(img):
    """15 colours for img's opaque pixels, as an indexed copy of img. Octree keeps small bright
    details (the POKe BALL's red, the white flower) that median cut merges into the large dark suit."""
    from PIL import Image
    rgb = Image.new('RGB', img.size, (0, 0, 0))
    rgb.paste(img, mask=img.getchannel('A'))
    return rgb.quantize(15, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)


def shrink(idx, alpha, box, w, h):
    """Shrink `box` of the indexed image to w x h: each pixel takes the most common colour of the
    block it covers (index+1; 0 if the block is mostly transparent). Averaging would blend colours
    into new ones; voting keeps the picture's own."""
    from collections import Counter
    bx0, by0, bx1, by1 = box
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            b = (bx0 + x * (bx1 - bx0) // w, by0 + y * (by1 - by0) // h,
                 bx0 + (x + 1) * (bx1 - bx0) // w, by0 + (y + 1) * (by1 - by0) // h)
            votes = Counter(i + 1 if a >= 128 else 0
                            for i, a in zip(idx.crop(b).getdata(), alpha.crop(b).getdata()))
            row.append(votes.most_common(1)[0][0])
        out.append(row)
    return out


def write_pal(path, rgb):
    with open(path, 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n16\n')
        for i in range(16):
            fh.write('%d %d %d\n' % tuple(rgb[i * 3:i * 3 + 3]))


def gen_max_pic(argv: Sequence[str] = ()) -> None:
    """Generate graphics/trainers/front_pics/executive_max_front_pic.png and
    palettes/executive_max.pal from tools/gen/max/portrait.png."""
    import os
    from PIL import Image
    from tbd import GAME, TOOLS
    src = Image.open(os.path.join(TOOLS, 'gen', MAX_DIR, 'portrait.png')).convert('RGBA')
    alpha = src.getchannel('A')
    box = alpha.point(lambda v: 255 if v >= 128 else 0).getbbox()
    q = palette_of(src)
    h = max_pic_HEIGHT
    w = round((box[2] - box[0]) * h / (box[3] - box[1]))
    assert w <= max_pic_SIZE, w   # he stands upright: taller than wide
    rgb = [115, 197, 164] + q.getpalette()[:45]   # index 0: FireRed's usual mint, transparent
    out = Image.new('P', (max_pic_SIZE, max_pic_SIZE), 0)
    out.putpalette(rgb)
    x0, y0 = (max_pic_SIZE - w) // 2, max_pic_SIZE - h
    for y, row in enumerate(shrink(q, alpha, box, w, h)):
        for x, c in enumerate(row):
            out.putpixel((x0 + x, y0 + y), c)
    out.save(os.path.join(GAME, 'graphics/trainers/front_pics/executive_max_front_pic.png'), bits=4, transparency=0)
    write_pal(os.path.join(GAME, 'graphics/trainers/palettes/executive_max.pal'), rgb)
    print(f'wrote executive_max_front_pic.png ({w}x{h}), executive_max.pal')


# --- the overworld sprite (9 frames of 16x32, its own palette) ------------------------------------
# Shrinking walking.png 12-fold blurred his face away (lopsided eyes, no mouth), so the head is drawn
# here pixel by pixel after it: big curly brown hair, a beard and a grin. The body and its walking
# poses are FireRed's GIOVANNI (giovanni.png), the only man in a suit FireRed draws, recoloured.
max_sprite_PALETTE = [
    (115, 197, 164),                                   # 0 transparent
    (248, 208, 176), (232, 168, 128), (192, 120, 88),  # 1-3 skin
    (184, 120, 72), (136, 80, 48), (88, 48, 32),       # 4-6 hair and beard, light to dark
    (248, 248, 248), (192, 192, 200),                  # 7-8 shirt, flower and teeth; shirt shade
    (104, 104, 116), (60, 60, 70), (34, 34, 42),       # 9-B suit, light to dark
    (150, 150, 64), (100, 100, 40),                    # C-D tie
    (16, 16, 16), (16, 16, 16),                        # E-F outline
]
# GIOVANNI's npc_white index -> ours: skin stays skin, his greys become the black suit, his
# brown shoes black, and his olive hair (showing at the collar from behind) dark brown.
max_sprite_BODY = {0: 0, 1: 1, 2: 2, 3: 3, 4: 3, 5: 0xC, 6: 0xC, 7: 6, 8: 3, 9: 0xB,
                   0xA: 0xF, 0xB: 9, 0xC: 0xA, 0xD: 0xB, 0xE: 7, 0xF: 0xF}
max_sprite_HEAD_TOP = 8
max_sprite_HEADS = {   # rows 8 down; '.' transparent; the body starts on the row after the last
    'down': [
        '....ff.ff.ff....',
        '...f55f55f55f...',
        '..f5454554545f..',
        '..f4546446454f..',
        '.f655645546556f.',
        '.f655111111556f.',
        '.f651111111156f.',
        '.f6511f11f1156f.',
        '.f6511f11f1156f.',
        '..f6111111116f..',
        '..f6211111126f..',
        '..f66f7777f66f..',
        '...f66ffff66f...',
        '....ff6666ff....',
    ],
    'up': [
        '....ff.ff.ff....',
        '...f55f55f55f...',
        '..f5454554545f..',
        '..f4546446454f..',
        '.f655645546556f.',
        '.f654545545456f.',
        '.f655454454556f.',
        '.f654545545456f.',
        '.f665454454566f.',
        '..f6654554566f..',
        '..f3666556663f..',
        '...f66666666f...',
        '....f322223f....',
    ],
    'left': [
        '......ff.ff.....',
        '.....f55f55ff...',
        '....f545454555f.',
        '...f4545464545f.',
        '..f55454554656f.',
        '..f11111554656f.',
        '.f111111155466f.',
        '.f11f111253366f.',
        '.f11f111233366f.',
        '..f1111122366f..',
        '..f677f11666f...',
        '..f66ff6666f....',
        '...f666666f.....',
        '....ff3322f.....',
    ],
}
# FireRed frame -> facing, and how many rows the walking pose drops below the standing one
max_sprite_FRAMES = ['down', 'up', 'left', 'down', 'down', 'up', 'up', 'left', 'left']
max_sprite_TIE = [(7, 24, 0xC), (8, 24, 0xC), (7, 25, 0xD), (8, 25, 0xD), (10, 24, 7)]   # + flower


def gen_max_sprite(argv: Sequence[str] = ()) -> None:
    """Generate graphics/object_events/pics/people/executive_max.png (9 frames of 16x32) and
    graphics/object_events/palettes/executive_max.pal: Max's hand-drawn head on GIOVANNI's body.
    Max has his own palette (OBJ_EVENT_PAL_TAG_EXECUTIVE_MAX in the special NPC slot): the shared NPC
    palettes have no black."""
    import os
    from PIL import Image
    from tbd import GAME
    people = os.path.join(GAME, 'graphics/object_events/pics/people/')
    body = Image.open(os.path.join(people, 'giovanni.png'))
    rgb = [v for c in max_sprite_PALETTE for v in c]
    out = Image.new('P', body.size, 0)
    out.putpalette(rgb)
    top = [min(y for y in range(32) for x in range(16) if body.getpixel((f * 16 + x, y)))
           for f in range(len(max_sprite_FRAMES))]
    for f, facing in enumerate(max_sprite_FRAMES):
        head = max_sprite_HEADS[facing]
        assert all(len(r) == 16 for r in head), facing
        drop = top[f] - 11                       # GIOVANNI's standing frames start on row 11
        y0 = max_sprite_HEAD_TOP + drop
        for y in range(y0 + len(head), 32):      # the body below the head
            for x in range(16):
                out.putpixel((f * 16 + x, y), max_sprite_BODY[body.getpixel((f * 16 + x, y))])
        for dy, row in enumerate(head):
            for x, c in enumerate(row):
                if c != '.':
                    out.putpixel((f * 16 + x, y0 + dy), int(c, 16))
        if facing == 'down':
            for x in range(16):                  # the neck under the beard becomes a white collar
                if body.getpixel((f * 16 + x, 22 + drop)) in (3, 4):
                    out.putpixel((f * 16 + x, 22 + drop), 7)
            for x, y, c in max_sprite_TIE:
                out.putpixel((f * 16 + x, y + drop), c)
    out.save(os.path.join(people, 'executive_max.png'), bits=4, transparency=0)
    write_pal(os.path.join(GAME, 'graphics/object_events/palettes/executive_max.pal'), rgb)
    print('wrote executive_max.png, executive_max.pal')
