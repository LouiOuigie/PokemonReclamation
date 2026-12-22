"""The Reclamation with a PC too full for the Stolen Party (issue 113).

Run: tools/reclamation.py rebuild-all reclamation --no-release, then
  tools/reclamation.py py tools/tests/check_full_pc.py [ROM]
Before the battle the 420 PC places are filled with copies of the first stored POKeMON, but for some.
6 free: all six come back. 5 free: one waits, a line says so, and he comes when the PC is next opened
with a place free. 0 free: all six wait, and come the same way. The BOX names, which follow the boxes in
memory, stay as they were. Before the fix the game froze for good in both cases that lack room. The cases run side by side.
"""
import subprocess
import sys
from reclamation import ROOT, debug_rom, decode_text, defines, emu_run_line, open_target

CONST = defines('include/constants/vars.h')
MON, PLACES, NAMES = 80, 420, 14 * 9
ROM = sys.argv[1] if len(sys.argv) > 1 else debug_rom('reclamation')


def play(free: int) -> list[tuple[str, bool, object]]:
    out: list[tuple[str, bool, object]] = []
    emu, _ = open_target(ROM)
    with emu:
        def run(*lines: str) -> None:
            for line in lines:
                emu_run_line(emu, line, f'full-pc-{free}')

        def boxes() -> int:
            return emu.r32('gPokemonStoragePtr') + 4          # after currentBox

        def stored() -> int:
            """Places with a POKeMON in them (its flags byte has hasSpecies, bit 1)."""
            b = emu.read(boxes(), MON * PLACES)
            return sum(b[MON * i + 19] >> 1 & 1 for i in range(PLACES))

        def waiting() -> int:
            b = emu.read(emu.r32('gSaveBlock2Ptr') + 0xB20, MON * 6)
            return sum(b[MON * i + 19] >> 1 & 1 for i in range(6))

        run('boot', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE')
        mon = emu.read(boxes(), MON)
        assert mon[19] >> 1 & 1, 'nothing in the first place'
        base = boxes()
        for place in range(PLACES):
            word = mon if place < PLACES - free else bytes(MON)
            for i in range(0, MON, 4):
                emu.raw(f'w32 {base + MON * place + i:#x} {int.from_bytes(word[i:i + 4], "little"):#x}')
        assert stored() == PLACES - free, stored()
        names = emu.read(boxes() + MON * PLACES, NAMES)
        run('walk up 2', 'frames 150', 'mash B 12 40', 'wait battle-menu 3000', 'win 30000')
        texts = set()
        for _ in range(400):
            texts.add(' '.join(decode_text(emu.read(emu.addr('gStringVar4'), 300)).split()))
            if emu.var(CONST['VAR_RECLAMATION_SCENE']) >= 3 and emu.in_overworld() and not emu.r8('sLockFieldControls'):
                break
            run('press B 4 30')
        late = 6 - free if free < 6 else 0
        out.append((f'{free} free: {6 - late} come back, {late} wait', (stored(), waiting()) == (PLACES - free + 6 - late, late), (stored(), waiting())))
        out.append((f'{free} free: the BOX names are untouched', emu.read(boxes() + MON * PLACES, NAMES) == names, 'overwritten'))
        said = any('too full' in t for t in texts)
        out.append((f'{free} free: the scene {"says so" if late else "says nothing of it"}', said == bool(late), said))
        if late:
            for place in range(late):                          # room is made (as if released)
                for i in range(0, MON, 4):
                    emu.raw(f'w32 {boxes() + MON * place + i:#x} 0')
            run('warp IndigoPlateau_PokemonCenter_1F 17 10', 'frames 60', 'press UP 4 20', 'press A 4 90')
            for _ in range(12):                                # boot the PC, SOMEONE'S PC, the storage menu
                if not waiting():
                    break
                run('press A 4 90')
            out.append((f'{free} free: with room made, opening the PC brings the {late}', (stored(), waiting()) == (PLACES, 0), (stored(), waiting())))
    return out


if len(sys.argv) > 2:                                         # one case, in its own process
    results = play(int(sys.argv[2]))
    for what, ok, seen in results:
        print('ok    ' if ok else 'FAILED', what, '' if ok else seen)
    raise SystemExit(not all(ok for _, ok, _ in results))
cases = [subprocess.Popen(['uv', 'run', '--quiet', 'tools/reclamation.py', 'py', 'tools/tests/check_full_pc.py', ROM, str(free)], cwd=ROOT) for free in (6, 5, 0)]
raise SystemExit(any([c.wait() for c in cases]))
