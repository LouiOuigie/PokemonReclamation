"""Startup credit generator: LOUIE & MAX on the copyright screen, and the screen after it (#119)."""
import os
import re
import struct
from PIL import Image
from reclamation import GAME, read

# ---------------------------------------------------------------------------------------------
# gen_startup_credit
#
# The copyright screen is a sheet of 8x8 tiles and a map of 32x32 of them. FireRed's own 39 tiles and their places stay
# as they are; the new line's tiles are added after them. The second screen is drawn with the game's own text font.

DIR = os.path.join(GAME, 'graphics/intro')
FIRERED_TILES, SHEET_WIDE = 39, 13
BLACK, WHITE = 1, 15                    # colours of copyright.pal; in the lettering below, '.' is black
DATE_X, NAME_X, LINE_Y = 65, 112, 32    # the columns of FireRed's lines, one line above the first

# The lettering of "Creatures Inc." and the dates, from the top of a capital down (7 pixels)
LETTERS = {
    '2': 'affa f..f ...f ..fa .fa. fa.. ffff',
    '0': 'affa f..f f..f f..f f..f f..f affa',
    '6': 'affa f..f f... fffa f..f f..f affa',
    'L': 'f... f... f... f... f... f... ffff',
    'M': 'f....f ff..ff fdffdf f.dd.f f....f f....f f....f',
    'a': '.... .... fff9 ...f 9fff f..f 9fff',
    'e': '.... .... 9ff9 f..f ffff f... 9ff9',
    'i': 'f . f f f f f',
    'o': '.... .... 9ff9 f..f f..f f..f 9ff9',
    'u': '.... .... f..f f..f f..f f..f 9fff',
    'x': '..... ..... f...f .f.f. ..f.. .f.f. f...f',
    '&': '.ff... f..f.. f..f.. .ff... f..f.f f...f. .fff.f',
    ' ': '.. .. .. .. .. .. ..',
}
CREDIT = [('POKéMON RECLAMATION', 48), ('A free fan game by Louie & Max', 72), ('2026', 96)]


def draw_thin(screen: Image.Image, text: str, x: int, y: int) -> None:
    for letter in text:
        rows = LETTERS[letter].split()
        for dy, row in enumerate(rows):
            for dx, colour in enumerate(row):
                if colour != '.':
                    screen.putpixel((x + dx, y + 1 + dy), int(colour, 16))
        x += len(rows[0]) + 1


def draw_centered(screen: Image.Image, text: str, y: int) -> None:
    """A line in the font of the game's text boxes, without its shadow."""
    font = Image.open(os.path.join(GAME, 'graphics/fonts/latin_normal.png'))
    widths = [int(n) for n in re.findall(r'\b\d+\b', re.search(
        r'sFontNormalLatinGlyphWidths\[\]\s*=\s*\{(.*?)\};', read(os.path.join(GAME, 'src/text.c')), re.S)[1])]
    codes = {m[1]: int(m[2], 16) for m in re.finditer(r"^'(.)'\s*=\s*([0-9A-F]{2})\s*(?:@.*)?$", read(os.path.join(GAME, 'charmap.txt')), re.M)}
    glyphs = [codes[c] for c in text]
    x = (240 - sum(widths[g] for g in glyphs)) // 2
    for g in glyphs:
        for dy in range(16):
            for dx in range(widths[g]):
                if font.getpixel((g % 16 * 16 + dx, g // 16 * 16 + dy)) == 1:
                    screen.putpixel((x + dx, y + dy), WHITE)
        x += widths[g]


def write_screen(name: str, screen: Image.Image, tiles: list[bytes]) -> None:
    """Cut the screen into tiles, after those given, and write the sheet and the map."""
    tilemap = []
    for ty in range(32):
        for tx in range(32):
            tile = screen.crop((tx * 8, ty * 8, tx * 8 + 8, ty * 8 + 8)).tobytes()
            if tile not in tiles:
                tiles.append(tile)
            tilemap.append(tiles.index(tile))
    high = -(-len(tiles) // SHEET_WIDE)
    sheet = Image.new('P', (SHEET_WIDE * 8, high * 8), BLACK)
    sheet.putpalette(screen.getpalette())
    for i, tile in enumerate(tiles):
        sheet.paste(Image.frombytes('P', (8, 8), tile), (i % SHEET_WIDE * 8, i // SHEET_WIDE * 8))
    sheet.save(os.path.join(DIR, f'{name}.png'), bits=4)
    with open(os.path.join(DIR, f'{name}.bin'), 'wb') as f:
        f.write(struct.pack('<1024H', *tilemap))
    print(f'{name}: {len(tiles)} tiles')


def gen_startup_credit(argv: list[str]) -> int:
    """The makers' line on the copyright screen, and the credit screen after it."""
    sheet = Image.open(os.path.join(DIR, 'copyright.png'))
    tiles = [sheet.crop((i % SHEET_WIDE * 8, i // SHEET_WIDE * 8, i % SHEET_WIDE * 8 + 8, i // SHEET_WIDE * 8 + 8)).tobytes()
             for i in range(FIRERED_TILES)]
    with open(os.path.join(DIR, 'copyright.bin'), 'rb') as f:
        tilemap = struct.unpack('<1024H', f.read())
    screen = Image.new('P', (256, 256), BLACK)
    screen.putpalette(sheet.getpalette())
    for i, tile in enumerate(tilemap):
        if tile < FIRERED_TILES:        # the rest is this generator's own line, drawn again below
            screen.paste(Image.frombytes('P', (8, 8), tiles[tile]), (i % 32 * 8, i // 32 * 8))
    draw_thin(screen, '2026', DATE_X, LINE_Y)
    draw_thin(screen, 'Louie & Max', NAME_X + 1, LINE_Y)
    write_screen('copyright', screen, tiles)

    credit = Image.new('P', (256, 256), BLACK)
    credit.putpalette(sheet.getpalette())
    for text, y in CREDIT:
        draw_centered(credit, text, y)
    write_screen('reclamation_credit', credit, [])
    return 0
