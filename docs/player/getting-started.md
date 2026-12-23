# Getting started

This guide takes you from your own copy of Pokémon FireRed to the title screen of **Pokémon Reclamation**. You don't need to have used a ROM hack before.

A few words first:

- A **ROM** is a game cartridge saved as a file. FireRed's usually ends in `.gba`.
- A **patch** is a small file that holds only our changes. It is not a game by itself.
- A **patcher** combines the two: *your FireRed ROM + our patch = Pokémon Reclamation*.
- An **emulator** is an app that plays the finished file.

We only give out the patch. You need your own copy of FireRed. Please don't ask us or anyone else here for a ROM.

## 1. Check your FireRed

The patch works with one version only: **Pokémon FireRed (USA), version 1.0**. Version 1.1 looks the same when you play it, but the patch will refuse it. So will LeafGreen, other languages and ROMs that have already been patched.

To tell them apart, check the file's **SHA-1**. This is a fingerprint worked out from the file's contents. The file's name doesn't matter.

| SHA-1 | What it is |
|---|---|
| `41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc` | FireRed (USA) 1.0. **This is the one you need.** |
| `dd5945db9b930750cb39d00c84da8571feebf417` | FireRed (USA) 1.1. The patch won't work. |
| anything else | A different or changed file. The patch won't work. |

The browser patcher in step 3 shows the SHA-1 when you choose your ROM, so you can check it there. To check it yourself:

- **Windows** (PowerShell): `Get-FileHash -Algorithm SHA1 "FireRed.gba"`
- **Mac** (Terminal): `shasum "FireRed.gba"`
- **Linux**: `sha1sum "FireRed.gba"`

Capital or small letters make no difference. If your ROM is inside a `.zip`, take it out first.

## 2. Download the patch

Open the [Releases page](../../../../releases). For normal play, download the **`.bps`** file from the newest numbered release. If you see only a prerelease, the first public release is still ahead. You can skip the “Source code” files.

**Playtesting?** Open the [rolling playtest](../../../../releases/tag/playtest). Download `PokemonReclamation-playtest.bps` and `checksums.txt` together. Keep both files. The playtest changes as we work, even when the version on the CONTINUE menu stays the same. Include the source revision from your copy of `checksums.txt` when reporting a bug.

## 3. Apply the patch

Keep an untouched copy of your FireRed ROM. You will need it again for updates.

### In your browser (any computer or phone)

1. Open [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/).
2. For the **ROM file**, choose your FireRed.
3. Compare the SHA-1 it shows with the one in step 1.
4. For the **patch file**, choose the `.bps` you downloaded.
5. If there is no error, apply the patch. Your browser saves a new `.gba` file.

### On Windows or Linux

1. Download [Floating IPS](https://github.com/Sir-Walrus/Flips/releases) (also called Flips) and open it.
2. Choose **Apply Patch**.
3. Choose the `.bps` file, then your FireRed ROM.
4. Choose a name for the new file, such as `Pokemon Reclamation.gba`.

<!-- TODO (#104): do both routes from scratch with the release download, and correct the button names above if they differ. -->

### If the patcher refuses

| Patcher | What it says |
|---|---|
| Rom Patcher JS | "Source ROM checksum mismatch" |
| Floating IPS | "This patch is not intended for this ROM." It may add the size or checksum it expected. |

Both mean the same thing: this isn't an untouched FireRed (USA) 1.0. **Stop there.** Rom Patcher JS may still let you press the button, but the game it makes will be broken.

Check these in order:

1. Is the SHA-1 exactly the one in step 1? If it is the 1.1 one, that copy can't be used.
2. Did you choose the original FireRed, and not a file you had already patched? For an update, patch the original again.
3. Is the ROM out of its `.zip`?
4. Is the patch complete? Download the `.bps` again.

If the SHA-1 matches and it still fails, [tell us](../../../../issues/new/choose).

## 4. Play

Open the **new** file in an emulator, not your original FireRed.

- **Windows, Mac and Linux:** [mGBA](https://mgba.io/downloads.html). Choose **File → Load ROM**.
- **iPhone and iPad:** [Delta](https://deltaemulator.com). Tap **+** and choose the file.

<!-- TODO (#106): neither has been checked with the release patch yet. Add tested versions here, and correct the menu names if needed. -->
> **TODO before release:** list the emulator versions we tested.

The title screen should say **POKéMON RECLAMATION**. If it says FireRed, you opened the original file.

You're ready. **New Game** starts in Pallet Town, as in FireRed. The [FAQ](faq.md) explains how to reach Johto. Catch new species as you go: you need 60 from Kanto, and later 80 in all.

Once you have saved, the menu with **CONTINUE** shows your version at the top right, such as `v1.0.0`.

## Can I use my old FireRed save?

Yes, if it comes from **FireRed (USA) 1.0**. No conversion is needed. Your team, boxes, bag and progress come with you.

1. In FireRed, save inside the game (**START → SAVE**). A save state won't work.
2. Make a copy of the `.sav` file, and keep the original safe.
3. Give Pokémon Reclamation that copy:
   - **mGBA:** put it next to the patched game, with the same name. For `Pokemon Reclamation.gba` that is `Pokemon Reclamation.sav`.
   - **Delta:** press and hold the game, then choose **Manage Save File → Import Save File**.
4. Open the game and choose **CONTINUE**.

**Already beaten the Elite Four rematch in FireRed?** Beat it once more here. FireRed doesn't record that win, so Professor Oak won't call for you until you do.

Don't go back to FireRed with a save you have played here.

<!-- TODO (#102, #106): tested with saves made by FireRed 1.0 in our own emulator tool, not yet with a long-played save or in mGBA and Delta. -->

## Back up your save

There are two kinds of save. They are not the same:

- An **in-game save** is made with **START → SAVE** inside the game. **Use this one.** It is a small `.sav` file.
- A **save state** is a snapshot made by the emulator. It can break when the game is updated. Don't rely on it.

To make a backup, save inside the game first. Then:

- **mGBA:** close the game. Unless you changed the save folder in the settings, the `.sav` file is next to your game and has the same name. Copy it somewhere safe. To restore it, put it back under that name.
- **Delta:** press and hold the game, then choose **Manage Save File → Export Save File**. To restore it, choose **Import Save File** in the same menu.

## Update to a new version

1. Read **Updating your save** in the new release's notes.
2. In the game, go into a Pokémon Center and save there (**START → SAVE**). A new version may have changed the map you were standing on.
3. Back up your `.sav` file, as above.
4. Apply the new patch to your **original FireRed ROM**, not to the game you already patched.
5. Give the new game your save. In mGBA, keep the `.sav` next to it with the same name. In Delta, use **Import Save File**.
6. Choose **CONTINUE**, not a save state.

Something wrong? Go back to the older game and your backup, and [tell us](../../../../issues/new/choose).
