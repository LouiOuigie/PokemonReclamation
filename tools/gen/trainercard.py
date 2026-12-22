"""Trainer card generator: JOHTO's eight badges under KANTO's."""
import os
from collections import deque
from PIL import Image
from reclamation import CRYSTAL, GAME

# ---------------------------------------------------------------------------------------------
# gen_trainer_card
#
# The game draws a second row of badge boxes on the card once the JOHTO starter is received
# (src/trainer_card.c); this makes the pictures for it.
#
# JOHTO's badges are Crystal's (gfx/trainer_card/badges.png, the first eight 16x16 pictures, in
# Gym order), their four greys given FireRed's badge greys. The white around each one becomes
# see-through, found by filling in from the picture's edge.

CARD = os.path.join(GAME, 'graphics/trainer_card')
GREY = {255: 1, 170: 2, 85: 4, 0: 15}    # Crystal's shade -> FireRed's badge palette entry
CLEAR = 0


def johto_badges() -> Image.Image:
    src = Image.open(os.path.join(CRYSTAL, 'gfx/trainer_card/badges.png')).convert('L')
    fr = Image.open(os.path.join(CARD, 'badges.png'))
    out = Image.new('P', (128, 16), CLEAR)
    out.putpalette(fr.getpalette())
    for n in range(8):
        px = {(x, y): GREY[src.getpixel((x, n * 16 + y))] for y in range(16) for x in range(16)}
        todo = deque(p for p in px if px[p] == 1 and (p[0] in (0, 15) or p[1] in (0, 15)))
        while todo:
            x, y = p = todo.popleft()
            if px.get(p) != 1:
                continue
            px[p] = CLEAR
            todo.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        for (x, y), c in px.items():
            out.putpixel((n * 16 + x, y), c)
    return out


def gen_trainer_card(argv: list[str]) -> int:
    """JOHTO's badges for the trainer card, from Crystal's."""
    johto_badges().save(os.path.join(CARD, 'johto_badges.png'))
    print('trainer card: johto_badges.png')
    return 0
