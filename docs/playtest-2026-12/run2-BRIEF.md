# Playtester brief: PokemonTBD release ROM, Summons -> Reclamation

You are a PLAYTESTER. You play the game the way a player would and write down bugs, friction and
ideas for fun. You do not edit the game or the tools. Work in /home/user/PokemonTBD.

## The game
A FireRed hack. The Kanto Champion (you; the save is named DEBUG) is summoned by OAK, sails from
Vermilion harbour, loses their whole team to Team Rocket (the Theft), and rebuilds from one starter
across Crystal's Johto: 8 Gyms, Victory Road, the Johto League, then the Reclamation (winning the
stolen team back). Kanto itself is stock FireRed and already finished in this save.
The story order is Crystal's Johto: New Bark -> Cherrygrove -> Violet (Falkner) -> Azalea (Bugsy)
-> Goldenrod (Whitney) -> Ecruteak (Morty) -> Olivine/Cianwood (Chuck, Jasmine) -> Mahogany (Pryce,
Rocket hideout) -> Radio Tower -> Blackthorn (Clair) -> Routes 45/46/27/26 -> Victory Road -> League
-> Reclamation. Details differ from Crystal; talk to people and read signs. `docs/johto-status.md`
says what is built. Gym Leaders are meant to be hard: expect to train and to lose sometimes.

## How to play: ./p
`./p "cmd" "cmd" ...` runs commands on the saved session (state persists between calls). Put several
commands in one call. The commands:
  look                 map of the tiles around you (text), people, doors, signs, connections
  map                  the whole map
  goto X Y             walk there by the shortest way; if X Y is a person/sign/solid, stops beside it
                       facing it (then `press A`). Stops at battles, scripts, doors. To go through a
                       door, goto the door tile (D). To leave a map over its edge, goto the edge row
                       then `walk up 3` (or down/left/right).
  walk DIR N           walk N tiles in a direction
  text                 press A through a conversation, printing it; stops at questions
                       (then `press A` = YES/first choice, `press B` = NO, then `text` again)
  press KEY [HOLD] [AFTER]   A B START SELECT UP DOWN LEFT RIGHT L R ; mash KEY N
  b                    battle status: both sides, your moves, PP, effectiveness, party
  fight N              use move N (1-4) and run to your next choice, printing the battle text
  auto [N|best] [HP%]  (in a DOUBLE battle it plays each POKeMON's first move to the end)
                       repeat fight until the battle ends / a question / HP below HP%
  switch N             send out party member N (1-6): when your POKeMON faints and the party screen
                       opens, or as your turn from the action menu. Do NOT navigate that screen by hand.
  ball [KIND]          throw a ball at the wild POKeMON: `ball`, `ball GREAT`, `ball ULTRA_BALL` (weaken it
                       first with fight N; `auto` would knock it out). A nickname question follows a catch: B.
  teach TM WHO [FORGET] teach a TM or HM from the TM CASE: `teach HM07 QUAGSIRE SLAM` (FORGET: the move
                       to drop when it knows four). Field only.
  use ITEM [WHO]       use a bag item on a party member (name or place), in battle (it is your turn) or
                       in the field: `use HYPER_POTION TYPHLOSION`, `use REVIVE JYNX`, `use FULL_HEAL 2`.
                       One call; it says if the item would have no effect. Names as `bag` prints them.
  use ETHER WHO MOVE    an ETHER/MAX_ETHER fills one move's PP: `use MAX_ETHER TYPHLOSION FLAMETHROWER`
  learn no | learn MOVE  at "Delete a move to make room for X?" in battle: keep the old moves, or forget
                       MOVE for X (one call). If it fails, answer by hand and say so in the notes.
  buy ITEM N           facing a shop clerk (`goto` him first): buy N of ITEM and leave; it lists the stock
                       if ITEM is not sold there. `buy POKE_BALL 5`, `buy SUPER_POTION 3`
  hold ITEM WHO        give a party member an item to hold (field): `hold EXP_SHARE BAYLEEF`
  take WHO             take back the item WHO holds; `hold` also takes an item from whoever holds it
  run                  flee a wild battle
  lead NAME            put NAME first in the party (from the overworld)
  slide DIR            one step; on ice (`=` in look/map) ride the slide to its end, report where
  save                 save the game and wait until it is written
  travel X Y           like goto, but runs from wild battles on the way (trainers still stop it)
  grind X1 Y1 X2 Y2 [N] [HP%]   pace between two grass tiles and fight N wild battles
  bag                  list the bag
  state                party, money, badges
  shot                 screenshot -> prints a PNG path; open it with the Read tool to SEE the screen
  frames N             wait N frames (60 = 1 second)
Menus (Start menu, bag, party, shops, PC, switching POKeMON, throwing a BALL) have no helper: use
`press` and look at a `shot` after each couple of presses. Always look at a shot when unsure.
In battle: the action menu is FIGHT/BAG/POKeMON/RUN in a 2x2 grid (move with the arrows, A).

Use NAMES, not numbers: `switch GRAVELER`, `pick QUILAVA` (the party order shifts during a battle).
Shop clerks and nurses stand behind counters: `goto` their tile, it stops across the counter facing
them. Exit mats (D on a room's bottom edge) and gate doors: `goto` the D tile, it walks out.
To stop wild fights you don't want, `run`. To train a weak POKeMON, put it first in the party
(Start -> POKeMON -> select -> SWITCH) or fight with it yourself.

Using a POTION outside battle: Start -> BAG -> the item -> USE opens the party screen; then
`pick N` puts the cursor on party member N and presses A (never move that cursor by hand).
NEVER run two `./p` calls at the same time (no parallel tool calls): one at a time, in order.

`auto best 30` stops when your POKeMON drops below 30% HP (the number after `best` is the HP floor;
`auto best 0` never stops). In a Gym or trainer battle use `auto best 30` or `auto best 0` (plays on to the end or to a faint/question in one
call) when you do not need to decide each turn. Never pipe `./p` into head/tail.
Buying in a Mart: `goto` the clerk, then `buy ITEM N`. Leaving a Mart: press B until the BUY/SELL/SEE YA box, then DOWN DOWN A.
Nicknames: when the game asks "Give a nickname?", answer NO (`press B`).

A map edge you can cross shows as `+` beyond the map's border in `look`/`map`; `connections:` says
which map is there. Only the `+` stretch of an edge crosses over.

## This run: measuring the level curve
This is the second playthrough. Its purpose is to see what levels a normal player's Johto team
reaches. Play as a sensible player: build a full team of six, train them, use what the game gives
you (held items, TMs, the shops). Nobody will give you levels: train where you need to (`grind`).
After EVERY Gym Leader, rival (Gold/Silver) battle, Elite Four member, Champion and the Reclamation,
add a line to the `## Levels` section of notes.md:
  WHO (their levels) | attempts | your team: SPECIES lvN, ... | grinding before it (rough count of wild fights)
Big fights: before a Gym Leader, a rival or a League member, copy the session to
.tbd/playthrough/ckpt-before-NAME; after a loss you may reset to it (`rm -r .tbd/emu/play && cp -r
.tbd/playthrough/ckpt-before-NAME .tbd/emu/play`) or whiteout and train, as you judge. Count attempts.

## Rules
- Play fair: NEVER use warp, setflag, clearflag, setvar, w8/w16/w32, win, loadstate. No cheats.
- You MAY read the game's source (pokeTBD/data/maps/NAME/scripts.inc, map.json) when truly stuck,
  but each time you had to, write it in the notes as friction: a player could not have.
- Save in the game itself (Start -> SAVE) now and then, as a player would.
- If the game or the tool seems broken or stuck for more than ~10 tries, stop and report it.

## Notes: .tbd/playthrough/notes.md  (read it first; keep it current)
Keep these sections up to date as you go (append; never delete others' entries):
  ## Progress      one line per milestone: where you are, team and levels, play decisions
  ## Bugs          what, where (map, x,y), how to see it, screenshot path if useful
  ## Friction      unclear directions, tedious stretches, difficulty spikes or walkovers, missing heals/shops
  ## Fun ideas     what was fun, what would make it more fun
  ## Tool problems anything wrong or slow in ./p
Be specific and truthful: say what you saw, not what you guess. Write a note the moment you notice
something; do not wait for the end.
After each milestone also run:  cp -r .tbd/emu/play .tbd/playthrough/ckpt-NAME
