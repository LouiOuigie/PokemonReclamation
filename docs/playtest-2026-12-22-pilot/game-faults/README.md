# Repeatable game faults

Each folder has a save (`session.json`, `state.ss`) and `log.log`. Load a save only on the build its log names.

| Folder | Build | Do | Expected | Seen |
|---|---|---|---|---|
| `elm-does-not-heal` | `a12f8a3d`, summons start | Talk to Elm with hurt Pokemon after choosing a starter (`press A`, `text 80`) | He heals them: "If your POKeMON are hurt, come back here and I will see to them." | Only the text. `NewBarkTown_ElmsLab_EventScript_ElmAfterStarter` has no healing. Found by `laurel`, which left with 4 and 2 HP |

`elm-does-not-heal` and Mahogany's outdated line are fixed on main in `0964d4d1` and retested there: Elm took Chikorita from 14 to 23 of 23 HP, and the old man names Route 44, the Ice Path and Blackthorn.

**Withdrawn: `goldenrod-gym-corridor`.** This said a beaten trainer blocks the only way to Whitney. Wrong: there is an open way round on the west side. The mistake was trusting `goto`; see `tool-faults/goto-goldenrod-gym`. The folder is kept as the record.
