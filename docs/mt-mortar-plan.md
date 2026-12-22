# Mt. Mortar: plan (2026-12-14; part 1 built the same day, part 2 on 2026-12-22, see `johto-status.md`)

A side story between Morty and Chuck that also gives a full team experience (issue #69): KIYO, the KARATE KING, trains there with his followers (the project owner, 2026-12-14; a first idea had them robbed by Team Rocket).

## What Crystal has

Four maps: 1F outside, 1F inside, 2F, B1F. `cave_floor` (`tools/gen/unioncave.py`) draws all four without changes (tried 2026-12-14). By what the player needs to get there, worked out from Crystal's collision:

| Part | Needs | Crystal has there |
|---|---|---|
| Left and right mouths, 1F inside's south strip | nothing | MILLER, 2 items |
| 1F inside's middle, past the boulder (21,43) | STRENGTH | MARKUS, 4 items |
| Middle mouth, lake, most of B1F | SURF | 5 items |
| Above the waterfall, 2F, B1F's north-west | WATERFALL (after Clair) | HUGH, KIYO, 10 items |

The left and right mouths are joined on foot, so opening them gives a way past Route 42's water to Mahogany without SURF (as in Crystal).

## Part 1: the camp

- 1F outside and 1F inside, with Route 42's left and right mouths open. The middle mouth stays shut, so nothing behind WATERFALL can be reached.
- Five trainers on foot (29-30), eight in the middle hall (32-35), KIYO last: 14 in all. MILLER and MARKUS are two of them.
- The boulder: KIYO's follower HANK stands by it. Once GORO, DAIKI and MIKA are beaten he battles the player and pushes it aside. No STRENGTH needed (HM04 is in Olivine).
- KIYO moves from B1F to the alcove in the middle of the hall, reached over the ledges: HITMONLEE 36, HITMONCHAN 36, MACHAMP 38 (Crystal: the first two at 34). He gives TYROGUE at level 25 (Crystal: 10).
- The hint for #67 doesn't belong here: none of these people has met Team Rocket.
- Lines must hold whenever the player comes, even after the Radio Tower.
- Wild POKéMON: Crystal's, at 27-30 (Crystal's +14).
- Trainers can be rebattled with the VS Seeker, which now works in caves.
- A `mtmortar` playtest scenario: MORTY beaten, outside the left mouth.

## Part 2: the rest (built 2026-12-22, see `johto-status.md`)

2F, B1F, the middle mouth and the waterfall as in Crystal, with HUGH and the items. Only 2F is behind the waterfall and so after Clair; the middle mouth, the lake and B1F open with SURF, as the table above says.

## Experience (static estimate, trainer battles only)

The 14 trainers give about 37,500. A team of six averages, after Jasmine: 30 now, 32-33 with the camp, 36-37 with the camp and one round of VS Seeker rematches elsewhere, 38 if the camp is rebattled once too. Her team and Chuck's are 37-42.
