"""Castaway sprites generator: the player adrift, on the shore and in GOLD's bed after the Theft (NEW BARK TOWN)."""
import os
from collections.abc import Sequence
from PIL import Image
from reclamation import GAME

# ---------------------------------------------------------------------------------------------
# gen_castaway_sprites
#
# Five 32x32 frames for each player, made from their own standing sprite with its eyes shut:
#   0 lying on the shore (turned a quarter, as FireRed's OLD MAN in VIRIDIAN is), head to the west
#   1, 2 adrift: the same, the lower side under water behind a line of foam
#   3, 4 in bed: only the head; the bed's own blanket is the body. Asleep, then awake.

DIR = os.path.join(GAME, 'graphics/object_events/pics/people')
SKIN, LID, FOAM, WATER = 2, 4, 9, 7     # colours both players' palettes share
EYES, EYE_ROW = (6, 9), 22              # an eye is black above and LID below
HEAD = (12, 24)                         # the rows of the head
AFLOAT_ROW = 26                         # adrift, what lies below this row is under water


def gen_castaway_sprites(argv: Sequence[str] = ()) -> None:
    for player in ('red', 'green'):
        sheet = Image.open(os.path.join(DIR, f'{player}_normal.png'))
        awake = sheet.crop((0, 0, 16, 32))
        asleep = awake.copy()
        for x in EYES:
            asleep.putpixel((x, EYE_ROW), SKIN)
        out = Image.new('P', (32 * 5, 32))
        out.putpalette(sheet.getpalette())

        lying = asleep.crop((0, 12, 16, 32)).transpose(Image.Transpose.ROTATE_90)     # 20 wide, 16 high
        out.paste(lying, (6, 16))
        for frame in (1, 2):
            out.paste(lying, (32 * frame + 6, 16))
            out.paste(0, (32 * frame, AFLOAT_ROW, 32 * frame + 32, 32))
            for x in range(4, 28):
                foam = FOAM if (x + 3 * frame) % 6 < 4 else WATER
                out.putpixel((32 * frame + x, AFLOAT_ROW + (x // 3 + frame) % 2), foam)
        for frame, face in ((3, asleep), (4, awake)):
            out.paste(face.crop((0, HEAD[0], 16, HEAD[1])), (32 * frame + 8, 2))
        out.save(os.path.join(DIR, f'{player}_castaway.png'), transparency=0)
