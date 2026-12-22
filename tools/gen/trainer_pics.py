"""Johto battle portraits from HeartGold/SoulSilver's (gen_trainer_pics).

`tools/gen/hgss/NAME.png` holds the first frame of each HGSS battle portrait (80x80, Whitney 80x88),
as on the Bulbagarden Archives' "Spr HGSS NAME.png", indexed with colour 0 transparent and at most
15 colours: the DS has the GBA's 16-colour limit, so no colour is ever dropped. FireRed's frame is
64x64: a figure that fits is cropped, untouched; a taller or wider one is shrunk just enough
(nearest neighbour, so no new colours), and either way it stands on the frame's bottom edge,
centred. See ADR 0010.
"""
from collections.abc import Sequence

HGSS = 'hgss'
FRONT = 'graphics/trainers/front_pics/'
PALS = 'graphics/trainers/palettes/'
SIZE = 64

# FireRed file name -> HGSS source (HeartGold calls Gold "Ethan").
trainer_pics_SOURCES = {
    'gold': 'ethan',
    'silver': 'silver',
    'eusine': 'eusine',
    'leader_falkner': 'falkner',
    'leader_bugsy': 'bugsy',
    'leader_whitney': 'whitney',
    'leader_morty': 'morty',
    'leader_chuck': 'chuck',
    'leader_jasmine': 'jasmine',
    'leader_pryce': 'pryce',
    'leader_clair': 'clair',
    'elite_four_will': 'will',
    'elite_four_karen': 'karen',
}


def fit(src):
    """Crop the figure out of an HGSS frame and fit it into 64x64, standing on the bottom edge."""
    from PIL import Image
    x0, y0, x1, y1 = src.getbbox()   # palette image: the box of non-zero (non-transparent) pixels
    fig = src.crop((x0, y0, x1, y1))
    scale = min(1.0, SIZE / fig.width, SIZE / fig.height)
    if scale < 1:
        fig = fig.resize((max(1, round(fig.width * scale)), max(1, round(fig.height * scale))), Image.NEAREST)
    out = Image.new('P', (SIZE, SIZE), 0)
    out.putpalette(src.getpalette())
    out.paste(fig, ((SIZE - fig.width) // 2, SIZE - fig.height))
    return out, scale


def gen_trainer_pics(argv: Sequence[str] = ()) -> None:
    """Generate graphics/trainers/front_pics/NAME_front_pic.png and palettes/NAME.pal for each
    Johto portrait from tools/gen/hgss/."""
    import os
    from PIL import Image
    from reclamation import GAME, TOOLS
    for name, source in trainer_pics_SOURCES.items():
        src = Image.open(os.path.join(TOOLS, 'gen', HGSS, source + '.png'))
        assert src.mode == 'P' and src.info.get('transparency') == 0, source  # as stored by hand
        out, scale = fit(src)
        rgb = out.getpalette()[:48]
        rgb += [0] * (48 - len(rgb))
        out.putpalette(rgb)
        out.save(os.path.join(GAME, FRONT, name + '_front_pic.png'), bits=4, transparency=0)
        with open(os.path.join(GAME, PALS, name + '.pal'), 'w', newline='\r\n') as fh:
            fh.write('JASC-PAL\n0100\n16\n')
            for i in range(16):
                fh.write('%d %d %d\n' % tuple(rgb[i * 3:i * 3 + 3]))
        print(f'wrote {name} ({"cropped" if scale == 1 else f"shrunk x{scale:.2f}"})')
