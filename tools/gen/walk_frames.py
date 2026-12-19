"""Make a 9-frame walking sheet from a 3-frame standing one (pokeemerald's Leaders): FireRed's walk frames bob the
body down a pixel while one foot stays up (graphics/object_events/pics/people/lass.png shows the pattern)."""
import sys
from PIL import Image
src, dst, feet = sys.argv[1], sys.argv[2], int(sys.argv[3])   # feet: first row of the feet
im = Image.open(src)
stand = [im.crop((i * 16, 0, i * 16 + 16, 32)) for i in range(3)]

def walk(f, lifted_right):
    out = Image.new('P', (16, 32)); out.putpalette(im.getpalette())
    for y in range(32):
        for x in range(16):
            lifted = (x >= 8) == lifted_right and y >= feet
            v = f.getpixel((x, y)) if lifted else (f.getpixel((x, y - 1)) if y else 0)
            out.putpixel((x, y), v)
    return out

frames = stand + [walk(stand[0], True), walk(stand[0], False), walk(stand[1], False), walk(stand[1], True),
                  walk(stand[2], True), walk(stand[2], False)]
sheet = Image.new('P', (16 * 9, 32)); sheet.putpalette(im.getpalette())
for i, f in enumerate(frames):
    sheet.paste(f, (i * 16, 0))
sheet.save(dst, transparency=0)
