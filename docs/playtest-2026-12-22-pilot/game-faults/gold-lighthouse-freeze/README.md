# Gold at the Lighthouse door: the game waits forever

Found by `hyssop` on 2026-12-23, ROM of `5c9d96c64` (debug start `summons`). Gold says "Before you go in, let's see whose team is better!" and the battle never starts. No button helps; only a reset does, which loses everything since the last save.

**Cause.** `EventScript_DoNoIntroTrainerBattle` (`game/data/scripts/trainer_battle.inc`) first plays a movement on `VAR_LAST_TALKED`, whoever the player talked to or fought last, and waits for it to end. Here that was number 1, left over from an earlier map. In Olivine number 1 is the sailor who walks up and down near the Lighthouse. `lockall` had frozen him in mid-step. A person frozen in mid-step never takes a new movement, so the wait never ends.

FireRed's own step-on rival battles avoid this with `setvar VAR_LAST_TALKED, <the rival>` before the battle (for example `Route22/scripts.inc`). The scenes of this project leave it out.

**How often.** From `before-gold.ss` with different waits before the same steps: 0 and 7 frames freeze; 16, 25, 40, 61, 90, 120 and 200 do not. So 2 of 9, and only if the last person talked to has the same number as a walker nearby.

**Repeat it.** Load `before-gold.ss`, `walk DOWN 5`, `walk RIGHT 2`, `walk UP 2`, then press A through the talk. `frozen.ss` is the player's own frozen game.

**Checked fixes.**
- `VAR_LAST_TALKED` set to Gold's number (5) by hand before the battle: it starts.
- The two lines `applymovement VAR_LAST_TALKED, Movement_RevealTrainer` and `waitmovement 0` blanked out in a copy of the ROM: the battle starts after 0, 7 and 16 frames (`after-trial-fix.png`). One change for every place below.

**Other places with the same gap and a walking person on the map** (from `supervisor-tools/no-intro-battles.py`, read in the scripts, not played): Cherrygrove (Silver), Violet City (Gold), Azalea (Silver), Burned Tower 1F (Silver), Cianwood (Eusine), Saffron (May), and Gold's Masters League battle in Pewter, Cerulean, Vermilion, Celadon, Fuchsia, Saffron and Cinnabar.

**Fixed and checked again.** `fc32a5fd4` removes the two lines. The supervisor replayed the nine start times on the ROM of `a7c23bb97`, with the last person talked to set to number 1: **the battle started 9 of 9 times, 4 of them with the sailor frozen in mid-step.** The same script on the old ROM still froze at 0 and 7 frames. The position came over by an in-game save, so the sailor walks at other moments than in `before-gold.ss`; a saved state from the old ROM does not run on the new one. The other scenes on the list were not played on the new ROM.
