# In the Reclamation, the Stolen Party resists Executive Max

The Reclamation must let the new Johto team beat the Stolen Party: that is the comeback the project is about (README, version 1). But the Stolen Party won the Kanto campaign at around level 70, and a Johto team that was not ground for hours arrives at around 50. Lowering the Stolen Party's levels would make it a different, weaker team and empty the payoff. Instead (Max's idea, agreed by the project owner on 2026-12-03), Executive Max fights with the whole Stolen Party at its real levels, and the stolen Pokémon resist him through the game's obedience mechanic: they loaf, refuse orders or hurt themselves. The odds are tuned so the battle is close but winnable.

## Considered Options

- **Lower the Stolen Party's levels**: easy to balance, but the team stops being the one the player lost.
- **Real levels, no help**: true to the team, but only beatable after heavy grinding, which the audience should not need.
- **Real levels, the Pokémon resist Max** (chosen): the team stays itself, and its disobedience tells the story that it is still the player's.

## Consequences

- `src/theft.c` says Max fights with the Stolen Party "at full strength and fully healed". That stays true; disobedience is added on top when the Reclamation is built.
- The disobedience odds need play-testing against Johto teams of different levels, not just one.

## The scene (decided with the project owner, one question at a time; issue #27)

- 2026-12-06: when the player's old ace faces them, the feeling is **grief, then pride**: first the loss of seeing it fight for Max, then the pride of watching it refuse him and fight for the player instead. Its resistance is the turn from one to the other, so the player should recognise it as loyalty, not as a random penalty on Max.
- 2026-12-06: the Stolen Party's refusals have **their own lines that point at the player** (for example "CHARIZARD looked over at {PLAYER}…"), not FireRed's stock disobedience text ("is loafing around!"), which blames the Pokémon. Same mechanic underneath; only the Reclamation's texts change.
- 2026-12-06: the resistance **grows through the battle**: the first Pokémon Max sends out rarely refuses, each later one more often, and the ace, sent out last, refuses most. The refusal chance rises with the number of Max's Pokémon already knocked out; how steeply is tuned in play-testing (#29).
- 2026-12-06: after the win the Stolen Party goes **back to the PC** (the first free slots, beside the Sealed boxes, which come back), not into the party: the Johto team stays with the player, and swapping is the player's own choice at a PC (#27's question: do they hesitate to box the Johto team?).
- 2026-12-06: the **ace** is the Stolen Party's highest-level Pokémon (ties: the earlier party slot). Max sends it out last.
- 2026-12-06: the first Reclamation play-test (#28) uses a team the project owner shapes (species, levels with one clear ace, moves, nicknames) and takes through the Send-off and the Theft themselves, not the generic level-70 debug team.
- 2026-12-06: for play-testing, the Send-off debug start's party becomes a fixed Champion team: BLAZE (Charizard 74, the ace: Flamethrower, Dragon Claw, Earthquake, Aerial Ace), NESSIE (Lapras 70), LAZLO (Snorlax 69), SPARKY (Jolteon 68), REX (Nidoking 68), SKY (Dragonite 66). In a real playthrough the Stolen Party is whatever team the player used in the Send-off; nothing about the Reclamation may assume this test team.
- 2026-12-06: the first play-tests use **one Johto team, built around Typhlosion** (around level 50). Feraligatr and Meganium teams can come later if the tuning needs them.
- 2026-12-06: the test Johto team is Typhlosion 54, Ampharos 51, the RED GYARADOS 50 (shiny), Piloswine 49, Sudowoodo 48, Noctowl 47, with moves each could know at that level in FireRed's data plus the TMs and HMs a player has by then.
- 2026-12-05: first tuning (`REFUSAL_PERCENT_*` in `src/theft.c`): each time one of Max's Pokémon is ordered to move it refuses with chance 30% + 12% per Max Pokémon already fainted (30, 42, 54, 66, 78), and the ace 90%. A refusal loses the turn and shows the next line in the story: "looked over at {PLAYER}…" (first two), "hesitated. It won't attack {PLAYER}!" (next two), "ignored MAX's order!" (fifth), "remembers who it fights for!" (the ace). The first play-test with 10% + 15% per knockout was lost quickly: a level-70 LAPRAS knocks out a level-54 TYPHLOSION in one SURF, so with rare early refusals Max's first Pokémon sweeps. A rough model (each of Max's Pokémon knocks one out per turn it acts; the player needs one or two hits per Pokémon) gave that setting about a 2% win rate and this one about 25% for a player who only attacks; items, switching and type matchups should push it higher. Tune from play-tests.
- 2026-12-06: the project owner play-tested the first tuning (30% + 12% per knockout, ace 90%) and it **felt right**; it stays.
- 2026-12-06: the Reclamation moves to after the Johto League, on a steeper curve after Pryce (ADR 0009), so the Johto team arrives around 61-63. The refusal odds above were tuned against a team at 47-54 and must be re-tested then.
- 2026-12-06: re-tuned for a Johto team around level 60 (ADR 0009) with `tools/reclamation_trials.py`, a script that plays the fight for the player (best-damage moves, best matchup after a faint; no status moves) in 20 emulators at once. The debug start's Johto team is now 57-64 and both test teams have trained EVs (85 in each stat). With no items the player won 17 of 20 at 30% + 12% per knockout, ace 90%, and 0 of 20 with no refusals. **New odds: 10% + 5% per knockout, ace 40%**: 7 of 20, the project owner's target of about one in three. Not settled: with the start's bag (10 HYPER POTIONs, 5 FULL RESTOREs, 5 REVIVEs) the script won 17 of 20 even with no refusals, so items, not refusals, decide the fight when the player carries many.
