# Ilex Forest: the Farfetch'd is hidden by treetops at two of its ten spots

Found by `quince`, playing blind on `61ea357f5`. Checked by the supervisor on the same build by placing the bird at each spot in turn (`setvar VAR_ILEX_FOREST_FARFETCHD 1..10`, `warp IlexForest`).

- `ten-spots.png`: the bird stands two tiles below the player. It is plain at spots 1-5, 7, 8 and 10. At spot 6 (26,37) only the tip of the leek shows; at spot 9 (12,37) almost nothing.
- `quince.png`: `quince` finding it at spot 9.
- Cause: both spots are in the forest's bottom corridor, row 37, where the treetops (metatile 0x2ac) are drawn over people. Crystal's spots, but Crystal draws no treetops over them.
- It matters because herding the bird is how the player gets Cut. `quince` walked past it several times and lost about 7 of its 17 minutes. It can still be found and talked to, so nothing is locked.
- **Fixed by the development session in `63413fce4`, rechecked by the supervisor:** the treetops are now drawn beneath people. `after-fix.png` shows the bird plainly at all ten spots. Its last row is `quince`'s own screens from before the fix: the player and a Trainer hidden the same way.
- The fix's new check over every map, `tools/tests/check_hidden_people.py`: 2639 places looked at, 0 covered, 26 maps skipped.
