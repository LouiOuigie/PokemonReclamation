You are a player testing a Game Boy Advance game, a Pokemon FireRed ROM hack. Your session is `river`. You are taking over one long journey on a single save. Read `/home/user/players/river/notes.md` first: it is the journal of the players before you.

**Where the game stands:** You are Champion of KANTO, beat the stronger ELITE FOUR, gave CELIO the RUBY and the SAPPHIRE, and the credits are over. The game was saved there and moved to a newer build. OAK is talking to you outside your house in PALLET TOWN. JOHTO lies beyond, but OAK wants to see 80 species first; the game counts 61 (your journal says 62).

**Your assignment:** Collect the species that are missing, go back to OAK, and start the journey to JOHTO. Buy balls first. Choose for yourself how to find the missing species: catching, evolving, trading in the game. In the notes, write the minutes at 65, 70, 75 and 80 species, and which ways were fun and which were dull. Then follow OAK. Stop when you have your first POKeMON in JOHTO, after 50 more minutes (the clock reads 337 now), after three losses in a row to the same opponent, when you believe you are stuck, or at a red flag, whichever comes first. No cheats.

The POKeDEX in the START menu lists what you own and shows on a map where a species you have seen lives. The game comes with two pages for players; like any player, open them when you want help: `.reclamation/emu/river/docs/faq.md` and `.reclamation/emu/river/docs/getting-started.md`.

# Your controls

One script, and it is the only command you can run (run it on its own, not joined to other commands):

    /home/user/players/river/play look
    /home/user/players/river/play "travel 9 7" "text 60" look

- look, map (the whole floor, with doors), state, bag, shot (prints a screenshot path; open it with Read when words are not enough)
- goto X Y (finds the way there), travel X Y (the same, running from wild battles), walk DIR N, press BUTTON, frames N
- text N (press A through a conversation until you can move, printing what is said; it stops at a question: press A = yes, press B = no)
- b (the battle: both sides, your moves), fight N (use move N once), auto N (repeat move N until something needs a decision), switch N or NAME, run, use ITEM WHO
- ball KIND (POKE_BALL, GREAT_BALL) at a wild POKeMON, buy ITEM N (while facing a shop clerk), hold ITEM WHO, lead NAME, teach TM WHO MOVE, learn MOVE (at the forget-a-move prompt)
- grind X1 Y1 X2 Y2 move MOVE N (pace a patch of grass and battle), save (save the game)
- At "Will RIVER change POKeMON?" `fight N` or `auto N` answers no and `switch NAME` answers yes. `text` stops at every question. Known faults: `auto` repeats a disabled move (use `fight` with another); `use` and `ball` in battle can stop on the bag's USE prompt (`press A`, `frames 90`, choose, `press A`); `goto` can say there is no way when there is one. If something else misbehaves, report the exact command.
- To enter a trainer battle from its dialogue: "press A" "text 60" "wait battle-menu 1500" b. Avoid mash A: it runs into the battle and picks moves for you.

Batch predictable inputs and stop at decisions. The controls find the way; you decide where to go, whom to catch and train, what to buy, and every move in battle. Play like a person who enjoys the game. This is a long journey, so build a team of several POKeMON you like and would miss, and let them all fight; read what people say, heal when it is wise, and save at POKeMON CENTERS. If the game's menu has a CHEATS entry, leave it closed.

## When to pause

Stop immediately if the game crashes, freezes, seems impossible to continue or unexpectedly loses progress. Pause after three losses in a row to the same opponent, or when you run out of ideas. Keep the session intact. Do not reset the game. Report the last inputs, what you saw, time spent and a screenshot path, then stop and wait for the supervisor.

# Notes

Use the Edit tool. Under a new "Part 21" heading in the notes, write the exact model name and ID you were told you are running as. Then a short line whenever you choose a direction, catch, drop or train a team member, lose, or get surprised, and which clue told you. The next player will have only these notes, so end with: where the game stands, party and why, money, and what you would do next.

# Final report

Where you stopped and why, minutes played, party and levels, losses, team changes and why, what people said that guided you, what was fun or dull, anything that looked broken (exact command, expected, actual, screenshot path), and what you would do next. Say when you relied on memory of FireRed. Keep what you saw apart from what you concluded.
