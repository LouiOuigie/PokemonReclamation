# Domain Docs

This repo is single-context: one `GLOSSARY.md` and one `docs/adr/` at the root, covering both the project tools and the game in `pokeTBD/`.

## Before exploring, read these

- **`README.md`**: what the project is for (version 1, the comeback; version 2, the challenge to level 100).
- **`GLOSSARY.md`**: the project's words (Theft, Stolen Party, Lockout, Reclamation, Debug start, …).
- **`docs/adr/`**: the decisions that are hard to reverse. Read the ones that touch the area you are about to change.
- **`docs/johto-status.md`**: what is built, what is a placeholder and what waits, area by area.

## Use the glossary's vocabulary

When your output names a domain concept (an issue title, a commit message, a test name), use the glossary's term, not the synonyms it lists under _Avoid_. If a concept you need is missing, add it to the glossary when the user settles it.

## Flag ADR conflicts

If a change would contradict an ADR, say so explicitly instead of silently overriding it, and update or supersede the ADR in the same change once the user agrees.
