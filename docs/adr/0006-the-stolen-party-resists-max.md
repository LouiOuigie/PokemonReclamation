# In the Reclamation, the Stolen Party resists Executive Max

The Reclamation must let the new Johto team beat the Stolen Party: that is the comeback the project is about (README, version 1). But the Stolen Party won the Kanto campaign at around level 70, and a Johto team that was not ground for hours arrives at around 50. Lowering the Stolen Party's levels would make it a different, weaker team and empty the payoff. Instead (Max's idea, agreed by the project owner on 2026-12-03), Executive Max fights with the whole Stolen Party at its real levels, and the stolen Pokémon resist him through the game's obedience mechanic: they loaf, refuse orders or hurt themselves. The odds are tuned so the battle is close but winnable.

## Considered Options

- **Lower the Stolen Party's levels**: easy to balance, but the team stops being the one the player lost.
- **Real levels, no help**: true to the team, but only beatable after heavy grinding, which the audience should not need.
- **Real levels, the Pokémon resist Max** (chosen): the team stays itself, and its disobedience tells the story that it is still the player's.

## Consequences

- `src/theft.c` says Max fights with the Stolen Party "at full strength and fully healed". That stays true; disobedience is added on top when the Reclamation is built.
- The disobedience odds need play-testing against Johto teams of different levels, not just one.
