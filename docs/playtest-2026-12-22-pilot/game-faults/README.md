# Repeatable game faults

Each folder has a save (`session.json`, `state.ss`) and `log.log`. Load a save only on the build its log names.

| Folder | Build | Do | Expected | Seen |
|---|---|---|---|---|
| `elm-does-not-heal` | `a12f8a3d`, summons start | Talk to Elm with hurt Pokemon after choosing a starter (`press A`, `text 80`) | He heals them: "If your POKeMON are hurt, come back here and I will see to them." | Only the text. `NewBarkTown_ElmsLab_EventScript_ElmAfterStarter` has no healing. Found by `laurel`, which left with 4 and 2 HP |
