# Dori and Andy sprite assets

Please delete this document once Dori and Andy’s sprites are in use in the game.

The three 64×64 trainer portraits live in `graphics/trainers/front_pics/` and each has a matching palette in `graphics/trainers/palettes/`. Use `dori_and_andy_front_pic.png` to show both trainers in a single battle-introduction sprite.

The overworld sheets in `graphics/object_events/pics/people/` both use `graphics/object_events/palettes/dori_and_andy.pal` so the two characters can stand together with one palette slot. Each sheet has nine 16×32 frames in FireRed order. Convert each sheet with `gbagfx` using `-mwidth 2 -mheight 4` to keep each frame’s tiles together.

## Example only — optional encounter script

This illustrative snippet lives in Markdown. The game does not compile it. The labels and trainer ID below are placeholders for a map author to define. Place the two NPCs on adjacent tiles, give the trainer entry the paired portrait, and set its `.doubleBattle` field to `TRUE`. The example assumes the player has two usable Pokémon.

```asm
Example_DoriAndAndy::
    lockall
    msgbox Example_DoriLine
    msgbox Example_AndyLine
    trainerbattle_no_intro TRAINER_EXAMPLE_DORI_AND_ANDY, Example_Defeat
    releaseall
    end

Example_DoriLine::
    .string "DORI: Watch the ice\n"
    .string "under your feet.$"
Example_AndyLine::
    .string "ANDY: Hear the hooves?\n"
    .string "Too late.$"
Example_Defeat::
    .string "DORI: You kept your footing.\n"
    .string "ANDY: Rematch?$"
```
