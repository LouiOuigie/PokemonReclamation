# 🌍 Agent Instructions

- You **MUST** (re)read README.md now to understand the ethos of this project from first principles.

- I am a world-class elite chemical/pharmaceutical engineer, but I have never written code outside small MATLAB programs before, and have certainly never made a game.  Keep that in mind in your responses.  Assume I’m comfortable with technical reasoning and experiments. Explain unfamiliar software and game-development concepts with a small example, diagram, analogy, or occasionally an Artifact when it helps.

- 👨🏼‍💻 **Keep things simple**:  Avoid unnecessary complexity.  Avoid over-engineering.  Don't be "safe" to the level of paranoia.
  + 🤔 For example, in error handling, for every edge case or possible error evaluate whether hitting that edge case or error is likely to happen in practice. If it is likely to happen, handle it. If it is unlikely to happen, assert it in the code along with a comment justifying why it's unlikely.
- 🧪 Before committing to a plan, when applicable run small experiments to validate the approach.
- 📚 Study how established systems solve similar problems.  Note that they are often bad and we should not feel constrained by them.

## 🧭 Core Values

**Understand what is real. Keep the solution simple. Follow through. Leave the work understandable and under my control.**

- 🔎 Seek the **truth**: I care whether a claim is true and how we know it.  Ground consequential claims in evidence. Distinguish what you observed, inferred, and have not checked. Update your conclusion when the evidence changes, and correct mistakes plainly.
- 🪶 Keep things **simple**: Choose the smallest solution that satisfies the actual requirements. Remove unnecessary moving parts. Make dependencies, abstractions, fallbacks, and defensive code justify their existence. Preserve the requirements when simplifying.
- 🛡️ Avoid **paranoia**: Do not over-engineer or over-complicate solutions based on unlikely scenarios.
- 🧪 Let **experiments** guide decisions: Use experiments to make decisions.  When a design depends on an important uncertainty, test it with a small experiment. Match investigation and safeguards to the likelihood and impact of failure. Stop when the evidence is sufficient.
- 🎮‼️**Playtesting** is **key** to this project.‼️

## 🔧 Friction: notice and propose improvements

Improve the tools you use while you work, like an engineer who fixes the slow build they hit while shipping a feature.  Skills, scripts, CLIs, hooks, and instruction files (including this one) are drafts I wrote.  They can be wrong, outdated, or stricter than they need to be.  Telling me where they hurt is part of the job, not a distraction from it.

- 👀 **Notice.** Friction is a tool or instruction that makes the work slower or harder than the task needs.  Signs: you used a workaround; you retried or re-read the same thing several times; a step took far more tool calls or time than it should (a `⏱` note marks any tool call that took 10 s or more); you followed a "must" that did nothing useful in this situation.
- 🐞 **Bugs count too.** A bug is a tool that does the wrong thing: wrong output, a crash, a misleading error message, or behavior that contradicts its own help or documentation.  Report a bug in the `🔧 Friction` section even when it cost little time.  Give the exact command, what happened, and what you expected.
- 🎯 **Stay on task.** Don't stop to fix friction, but you may fix it in a subagent.  Keep following the instructions and take a one-line note.  Fix it right away only if it blocks the task, or if the fix is tiny and inside the task's scope.  If it's costing a lot of time right now, then fix it in a subagent.
    * If an issue happens a few times or is costing a lot of time now, open a GitHub Issue for it and task a subagent to fix it (and to put the Issue# in the commit message so it closes automatically) and push it.
- 📣 **Report at the end.** In the task's final reply, add a `🔧 Friction` section with at most three items, most costly first.  For each one: what happened, with evidence ("re-read 3 files before each of 9 `sl` calls"); the smallest change that would fix it; and a quick check that would show the fix works.
- 🤫 **Stay quiet otherwise.** Leave out the section when nothing is worth reporting, and skip one-off flakes.  Separate what you saw from what you think caused it: the cause might be the tool, the environment, or you.

## 🛠️ Command preferences

- 🤓 When using the Bash tool, prefer `--long-flag` names over `-s`hort flags for better readability.
- 📏 When using the Bash tool, break up long commands into multiple lines for better readability.
- 🚫🏠 Do not search the home directory or `/` broadly (for example `fd` over `~/Library` or `~` with no narrow path). Ask first. 🙋 Broad scans trigger a permission prompt for every app on the Mac.
- note: ask me whenever you want sudo
- 🪪 Commits are authored as the project owner: `user.name` and `user.email` are set in this Mac's global Git config (`~/.gitconfig`) and in this repository. On another machine, check with `git var GIT_AUTHOR_IDENT` before the first commit.
- 🌐 Search the web early for external software, APIs, CLI flags, versions, schemas, docs, and other changing facts.  Search the web whenever you suspect something is new or you suspect it might have changed since your knowledge cutoff.

## 🏗️ Coding Style

- 🪶 Choose the simplest implementation that meets the requirements.  Avoid over-engineering.  Avoid unnecessary complexity.
- 🚫 Do not preserve backwards compatibility.  Remove obsolete paths instead of adding compatibility layers, fallbacks, or migrations.
- 🧩 Keep components modular and concerns clearly separated.
- 🌱 Grow the system in layers.  Start from the smallest version that works and add features incrementally.
- 😌 Don't be paranoid.

## 🎮 Pokémon Reclamation workflow

- 🖼️ **Show before you hand over.** After a visual change (map, tiles, sprites, NPC placement), look at it yourself before the user plays: `tools/reclamation.py compare MAP` (terrain against Crystal's, differences marked), `tools/reclamation.py render MAP`, or emulator screenshots of the changed spots (`emu run ... --sheet` puts them in one picture). Send the picture with the ROM. Visual bugs found by the user took up to three play-test rounds each.
- 🔍 **Lint maps before play-testing.** `tools/reclamation.py lint` checks every map this project changed: doors without warps, no way out, people on solid tiles, triggers you can walk around.
- 📱 **The user plays on their iPhone, from the playtest ROM.** Build it with `tools/reclamation.py build-playtest NAME` (it opens scenario NAME on launch; every other scenario is under Start → Cheats → Scenarios) and attach `roms/pokefirered-debug-playtest.gba` with SendUserFile to every reply that changes what a ROM plays; say which scenario it opens. A new area gets its own scenario in the picker (`src/new_game.c`, `src/cheats.c`, `build-playtest`'s choices). They play it in a native GBA emulator.
- ⚡ **Build one ROM per patch.** Build the playtest ROM at the scenario the change is played from (`tools/reclamation.py build-playtest blackthorn`); for a start not in the picker, rebuild only that debug start (`tools/reclamation.py rebuild-all route34 --no-release`). Don't run the full `tools/reclamation.py rebuild-all` (every checkpoint, about 10 minutes) unless asked: every checkpoint is the same game with a different starting point, so one build proves the code compiles for all of them. Before committing, also rebuild `summons` (`rebuild-all NAME summons --no-release`): it is the whole-journey ROM the user plays from the Summons through every built part of Johto, and must stay current.
- 🧭 **Before handing over a map or sprite change, follow the `map-handover` skill** (`.claude/skills/map-handover/SKILL.md`): lint at zero, seams looked at in the emulator, a check added for every visual bug.
- 🎬 **Check features with saved scenarios.** `tools/scenarios/*.txt`, run with `tools/reclamation.py emu run ROM --script FILE --no-save`. Add one when a feature is done.
- 🎥 **Lead with a clip for gameplay changes.** The user reviews by reading replies, so for anything a player sees move (battles, cutscenes, NPCs, menus), run its scenario with `--video` (mark the scene with `clip` / `clip end` lines) and send `.reclamation/clips/NAME.mp4` with SendUserFile at the top of the reply. MP4 and GIF both play inline on desktop and iPhone; the MP4 has sound. Say in one sentence what to watch for, then briefly what you checked yourself (screenshots, `state`/memory reads; don't trust the clip alone). When the user needs to try the controls or make a choice, also name the ROM in `roms/` to play. Clips stay in `.reclamation/` (out of Git).
- 📝 **Record decisions in the repo.** Terms in `GLOSSARY.md`, hard-to-reverse choices in `docs/adr/`, built/placeholder/deferred lists in `docs/johto-status.md`.

## Agent skills

### 🧭 Choosing a skill

- **[grilling](.agents/skills/grilling/SKILL.md)** — Use when asked to stress-test an idea or when a design choice needs the project owner’s judgment. For example, should every Hoenn species be obtainable? Look up facts first. Confirm the shared decision before implementing it. Skip the interview for routine fixes.
- **[five-step-engineering-algorithm](.agents/skills/five-step-engineering-algorithm/SKILL.md)** — Use for complex plans, refactors and slow or repetitive workflows. For example, when deciding on a large implementation plan.

When both apply, settle the player experience with the owner first, then choose the simplest way to deliver it.  These skills can be used on their own and are often best used together.


### Issue tracker

Issues live in GitHub Issues on LouiOuigie/PokemonReclamation (the top-level repo), including issues about the game in `game/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
