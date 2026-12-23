# Repeatable game faults

Each folder has a save (`session.json`, `state.ss`) and `log.log`. Load a save only on the build its log names.

| Folder | Build | Do | Expected | Seen |
|---|---|---|---|---|
| `elm-does-not-heal` | `a12f8a3d`, summons start | Talk to Elm with hurt Pokemon after choosing a starter (`press A`, `text 80`) | He heals them: "If your POKeMON are hurt, come back here and I will see to them." | Only the text. `NewBarkTown_ElmsLab_EventScript_ElmAfterStarter` has no healing. Found by `laurel`, which left with 4 and 2 HP |
| `goldenrod-gym-corridor` | `6d1c11ca`, summons ROM | `goto 8 4`, let Beauty Samantha see you at (19,8), beat her | The way to Whitney stays open | Samantha stops at (19,7), the only way north. Leaving the Gym and coming back puts her at (19,5) again and clears it, so nobody is trapped. She stands at (19,5) with sight 3; the corridor is one tile wide at row 8. Found by `wren` |

`elm-does-not-heal` and Mahogany's outdated line are fixed on main in `0964d4d1`; not retested here yet.
