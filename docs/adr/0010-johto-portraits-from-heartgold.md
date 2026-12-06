# Johto battle portraits come from HeartGold/SoulSilver

FireRed has no battle portraits for Johto's people. The project owner decided on 2026-12-06 to take them from HeartGold/SoulSilver rather than repaint Crystal's or FireRed's: they are the same characters, already drawn in about 15 colours, so they fit the GBA's 16-colour limit without losing a colour.

- **Source**: the first frame of each animated portrait ("Spr HGSS NAME.png" on the Bulbagarden Archives), kept in `tools/gen/hgss/` as indexed PNGs with colour 0 transparent. pret/pokeheartgold has no trainer portraits as images, so the Archives' copies are the practical source.
- **Fit rule** (`tools/tbd.py gen trainer_pics`): FireRed's frame is 64x64 and HGSS's 80x80. A figure that fits is cropped untouched; a bigger one is shrunk just enough with nearest neighbour (no new colours). Either way it stands on the bottom edge, centred. The project owner chose shrinking over cutting the figure off.
- **Covered**: Gold, Silver, Eusine, the eight Gym Leaders, Will and Karen.
- **Executive Max** is not in HGSS. The project owner made his portrait and walking sheet with an image generator (`tools/gen/max/`): curly brown hair and a beard, a black suit with an olive-green tie and a white flower, no Team Rocket uniform. The battle portrait samples the supplied artwork at game size with a fixed palette of 15 visible colours, filling the 64-pixel height; native-pixel accents keep the eyes, beard, smile, flower and Poké Ball readable. The overworld sprite was first sampled the same way, but at 16×32 the face came out lopsided, the hair noisy and the black suit merged with its own outline (2026-12-06: 41% mirror-symmetric facing down, against 83-100% for FireRed's people). So it is drawn by hand after the walking sheet, to FireRed's conventions: Max's head drawn pixel by pixel (facing down and up as mirror images), on GIOVANNI's body and walking poses recoloured to a charcoal suit lighter than the near-black outline, with the olive tie. It shares the portrait's palette. FireRed mirrors west to face east.

![Red beside Executive Max in the Reclamation Room, followed by Max’s battle entrance](executive-max-in-game.png)

## Consequences

- New Johto characters (Dori, Andrew, Lance and the rest) need a source each; HGSS covers every Crystal character, originals need drawing.
- Shrunk portraits (Morty x0.80 is the smallest) lose some fine detail; check them in battle when each one first appears.
