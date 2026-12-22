"""Title screen generator: POKéMON RECLAMATION."""
import os
import struct
from PIL import Image
from reclamation import GAME, ROOT

# ---------------------------------------------------------------------------------------------
# gen_title_screen
#
# The title screen's front layer (BG0) is one 256-colour picture cut into 8x8 tiles: the POKéMON
# logo and, under it, the game's name. This draws that layer as a whole screen, then cuts it into
# tiles (each different tile stored once) and writes the tile sheet and the tile map.
#
# Sources, in tools/gen/title/:
#   pokemon_logo.png  FireRed's POKéMON logo as it stands on screen (top left corner at 0, 0)
#   reclamation.png   the name as a black-and-white mask: Impact, 20 px, drawn without smoothing,
#                     2 px between letters
# The name is filled with the greys FireRed's own "FIRERED VERSION" used (palette row 12), lighter
# at the top, with the same near-black outline.

ART = os.path.join(ROOT, 'tools/gen/title')
OUT = os.path.join(GAME, 'graphics/title_screen/firered')
NAME_X, NAME_Y = 30, 62                 # top left of the name's letters on screen
FILL = [199, 199, 202, 202, 204, 204, 205, 205, 193, 193, 194, 194, 196, 196, 195, 195]   # top to bottom
OUTLINE, SHADOW = 200, 192
SHEET_TILES = 256                       # more would run into the next layer's tiles in video memory


def gen_title_screen(argv: list[str]) -> int:
    """The title screen's logo layer: POKéMON over RECLAMATION."""
    logo = Image.open(os.path.join(ART, 'pokemon_logo.png'))
    mask = Image.open(os.path.join(ART, 'reclamation.png')).convert('1')
    screen = Image.new('P', (256, 160), 0)
    screen.putpalette(logo.getpalette())
    screen.paste(logo, (0, 0))

    letters = {(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))}
    near = [(dx, dy) for dx in range(-2, 3) for dy in range(-2, 3) if abs(dx) + abs(dy) < 4]
    outline = {(x + dx, y + dy) for x, y in letters for dx, dy in near} - letters
    shadow = {(x, y + 1) for x, y in outline} - outline - letters
    assert len(FILL) >= mask.height
    for cells, colour in ((shadow, SHADOW), (outline, OUTLINE)):
        for x, y in cells:
            screen.putpixel((NAME_X + x, NAME_Y + y), colour)
    for x, y in letters:
        screen.putpixel((NAME_X + x, NAME_Y + y), FILL[y * len(FILL) // mask.height])

    tiles, tilemap = [bytes(64)], []    # tile 0 is the empty one
    for ty in range(20):
        for tx in range(32):
            tile = screen.crop((tx * 8, ty * 8, tx * 8 + 8, ty * 8 + 8)).tobytes()
            if tile not in tiles:
                tiles.append(tile)
            tilemap.append(tiles.index(tile))
    assert len(tiles) <= SHEET_TILES, f'{len(tiles)} tiles: the sheet holds {SHEET_TILES}'

    sheet = Image.new('P', (256, 64), 0)
    sheet.putpalette(logo.getpalette())
    for i, tile in enumerate(tiles):
        sheet.paste(Image.frombytes('P', (8, 8), tile), (i % 32 * 8, i // 32 * 8))
    sheet.save(os.path.join(OUT, 'game_title_logo.png'))
    with open(os.path.join(OUT, 'game_title_logo.bin'), 'wb') as f:
        f.write(struct.pack('<640H', *tilemap))
    print(f'title screen: {len(tiles)} of {SHEET_TILES} tiles')
    return 0
