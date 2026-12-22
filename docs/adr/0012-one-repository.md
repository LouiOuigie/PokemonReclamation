# Keep the game and its tools together

A change to a generator, its game data and its playtest used to require two pull requests and a submodule update. We decided in #97 to keep them in one repository. Crystal and Gold remain reference submodules.

The merge keeps the project as its first parent. On the game side, we first put the source under the same directory name as the former submodule. This preserves both histories and lets `git log --follow -- game/src/theft.c` trace the moves back to the original file. A snapshot lost line attribution in our trial. Replaying the histories would have changed existing commit IDs.

Use `git log --first-parent` for the project timeline. For a revision before the merge, use a separate checkout and initialize the submodules recorded at that revision. The original FireRed commit `ce6406d8c` has the game at its root. Map lint wraps that tree in `game/` to compare it with today’s working copy.
