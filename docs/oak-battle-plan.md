# PROF. OAK's last battle: design and plan (2026-12-20; stages 1 to 6 built)

The project owner's brief (2026-12-20): an optional, secret battle after BLUE on MT. SILVER, won by thinking, against an opponent who is hard because he decides well and not because his numbers are bigger. Stage 1 of the roadmap is built; stages 2 to 7 are not. The decisions at the end are the owner's, and where an earlier section says otherwise, they win.

Labels: **Settled** = the owner's brief or an earlier decision. **Proposed** = the agent's recommendation. **Measured** = tried in the emulator. **Read** = seen in the source. **Unchecked** = an assumption. **New code** = does not exist yet.

## Summary

- Keep all six POKéMON. Their weaknesses interlock: every attacking type one of them fears, at least one other resists.
- Two of MEW's proposed moves cannot be learned in FireRed: WILL-O-WISP and RECOVER. SOFT-BOILED replaces RECOVER exactly; THUNDER WAVE is the nearest to WILL-O-WISP.
- FireRed's own trainer AI cannot play this battle. In 40 simulated battles it switched by choice once in 810 decisions.
- The fix is one new module for OAK alone, hooked in at three places. No other trainer changes.
- FireRed's AI already decides before the player does, so OAK cannot read the player's input even by accident.
- OAK's levels may have to come *down*: even the simple AI won all 40 test battles with this team.

## What already exists and must fit

- **Settled.** OAK has battled the player once: the Send-off at VERMILION harbour, level 70 to 75 (TAUROS, EXEGGUTOR, ARCANINE, GYARADOS, DRAGONITE and a KANTO starter that follows the player's). The brief does not mention it. It helps: DRAGONITE returns, and the last battle can answer the first one's words.
- **Conflict, small.** His Send-off starter is VENUSAUR, BLASTOISE or CHARIZARD, by the player's starter. The brief fixes BLASTOISE for the last battle. Proposed: keep BLASTOISE fixed, "my own first partner"; the harbour team was one he put together to test the player.
- **Read.** `VAR_MASTERS_LEAGUE` is 6 once the credits have rolled, and CONTINUE starts in PALLET TOWN. That is the natural place and moment.
- **Read.** The same POKéMON appear elsewhere in the Masters League: METAGROSS (SABRINA, and MAY's ace), MAGNETON (LT. SURGE, WATTSON, MAY, SILVER), SNORLAX (GOLD), DRAGONITE (LANCE). MEW is used by nobody. So four of OAK's six are familiar; *how he plays them* has to be the new thing.

# 1. The team

What each attacking type does to the six, from the game's own type chart (**measured** with a script; types nobody fears left out):

| Attack | Weak | Safe to switch in |
|---|---|---|
| Ground | MAGNETON x4, METAGROSS x2 | DRAGONITE (immune) |
| Fire | MAGNETON, METAGROSS | BLASTOISE, DRAGONITE |
| Fighting | MAGNETON, SNORLAX | DRAGONITE, MEW |
| Ice | DRAGONITE x4 | BLASTOISE, MAGNETON, METAGROSS |
| Electric | BLASTOISE | MAGNETON |
| Grass | BLASTOISE | DRAGONITE (x1/4), MAGNETON, METAGROSS |
| Rock | DRAGONITE | MAGNETON, METAGROSS |
| Dragon | DRAGONITE | MAGNETON, METAGROSS |
| Ghost | MEW | SNORLAX (immune), MAGNETON |
| Dark, Bug | MEW | MAGNETON (both), DRAGONITE (Bug) |

| POKéMON | Strength | Weakness | Verdict |
|---|---|---|---|
| BLASTOISE | Solid on both sides, one type, sets the pace with TOXIC and PROTECT | Little damage; 22 of 118 strong species resist both WATER and ICE | Keep |
| DRAGONITE | The only Ground immunity; attacks nothing resists | Ice x4, and no recovery | Keep; the team falls apart without it |
| MAGNETON | Resists 12 types and is immune to Poison; MAGNET PULL stops Steel types from leaving | Ground x4, 50 base HP | Keep over GENGAR: GENGAR would leave Electric and Ice with fewer answers |
| METAGROSS | Best attacker; nothing resists its three attacks together | Ground, Fire | Keep |
| SNORLAX | Absorbs special attacks, outlasts status | Fighting; slow | Keep |
| MEW | Unpredictable: it learns every TM | No resistance but Fighting and Psychic | Keep, last |

**The main weak point is Ground.** Two are weak and only DRAGONITE is immune, and EARTHQUAKE with ICE BEAM hits the whole team. That is a fair puzzle rather than a fault: a player who sees it must still get past OAK's switching. Replacing a member would cost more than it gains.

**Why this is OAK.** BLASTOISE is the partner he began with; DRAGONITE and SNORLAX are KANTO's old giants; MAGNETON is laboratory work, three magnets studied as one. METAGROSS is the one from far away, from a colleague in HOENN. MEW is the subject no one else ever finished. Nothing is there because it is strongest.

# 2. Movesets

All moves below are learnable in this game (**measured** against its level-up, TM, tutor and egg tables). In Generation 3 a move's *type* decides its side: Normal, Fighting, Flying, Poison, Ground, Rock, Bug, Ghost and Steel are physical; the rest, Dragon and Dark included, are special.

| POKéMON | Level | Item | Moves | Nature | EVs |
|---|---|---|---|---|---|
| BLASTOISE | 94 | Leftovers | Surf, Ice Beam, Toxic, Protect | Calm | HP 252, Def 128, SpD 128 |
| DRAGONITE | 95 | Dragon Fang | Dragon Claw, Earthquake, Thunder Wave, Roar | Mild | HP 252, SpA 128, Spe 128 |
| MAGNETON | 96 | Magnet | Thunderbolt, Thunder Wave, Toxic, Reflect | Modest | HP 252, SpA 252, Def 4 |
| METAGROSS | 96 | Metal Coat | Meteor Mash, Earthquake, Shadow Ball, Agility | Adamant | Atk 252, HP 128, Spe 128 |
| SNORLAX | 97 | Leftovers | Body Slam, Shadow Ball, Rest, Sleep Talk | Careful | Def 252, HP 128, SpD 128 |
| MEW | 100 | Lum Berry | Psychic, **Thunderbolt**, **Thunder Wave**, **Soft-Boiled** | Timid | HP 252, SpA 128, Spe 128 |

IV 31, as every trainer from GIOVANNI on. The EVs come to 508 of the 510 any player's POKéMON can have. The other Masters League trainers have 85 in every stat, the same total spread evenly. **New code:** trainer data has no field for natures or EV spreads; a nature is an accident of the trainer's and species' names today. A table of six rows sets both.

**Why each move**

- **BLASTOISE.** SURF and ICE BEAM for steady damage. TOXIC on whatever walls them. PROTECT buys a turn of TOXIC and LEFTOVERS and shows OAK one of the player's moves.
- **DRAGONITE.** DRAGON CLAW is special and EARTHQUAKE physical, so it is mixed. THUNDER WAVE for fast attackers. ROAR is the team's only answer to a POKéMON that has set up; that is its one job.
- **MAGNETON.** THUNDERBOLT is its only attack. The obvious answer is a Ground type, which is immune to both Electric moves, and that is what TOXIC is for: it punishes the obvious switch. REFLECT covers the next one in.
- **METAGROSS.** I compared SHADOW BALL, ROCK SLIDE and PSYCHIC as the third attack against 118 strong species. SHADOW BALL and ROCK SLIDE tie (nothing resists the set, super effective on 58); PSYCHIC gives 50. Your SHADOW BALL stays. AGILITY makes it the sweeper.
- **SNORLAX.** SLEEP TALK lets it act while REST heals it. CURSE is stronger alone but GOLD's SNORLAX already has CURSE and REST, and the team has its sweeper. Five species resist both attacks (STEELIX, SCIZOR, TYRANITAR, AGGRON, REGISTEEL); BLASTOISE and MAGNETON deal with most of them.
- **MEW.** SOFT-BOILED heals half, as RECOVER does. PSYCHIC with FLAMETHROWER, as in the brief, does little to TYRANITAR and HOUNDOOM; TYRANITAR resists both, and the player can raise a LARVITAR. As MEW always comes last, that would hand such a player the ending. PSYCHIC with THUNDERBOLT hits both normally and is super effective on 47 species instead of 32. The cost: STEELIX, CLAYDOL and CELEBI resist it.

**Alternatives.** SNORLAX: Curse, Body Slam, Shadow Ball, Rest with a Chesto Berry. DRAGONITE: Ice Beam for Dragon Claw (super effective on 60 instead of 41). MEW: Calm Mind for Thunder Wave. For rematches, MEW could draw one of three legal sets at random: nobody can be sure what a MEW knows.

**Items.** CHOICE BAND works in this engine but locks its holder into one move, which is the opposite of this battle. OAK's own BAG: decision 1.

# 3. How OAK plays

**Opening.** BLASTOISE leads. He finds out what the player has: damage if it is free, TOXIC on something bulky, PROTECT once to see a move. He gives nothing important away.

**Middle.** He switches to make the player's attacks land on the wrong POKéMON, and spreads status: TOXIC on walls, THUNDER WAVE on fast attackers, never both on a target that needs the other.

**Endgame.** When the player's answers to METAGROSS are gone or paralysed, AGILITY. When they are poisoned, SNORLAX outlasts them. MEW takes what is left.

| The player threatens | OAK likely brings | The player can exploit it by |
|---|---|---|
| Electric on BLASTOISE | MAGNETON | going to a Ground type at the same moment |
| Ground on MAGNETON or METAGROSS | DRAGONITE | using ICE BEAM instead |
| Ice on DRAGONITE | BLASTOISE, METAGROSS | using an Electric or Ground move instead |
| Fighting on SNORLAX | DRAGONITE, later MEW | using ROCK SLIDE instead |
| Fire on METAGROSS | BLASTOISE | using an Electric move instead |

The right-hand column is the battle. Each switch is sensible and each can be read.

**Three ways OAK wins:** METAGROSS after AGILITY; TOXIC with SNORLAX outlasting the rest; MEW against a worn-down last two.

# 4. The AI

## What FireRed has (read in `src/battle_ai_script_commands.c`, `data/battle_ai_scripts.s`, `src/battle_ai_switch_items.c`)

| Wanted | Today | Gap |
|---|---|---|
| Choosing moves | Each move starts at 100 points and scripts add or take a few. Good at not using useless moves | Treats each move alone; does not ask "what happens to me next turn?" |
| Damage | Exact, by the game's own formula | Reads the player's real stats and exact HP |
| Status, recovery, REFLECT, PROTECT | Simple rules, partly by dice | No idea *which* target deserves which status |
| ROAR | Only when a stat is raised by three stages or more | Mostly fine |
| Switching | Only after being hit, only to a POKéMON with a super effective move, and then one time in two or three | Never leaves because it is about to faint |
| Who comes in next | Prefers the POKéMON whose own types are *weakest* to the opponent's, if it has a super effective move | Looks like an original FireRed mistake: the comparison is upside down |
| Remembering moves | Four moves for the *side*, not for each POKéMON | After the player switches, it credits the new POKéMON with the old one's moves |
| Prediction, win conditions, ace kept for last | None. (Executive Max's held-back ace exists, for replacements only) | New code |

**Does it cheat?** **Measured:** in 810 of 810 decisions OAK's choice was already final when the player's menu opened. The engine asks him while the menu is still empty. But the switching code does read the player's real ability, and the damage code real stats. OAK should use neither.

**Measured: 40 battles** with the brief's team and levels, stock AI. The moves were the brief's too, with SOFT-BOILED for RECOVER; WILL-O-WISP stayed for the test. The player was a script that attacks with its best move, with the MT. SILVER test team (level 95), no items.

| | Stock AI |
|---|---|
| Switches by choice | 1 in 810 decisions |
| POKéMON above half HP about to be knocked out in one hit (by an average roll) | 63 times; it left 0 times |
| Most common of those | METAGROSS facing PILOSWINE (20), DRAGONITE facing GYARADOS (19), BLASTOISE facing AMPHAROS (15) |
| MEW sent before it was the last | 5 of the 14 battles it appeared in |
| Battles won by the player | 0 of 40 |

The last line says more about levels than about OAK: the script never switches, heals or uses status, and that team is not a strong one. It does show that raw strength is not what is missing.

## What to build (new code)

One module for OAK, in one new C file, switched on by an unused bit of the trainer's AI flags (bits 10 to 28 do nothing today). Three hooks: choosing an action (`AI_TrySwitchOrUseItem`), choosing a move (`OpponentHandleChooseMove`), and choosing a replacement (`GetMostSuitableMonToSwitchInto`). Every other trainer keeps FireRed's AI.

```
 what he has seen  ->  what the player may do  ->  score every option  ->  choose, not perfectly
 (memory)              (guesses with odds)         (4 moves + 5 switches)   (close options by dice)
```

1. **Memory.** For each of the player's six: whether it has been seen, the moves it has used, its ability and item *if revealed*, and whether the player tends to switch when threatened.
2. **Guesses.** Known moves count fully. Each unknown slot is filled by a typical attack of the POKéMON's own types, with lower odds. Stats are estimated from species and level; HP from the bar, as a player sees it.
3. **Scores, in one unit: share of a full HP bar.** Damage expected to deal, minus damage expected to take, plus the value of status, healing or a boost over the next turns. A switch pays for the hit taken on the way in. As everything is in the same unit, "attack", "poison" and "leave" can be compared.
4. **Choice.** The best option most of the time; another only if it is within a small margin. So he varies between good moves and does not throw the battle away at random. One number sets how sharp he is.

*Example.* DRAGONITE (full HP) faces a PILOSWINE that has shown ICE BEAM. Stay: deals about 0.4, then faints: 0.4 - 1.0 = **-0.6**. Switch to BLASTOISE: deals nothing, takes about 0.2: **-0.2**. He switches. If the player switched the last two times DRAGONITE was threatened, the odds of ICE BEAM drop and staying starts to look better. That is prediction without peeking. (The numbers are made up for illustration.)

5. **Team rules on top.**
   - MEW never enters while another can fight.
   - DRAGONITE is worth more while MAGNETON or METAGROSS live and the player has shown a Ground move; METAGROSS is worth more while no answer to it is left.
   - No switch straight back and forth: each recent switch makes the next one cost more.
   - At most one PROTECT in a row, and no healing that only drags the battle out.

**Fairness rules, each with a test:** no reading of unseen party members, unrevealed moves, abilities or items, exact HP, or the player's choice. No changed odds, stats or critical hits.

## Limits

- The AI looks one turn ahead, with estimates for later ones. Deeper search is not worth its complexity here.
- It will not recognise every plan (for example PERISH SONG or BATON PASS chains) unless given a rule.
- Speed is not a concern (**unchecked**, but about nine options against six guesses is roughly 50 damage calculations once per turn).

# 5. Roadmap

Each stage can be played on its own, and stopping after any of them leaves a working battle.

1. **Built 2026-12-20. The battle and the scene, with FireRed's AI.** Team, natures, EVs, MEW kept for last, OAK's LAB, dialogue, reward, an `oak` playtest scenario. `src/data/trainers.h`, `src/data/trainer_parties.h`, `include/constants/opponents.h`, `src/masters_league.c`, `data/maps/PalletTown_ProfessorOaksLab/`, `src/cheats.c`, `src/new_game.c`. In the lab's script the new check must come before the RAINBOW WING's, which catches every player past the Reclamation; a player who has not yet had the WING gets it first.
2. **Built 2026-12-20. The simulator.** Extend `tools/reclamation_trials.py`'s player (already done as a throwaway for the numbers above) so it can switch, heal, set up and use status, with seven teams.
3. **Built 2026-12-20. Memory and replacement.** OAK remembers each POKéMON's moves and sends in a sensible next one.
4. **Built 2026-12-20. Switching.** The largest gain in the numbers above.
5. **Built 2026-12-20. Scoring moves:** status, recovery, AGILITY, ROAR, PROTECT.
6. **Built 2026-12-21. Prediction, dice, team rules.**
7. **Tuning:** first the AI's sharpness, then the levels.

## Testing

**Positions,** 50 tries each, checking how often he does the sensible thing: DRAGONITE against a revealed ICE BEAM; MAGNETON against a Ground type, hit and not yet hit; METAGROSS with a free turn; SNORLAX at 30% HP; a target already poisoned; a player with three CALM MINDs; OAK's last two left.

**Whole battles,** 40 per team: offense, recovery, setup, status, switching, Ground-heavy, Fighting-heavy.

| Question | Target (proposed) |
|---|---|
| Leaves when a healthy POKéMON is about to faint and a safe one is there | 60 to 85% (now 0%) |
| MEW before last | never |
| Status on a target that cannot get it | never, once he has seen why |
| Teams that win at least 1 battle in 5 | at least 5 of 7 |
| Best team's win rate | at most 3 in 5 |
| Typical length | 25 to 45 turns |

The script plays worse than a thoughtful person, so these rates are a floor. Whether OAK *feels* clever, only play-testing shows.

# 6. The experience

## Scene

In OAK's LAB, where the player chose their first POKéMON. Nobody points to it; BLUE's "say it loud, so GRAMPS can hear it" is hint enough. Drafts:

> OAK: {PLAYER}! So it was you BLUE was shouting about. I heard him all the way down here.
> You came to this room with no POKéMON at all. I have followed every step since.
> I studied POKéMON all my life. But I never did find out one thing.
> At the harbour I tested you. I was being a professor. Today I would like to be a TRAINER.
> No title. No crowd. Will you battle an old man?

- **Battle starts:** "Don't hold back. I won't."
- **MEW comes out** (new code: a message in battle): "I have never shown this one to anybody."
- **OAK wins:** "Not quite yet, {PLAYER}." (his words at the harbour). The team is healed and he waits; a loss costs nothing, as at the harbour.
- **The player wins:** "Splendid. Simply splendid!" (also the harbour's), then:

> OAK: Fifty years of notes, and you still surprised me.
> I used to ask what a POKéMON is. I should have asked what it becomes, beside somebody like you.
> There is nothing left for me to teach. From one POKéMON MASTER to another: thank you.

## BLUE and OAK

| | BLUE | OAK |
|---|---|---|
| Feeling | The summit of a rivalry | A conversation with a teacher |
| Place | Mountain top, Champion's music | The lab, at home |
| Strength | Power: three legendaries, levels to 100 | Judgement: one legendary, and it waits |
| Plays | Attacks; FireRed's AI | Switches, weakens, waits |
| Beaten by | A strong team | A plan that changes |

## Reward

Proposed: **JIRACHI, level 70** (as DEOXYS, HO-OH and CELEBI). No script, wild table or trade in the game gives one now (**read**). It grants wishes, and that is the gift: "It wakes for seven days in a thousand years. I have nothing left to wish for." BLUE has one too; the owner settled on 2026-12-18 that legendaries are rare, not unique. Others not obtainable today: LATIAS, LATIOS, REGISTEEL. MEW stays OAK's.

# Decisions (the project owner, 2026-12-20)

1. **No items from the BAG on either side** (the owner, late on 2026-12-20): the player's BAG stays shut in this battle and OAK carries none. Held items stay. Before that, the same day: allowed on both sides, OAK with five FULL RESTOREs and five, then two, REVIVEs; battles ran to a median of 76 turns.
2. **No "Will you switch?" offer** in this battle, whatever the OPTIONS say (the owner, later on 2026-12-20, after stage 3's measurements; it stayed at first). The offer named OAK's next POKéMON, MEW too, and let the player answer it for free.
3. **MEW:** THUNDERBOLT.
4. **Reward:** JIRACHI, level 70.
5. **Rematches:** without limit, no second reward.
6. **Music:** the Champion's theme of the first generation, as an homage, with the Game Boy's own sound (MUS_VS_OAK; ADR 0002's exception). BLUE keeps FireRed's arrangement. **Measured** in the running game against the note file: all 1309 notes of the first 103 seconds have the right pitch, but three that a sound effect of the battle's opening covered. It is about 3 dB louder than BLUE's theme.
   **Changed 2026-12-21 (the project owner):** OAK's battle plays RED's battle theme from Crystal (its Champion theme, `championbattle.asm`) with the Game Boy Color's sound (MUS_VS_OAK, profile `gameboy-championbattle`), and the first generation's theme above goes to BLUE's battle on MT. SILVER (MUS_VS_BLUE_LAST), still with the Game Boy's sound. **Measured** the same way: 1261 of the 1267 notes of the first 103 seconds have the right pitch; the other six fall under the sound effects of the battle's opening. Crystal's two fine detunes (`pitch_offset`) are not reproduced, and the song has no drum channel in Crystal either.

# Stage 1 as built (2026-12-20)

`src/oak_battle.c` holds what is OAK's alone; `tools/tests/check_oak_battle.py` checks every path; scenarios `oak-battle.txt` and `oak-battle-mew.txt`; playtest start `oak`.

- The agent's choices: a FULL RESTORE when the POKéMON in battle is under a quarter of its HP (FireRed's rule). A REVIVE for the highest-level fainted one, when two have fainted and the one in battle is above half HP; none once MEW is out, so MEW stays last whatever happens. ROAR and WHIRLWIND cannot drag MEW out early either.
- MEW's sets in rematches, one at random: the first battle's; CALM MIND, PSYCHIC, ICE BEAM, SOFT-BOILED; SWORDS DANCE, EARTHQUAKE, SHADOW BALL, SOFT-BOILED (Jolly, HP 252, Atk 128, Spe 128). All LUM BERRY.
- With six POKéMON in the party, JIRACHI waits at OAK's until there is room. Beating him heals the team.
- **Measured** (`tools/oak_trials.py`, level 95 test team, an attacking script, 20 battles each): with items the player won 3, median 76 turns, OAK used 9 items a battle; without the player's items 0, median 20 turns. MEW never came early. The length is far past the 25 to 45 turns aimed at, and both BAGs cause it.

# Stage 2 as built (2026-12-20)

`tools/oak_trials.py` plays the battle with seven teams from `tools/oak_teams.py` (level 95, IVs 20, 85 EVs in every stat, neutral natures; every move checked against the game's tables before each run). The player scores every option each turn in shares of an HP bar (4 moves, 5 switches, the BAG) and takes the best; it answers the "Will you switch?" offer. It knows OAK's moves and stats, as a player who has fought him before, and never his choice. `--log SEED` explains one battle turn by turn.

**Measured**: its damage estimates against what the game then did, over 14 battles: within about 15% for most pairs, once the BADGES' tenth on the player's stats was counted. BLASTOISE comes out 15 to 25% low (LEFTOVERS and PROTECT between hits).

**Measured**, FireRed's AI, OAK with five FULL RESTOREs and two REVIVEs, 20 battles a team:

| Team | Won, both BAGs | Median turns | Won, player without BAG | Median turns |
|---|---|---|---|---|
| Offense | 20 | 38 | 9 | 38 |
| Recovery | 20 | 134 | 8 | 124 |
| Setup | 20 | 28 | 20 | 26 |
| Status | 4 | 120 | 0 | 40 |
| Switching | 19 | 101 | 8 | 56 |
| Ground | 1 | 54 | 0 | 19 |
| Fighting | 1 | 43 | 2 | 28 |
| All | 85 of 140 | 55 | 47 of 140 | 34 |

- OAK had a POKéMON above half HP facing a knockout, with a safe one waiting, 369 times with both BAGs: he left 0 times (4 of 239 without the player's BAG). He switched by choice 0.28 times a battle. MEW never came early.
- He used a status move on a target that could not get it 24 times in 774.
- **The setup team wins every battle** in under 30 turns, BAG or not: nothing in FireRed's AI answers a POKéMON that raises its stats, though DRAGONITE has ROAR. Stage 5's first job.
- **Ground and Fighting teams lose nearly always**, though Ground is the team's weak point on paper: BLASTOISE leads and SURF beats most of them, and they are frail against special attacks. A person may do better; the script does not plan around BLASTOISE.
- **Length.** Two REVIVEs instead of five took the median from 60 turns (10 battles a team) to 55. The long battles are the slow teams': 40 of 140 last 100 turns or more, and 3 reached the 300-turn stop. The player's own healing is what stretches them, not OAK's.
- Against the targets of section 5: five of seven teams win at least 1 in 5 with both BAGs (target: at least five), but three win 19 or 20 of 20 (target: the best at most 3 in 5). Stock OAK is too easy for some teams and too hard for others.

# Stage 3 as built (2026-12-20)

`src/oak_ai.c` is OAK's own thinking; `tools/tests/check_oak_ai.py` tries it in set positions.

- **Memory.** Each move is noted when the game says "used ...!", for that POKéMON's place in the player's party; forgotten at the start of every battle. 48 bytes.
- **What he sees of the player's POKéMON:** species, level, HP bar to the pixel, status, raised and lowered stats. Its stats he works out from species and level (IVs 15, no EVs, the BADGES' tenth). Moves not yet seen count as an attack of power 80 of each of its own types, at 60% odds. Abilities and held items of the player's he ignores for now.
- **Replacement.** For each of his own that can come in: what it does to the player's POKéMON minus what it takes, in hundredths of an HP bar, a knockout counting 50 more and the faster one's coming first. The best comes in. MEW waits as before. The same choice serves FireRed's rare voluntary switch until stage 4.
- **Checked:** QUAGSIRE after EARTHQUAKE meets DRAGONITE, though it carries an ICE BEAM not yet shown; after ICE BEAM too, SNORLAX. HERACROSS after BRICK BREAK meets neither SNORLAX nor MAGNETON. The choices stay the same with the player's real stats set to 1 or 999, and whoever waits in the party.

**Measured** (10 battles a team, both BAGs; "as good as any" = within .05 of the best he had, judged with everything known):

| | FireRed's rule | OAK's |
|---|---|---|
| Replacements as good as any he had | 132 of 329 (40%) | 239 of 321 (74%) |
| How far the chosen one fell short, on average | 0.53 of an HP bar | 0.18 |
| Battles the player won | 41 of 70 | 42 of 70 |
| Median turns | 51 | 54 |

The replacements are much better and the results the same. Two reasons: the "Will you switch?" offer lets the player answer every replacement for free (the script takes it three to five times a battle), and he still never leaves a lost matchup. Stage 4.

**Limit found.** The game's EWRAM is 99.9% full (about 300 bytes free after this stage). Later stages must stay small or find room.

# Without the "Will you switch?" offer (measured 2026-12-20)

OAK as of stage 3, two REVIVEs, no offer; 20 battles a team. Beside it, stage 2's numbers: FireRed's replacement rule, with the offer.

| Team | Won, both BAGs: before | now | Median turns now | Won, player without BAG: before | now | Median turns now |
|---|---|---|---|---|---|---|
| Offense | 20 | 19 | 40 | 9 | 7 | 31 |
| Recovery | 20 | 17 | 114 | 8 | 3 | 98 |
| Setup | 20 | 20 | 31 | 20 | 19 | 32 |
| Status | 4 | 0 | 88 | 0 | 0 | 42 |
| Switching | 19 | 15 | 88 | 8 | 0 | 59 |
| Ground | 1 | 1 | 48 | 0 | 0 | 20 |
| Fighting | 1 | 0 | 44 | 2 | 0 | 26 |
| All | 85 of 140 | 72 of 140 | 51 | 47 of 140 | 29 of 140 | 36 |

- The player wins less often, most of all the teams that lived on the free switch: the switching team without a BAG went from 8 wins to 0. Stage 3's replacements alone had changed nothing (41 and 42 of 70), so this is the offer's doing.
- Setup still wins nearly every time and Ground, Fighting and Status nearly never. Removing the offer did not even this out; OAK's own play must (stages 4 and 5).
- Length is about the same: median 51 turns with both BAGs (55 before), 36 without (34). 27 of 140 battles still last 100 turns or more.
- His replacements were as good as any he had in 462 of 617 cases (75%) and 394 of 530 (74%).
- He still left a POKéMON that was about to faint 1 time in 325, and 5 in 169.
- A fault in the script, found here and mended: with only a useless move left it stood still until the 300-turn stop. All ten such battles of this run were played again and stayed losses; stage 2's six stopped battles were counted as losses too.

# Stage 4 as built (2026-12-20)

`OakChooseSwitch` in `src/oak_ai.c`, asked once the game has made sure his POKéMON can leave (trapping, MAGNET PULL).

- He leaves when his POKéMON is **losing** the exchange (what it deals minus what it takes is below zero, by the same judgement as stage 3) and another stands better by at least 25 hundredths of an HP bar, after taking on its way in the attack meant for the one that leaves. One that would not survive coming in is not considered.
- For two turns after a switch, another must be worth 40 more.
- A POKéMON that a second such hit would bring down counts as half lost (25); if both are in that place, the slower one is.
- MEW waits as before.
- **Checked** (`check_oak_ai.py`): DRAGONITE stays in front of a STARMIE that has shown nothing, takes the ICE BEAM, leaves for SNORLAX the turn after, and SNORLAX stays; the same with STARMIE's real stats set to 1 or 5.

**A first version chased.** It left whenever another stood 25 better, losing or not: 10.7 switches a battle, and with a player who switches too, the two went round (METAGROSS and SNORLAX against GYARADOS and TYRANITAR for 18 turns). Median 73 turns with both BAGs. The player can undo a chase for free by switching; a retreat he cannot. Hence "only when losing".

**Measured**, 20 battles a team, no switch offer, two REVIVEs:

| | Stage 3 | Stage 4 |
|---|---|---|
| His switches a battle, both BAGs / player without | 0.44 / 0.37 | 6.2 / 3.8 |
| He left a POKéMON about to faint with a safe one waiting | 1 of 325 / 5 of 169 | 42 of 449 / 25 of 231 |
| Battles the player won, both BAGs | 72 of 140 | 74 of 140 |
| Battles the player won, player without BAG | 29 of 140 | 33 of 140 |
| Median turns | 51 / 36 | 76 / 38 |

By team, wins with both BAGs / without: offense 19 / 7, recovery 18 / 3, setup 19 / 16, status 0 / 0, switching 17 / 7, Ground 1 / 0, Fighting 0 / 0.

- **He is no harder to beat**, and with both BAGs the battle is longer (median 76 turns against 51; 47 of 140 last 100 turns or more). He now plays like someone who knows when to leave, but the turn it costs him and the hit the next one takes are worth about what the saved POKéMON is, while FireRed's rule still picks his moves: the one he brings in often opens with a status move the target cannot get (49 of 836 against 19 of 798).
- "About to faint" in the second row is judged with everything known; he judges by the moves he has seen, so he cannot reach all of them.
- The setup team still wins 19 of 20 and 16 of 20. Stage 5.
- **Open for the owner:** the length with both BAGs. Stage 5 (move choice) should shorten it, since a POKéMON brought in for a reason would then use the reason. If not: fewer FULL RESTOREs for OAK, or a stricter rule for leaving.

# Stage 5 as built, and no items (2026-12-20)

`OakChooseMove` in `src/oak_ai.c` replaces FireRed's move choice for OAK. Each usable move gets a value in hundredths of an HP bar and the highest is used (dice are stage 6).

- **Attacks:** the share of the player's POKéMON they take on average, 50 more for a knockout.
- **TOXIC** 45 when his attacks take under a quarter, else 25; **THUNDER WAVE** 45 against what outruns him, else 20. Neither on a target with a status, of a type that cannot get it, or after two tries that did nothing (an ability he could not know, like IMMUNITY).
- **PROTECT** 30 while the target is poisoned, never twice running. **ROAR** 25 a raised stage, if he lives through the turn and somebody can be dragged out. **REFLECT** against a physical best attack. **AGILITY** when it makes him first and he has two turns. **REST** under 45% HP and **SOFT-BOILED** under 55%, unless the player takes half his HP a turn. **CALM MIND, SWORDS DANCE** up to two stages while the hits are light. **SLEEP TALK** asleep, and nothing else then.
- He knows an ability a species always has (LEVITATE on GENGAR), and LEVITATE, the absorbing abilities and THICK FAT then count.
- **Checked** (`check_oak_ai.py`): no TOXIC on a poisoned target, no PROTECT twice; MAGNETON uses TOXIC, not THUNDER WAVE or THUNDERBOLT, on a Ground type; DRAGONITE ROARs after three raised stages and not before; SNORLAX RESTs at 30% and not at full, then SLEEP TALKs; TOXIC on an IMMUNITY SNORLAX twice at most.

**Measured**, no items on either side, 20 battles a team. Left: stage 4's OAK with FireRed's move choice, built for this comparison only.

| Team | FireRed's moves: won | median turns | OAK's moves: won | median turns |
|---|---|---|---|---|
| Offense | 14 | 27 | 9 | 26 |
| Recovery | 10 | 80 | 10 | 45 |
| Setup | 18 | 27 | 19 | 24 |
| Status | 0 | 38 | 2 | 32 |
| Switching | 17 | 40 | 18 | 39 |
| Ground | 0 | 22 | 1 | 18 |
| Fighting | 1 | 26 | 0 | 22 |
| All | 60 of 140 | 30 | 59 of 140 | 27 |

- **Length is settled by the items, not the AI:** median 27 to 30 turns either way, 6 and 3 battles of 140 past 100 turns (47 with both BAGs). Section 5's target was 25 to 45.
- **His own move choice wins him nothing overall** against this player (59 against 60). FireRed's rule was already choosing strong attacks; his gains (no wasted turns, ROAR, REST at the right time) are small beside the matchups.
- **The spread is the open problem:** setup 19 and switching 18 of 20, Ground, Fighting and Status 0 to 2. The script knows his whole team, as a player on a later rematch does; the losers are teams BLASTOISE's SURF and METAGROSS run through.
- Not explained then: 14 of 40 status moves against the status team counted as wasted by the script's measure, though the positions checked are right. Explained in stage 6 (one battle, no PP left).

# Stage 6 as built (2026-12-21)

All in `src/oak_ai.c`; what he remembers of the player takes 13 bytes (`sRead`). He takes stock once a turn, before he chooses, of what the player did the turn before. Nothing reads this turn's choice.

- **Reading the player, 1: does the feared attack come?** Each turn his POKéMON was losing, he notes whether the attack he feared was used (`carried`) or the player did something else, a different move or a switch (`dodged`): the play of somebody who expected him to leave. Staying is then valued as *odds the attack comes* × how he stands + *the rest* × his own attack for nothing. He starts at 90% and one turn counts as much as one of two imagined ones.
- **Reading the player, 2: is a POKéMON about to fall called back?** Counted the same way (`fled`, `stood`), starting at 30%. From 50% on, a knockout counts for less (it may land on a newcomer chosen to take it), and AGILITY, SWORDS DANCE, CALM MIND or a status move for more. That is the free AGILITY for METAGROSS of section 3.
- **Dice.** Among moves within 8 of his best he takes the best 7 times in 10. A switch that is only just worth it he makes 65 times in 100, a point more for each point it is better: a clear one always.
- **Team rule: no progress.** Four turns without a new low on the player's HP bar, and he brings the POKéMON that stands best, losing or not. This is the "not explained" of stage 5: in one battle BLASTOISE had run out of SURF and ICE BEAM against a STARMIE with RECOVER and used TOXIC on it, already paralysed, 14 turns running, the first move left when nothing is worth anything.
- **Already there:** MEW last, one PROTECT in a row, no switch straight back, no healing under heavy fire.
- **Not built:** DRAGONITE and METAGROSS "worth more" (section 4, rule 2). No position showed a difference a check could hold on to, and a rule without a check is not worth its lines. The project owner agreed to leave it out (2026-12-22).
- **Checked** (`check_oak_ai.py`): DRAGONITE leaves a LAPRAS that has shown ICE BEAM; he counts three turns on which it did not come; after ten he keeps DRAGONITE in with SNORLAX ready; METAGROSS attacks a POKéMON about to fall, and after it was called back a few times uses one such turn, and only one, for AGILITY; BLASTOISE getting nowhere against a STARMIE stays three turns, then brings another; DRAGONITE uses DRAGON CLAW mostly and EARTHQUAKE now and then against a QUAGSIRE. Every earlier check still passes.

**Measured**, no items, the same player as stage 5, 20 battles a team:

| Team | Stage 5: won | Stage 6: won | median turns |
|---|---|---|---|
| Offense | 9 | 12 | 29 |
| Recovery | 10 | 13 | 82 |
| Setup | 19 | 19 | 20 |
| Status | 2 | 0 | 31 |
| Switching | 18 | 13 | 44 |
| Ground | 1 | 1 | 20 |
| Fighting | 0 | 0 | 23 |
| All | 59 of 140 | 58 of 140 | 29 |

And against a new test player (`--reader`) that expects him to leave a matchup the way he left it before and plays against the POKéMON he brought, 10 battles a team: 31 of 70 against stage 5's OAK, 28 of 70 against stage 6's; the switching team 10 of 10, then 6.

- **Overall nothing has moved** (58 against 59), and with 20 battles a team a difference of three or four is chance. The switching team's 18 to 13 and 10 to 6 point the same way and may be his reading; it is not shown.
- **The reading player is a weak test:** it found a matchup to read 0.6 times a battle. What stage 6 is for, a person who learns his habits over several rematches, the script cannot play. Play-testing has to show it.
- The recovery team's battles are long again (median 82 turns, 45 before): to look at in stage 7.
- His reading changes slowly: ten turns in the check above before DRAGONITE stays. Stage 7's to tune (`TRUST_AT_FIRST`, and the weight of two).
- The spread between the teams is as it was: setup 19 of 20; status, Ground, Fighting 0 or 1.
