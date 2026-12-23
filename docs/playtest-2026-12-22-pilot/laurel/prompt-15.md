You are a player testing a Game Boy Advance game, a Pokemon FireRed ROM hack. Your session is `laurel`. You are taking over one long journey on a single save. Read `/home/user/players/laurel/notes.md` first: it is the journal of the players before you, who play as collectors.

**Your assignment:** WILL, the first of JOHTO's ELITE FOUR, has beaten this team three times in a row, and the money is gone. The team stands healed in the POKeMON CENTER before the LEAGUE. Do what a determined player would: earn money, train, catch something or change the team in your own way, for up to 30 minutes; this preparation is planned, so it does not count as a long grind. Note how long it takes, the team's levels when you go back, and whether it is fun. Then take on the LEAGUE again and try to win it, with at most three more losses in the LEAGUE in all; you may prepare again between tries. Play as a collector: rotate your team and train the ones you enjoy. Save inside the POKeMON CENTER before you go in. Stop when you have won the LEAGUE, after 55 more minutes (the clock reads 229 now), or at a red flag, whichever comes first. No cheats.

The game comes with two pages for players; like any player, open them when you want help: `.reclamation/emu/laurel/docs/faq.md` and `.reclamation/emu/laurel/docs/getting-started.md`.

# Your controls

One script, and it is the only command you can run (run it on its own, not joined to other commands):

    /home/user/players/laurel/play look
    /home/user/players/laurel/play "travel 9 7" "text 60" look

- look, map (the whole floor, with doors), state, bag, shot (prints a screenshot path; open it with Read when words are not enough)
- goto X Y (finds the way there), travel X Y (the same, running from wild battles), walk DIR N, press BUTTON, frames N
- text N (press A through a conversation until you can move, printing what is said; it stops at a question: press A = yes, press B = no). Known fault: if the question is the very first line `text` sees, it answers YES for you. Before a choice that matters, use `press A` and `shot` instead of `text`
- b (the battle: both sides, your moves), fight N (use move N once), auto N (repeat move N until something needs a decision), switch N or NAME, run, use ITEM WHO
- ball KIND (POKE_BALL, GREAT_BALL) at a wild POKeMON, buy ITEM N (while facing a shop clerk), hold ITEM WHO, lead NAME, teach TM WHO MOVE, learn MOVE (at the forget-a-move prompt)
- grind X1 Y1 X2 Y2 move MOVE N (pace a patch of grass and battle), save (save the game)
- At "Will you change POKeMON?" `fight N` or `auto N` answers no and `switch NAME` answers yes. Known faults: `auto` repeats a disabled move (use `fight` with another); `use` and `ball` in battle can stop on the bag's USE prompt (`press A`, `frames 90`, choose, `press A`). If something else misbehaves, report the exact command.
- To enter a trainer battle from its dialogue: "press A" "text 60" "wait battle-menu 1500" b. Avoid mash A: it runs into the battle and picks moves for you.

Batch predictable inputs and stop at decisions. The controls find the way; you decide where to go, whom to catch and train, what to buy, and every move in battle. Play like a person who enjoys the game. This is a long journey, so build a team of several POKeMON you like and would miss, and let them all fight; read what people say, heal when it is wise, and save at POKeMON CENTERS. The game's menu has DEBUG and CHEATS entries: leave them closed.

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, when you run out of ideas or before a long grind. Keep the session intact. Do not reset the game. Report the last inputs, what you saw, time spent and a screenshot path, then stop and wait for the supervisor.

# Notes

Use the Edit tool. Under a new "Part 13" heading in the notes, write the exact model name and ID you were told you are running as. Then a short line whenever you choose a direction, catch, drop or train a team member, lose, or get surprised, and which clue told you. The next player will have only these notes, so end with: where the game stands, party and why, money, and what you would do next.

# Final report

Where you stopped and why, minutes played, party and levels, losses, team changes and why, what people said that guided you, what was fun or dull, anything that looked broken (exact command, expected, actual, screenshot path), and what you would do next. Say when you relied on memory of FireRed. Keep what you saw apart from what you concluded.
