# Johto battle portraits come from HeartGold/SoulSilver

FireRed has no battle portraits for Johto's people. The project owner decided on 2026-12-06 to take them from HeartGold/SoulSilver rather than repaint Crystal's or FireRed's: they are the same characters, already drawn in about 15 colours, so they fit the GBA's 16-colour limit without losing a colour.

- **Source**: the first frame of each animated portrait ("Spr HGSS NAME.png" on the Bulbagarden Archives), kept in `tools/gen/hgss/` as indexed PNGs with colour 0 transparent. pret/pokeheartgold has no trainer portraits as images, so the Archives' copies are the practical source.
- **Fit rule** (`tools/tbd.py gen trainer_pics`): FireRed's frame is 64x64 and HGSS's 80x80. A figure that fits is cropped untouched; a bigger one is shrunk just enough with nearest neighbour (no new colours). Either way it stands on the bottom edge, centred. The project owner chose shrinking over cutting the figure off.
- **Covered**: Gold, Silver, Eusine, the eight Gym Leaders, Will and Karen.
- **Executive Max** is not in HGSS. The project owner made his portrait and walking sheet with an image generator (`tools/gen/max/`): curly brown hair and a beard, a black suit with an olive-green tie and a white flower, no Team Rocket uniform. `gen max_pic` shrinks the portrait by majority vote (each GBA pixel takes the most common colour of the block it covers, so no blended colours) into 15 colours chosen by octree (median cut lost the POKé BALL's red to the large dark suit). The walking sheet did not survive shrinking 12-fold (a lopsided face, no mouth), so `gen max_sprite` draws his head pixel by pixel after it (front, back, side) on FireRed's Giovanni's walking body, recoloured. It has its own palette in the special NPC slot, since the shared NPC palettes have no black.

## Consequences

- New Johto characters (Dori, Andrew, Lance and the rest) need a source each; HGSS covers every Crystal character, originals need drawing.
- Shrunk portraits (Morty x0.80 is the smallest) lose some fine detail; check them in battle when each one first appears.
