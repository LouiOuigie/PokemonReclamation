# Test one question quickly

Write down the question, start and stopping point. For example, can you finish the conversation at Oak’s lab and walk away? Replace `brook` below with your assigned session. Avoid `./p`, which always controls the shared session called `play`. These examples inspect the scene, advance dialogue and try two steps.

```sh
tools/reclamation.py py tools/play.py brook look
tools/reclamation.py py tools/play.py brook "text 80" "walk down 2" shot
```

Use source, route notes or shortcuts only where they leave the answer unchanged. Skipping earlier travel works for the movement check above. It tells you nothing about finding the lab. If measuring battle difficulty, keep the naturally earned team, resources and player decisions. Stop before changing anything that could affect the answer.

Record every skip, reset, hint and automated decision, who made it and why the question still holds. Report the observed result, screenshot, time, party, levels and losses. Flag any question the shortcuts left unanswered. Pause for a checkpoint before outside help.

## When to pause

Batch predictable inputs and stop at decisions. For battles, `b` shows moves, `fight 2` chooses move 2 once and `auto 2` repeats it until a stop. Choose the move yourself.

Stop immediately on a crash, freeze, apparent softlock or unexpected loss of progress. Pause after three consecutive losses to the same opponent unless the supervisor set a different retry limit for this experiment. Pause if you run out of ideas, the helper repeatedly fails or a long grind seems necessary.

Keep the session intact. Don’t reset or overwrite the save. Send the session name, last commands, expected and actual results, team, supplies, time spent and a screenshot if available. Wait for the supervisor.
