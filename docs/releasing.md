# Releasing a version

The steps for v1.0.0 and for every later version. Louie normally handles the steps in **bold**. Max has full project authorization, including withdrawing a broken release and publishing a correction while Louie is away. Louie handles owner-only settings such as repository visibility.

A release is a small **patch** file, never a ROM. GitHub builds it from the source, so nobody has to upload anything by hand.

## Testing builds

Every push to `main` runs **Release patch**. For a batch of commits, Actions follows the first parent of each merge so it builds each revision on `main` once. Download `patch` for the tip or `patch-<commit>` for an earlier revision. Each contains the BPS patch and `checksums.txt` with the source revision.

Once the batch passes, the workflow updates the [playtest prerelease](../../../releases/tag/playtest) if the tip is still current. Keep a copy of the checksums with each download because the files and the `playtest` tag change. Running the workflow by hand only creates an Actions artifact.

Once we choose hosting (#94), a separate workflow could deploy the website on every push to `main` independently of patch publication.

## 1. Before the day

- [ ] Check [save compatibility](adr/0003-keep-the-firered-save-layout.md). Hold any change that breaks existing v1 saves for v2 or later and include a tested converter in that GitHub Release.
- [ ] Confirm credits with both makers (#105). Max prefers commit trailers alone for AI contributions, including generated artwork.
- [ ] The candidate is frozen: its revision and the patched game's SHA-1 are in the release issue (v1.0.0: #99).
- [ ] Prepare `docs/player/release-notes-<version>.md` with `{{PATCHED_SHA1}}` where the verified game hash belongs. The tag workflow fills it in on the draft.
- [ ] No TODO is left in the player docs: `grep -rn TODO docs/player` prints nothing.
- [ ] The version in `game/src/strings.c` (`gText_ReclamationVersion`) is the one about to be released.

## 2. Make the draft

- [ ] **Tag it.** This starts the *Release patch* workflow, which takes a few minutes and makes a **draft** only Louie and Max can see.

  ```bash
  git tag v1.0.0 && git push origin v1.0.0
  ```

- [ ] In the draft's `checksums.txt`, "SHA-1 after patching" is the frozen candidate's. If it differs, stop: the game changed after the tests.
- [ ] Review the draft's notes. Check the version, links and patched SHA-1 against the frozen candidate.
- [ ] Download the draft's patch, apply it by the [getting-started guide](player/getting-started.md), and start the game.

## 3. Go public

- [ ] **Make the repository public** (GitHub → Settings → General → Danger Zone). Everything in it, its history and its issues can then be read by anyone.
- [ ] **Publish the draft** (Releases → the draft → Publish release).
- [ ] In a private browser window, signed out: open the README, follow its links, download the patch and check its SHA-256.
- [ ] Only then post the announcements.

## If a release is broken

Worth withdrawing: the patch won't apply, the game won't start, a save is lost, or the story can't be finished. Anything else can wait for the next version.

1. **Take the download away.** This turns the release back into a draft, so nobody new gets it:

   ```bash
   gh release edit v1.0.0 --draft
   ```

2. Say so where people will look: a pinned issue with what is wrong, who is affected, and whether their save is safe.
3. Fix it on main, with a check that fails without the fix. Set `gText_ReclamationVersion` to `v1.0.1`, write its release notes, and start again at step 1. Never reuse a version number: players use it to tell us what they have.
4. Load a save made in the broken version in the fixed one, play on, save and continue. The notes promise that (ADR 0003).
