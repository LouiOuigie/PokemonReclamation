"""PROF. OAK's own thinking (src/oak_ai.c), tried in set positions in the emulator.

Run: tools/tbd.py build-playtest oak, then
  tools/tbd.py py tools/tests/check_oak_ai.py
His memory holds the moves a POKeMON has used and no others. His replacement for a fainted POKeMON avoids the moves he
has seen, does not know the ones he has not, and stays the same when what he cannot see is changed (the player's real
stats, the rest of the party). Whole battles: tools/oak_trials.py.
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import oak_teams
from oak_trials import M, OakBot, SPECIES_NAME
from tbd import decode_text, emu_run_line, in_battle

BLASTOISE, DRAGONITE, MAGNETON, METAGROSS, SNORLAX, MEW = range(6)
NAMES = 'BLASTOISE DRAGONITE MAGNETON METAGROSS SNORLAX MEW'.split()
oak_teams.TEAMS['quagsire'] = """
    QUAGSIRE   Soft Sand      Earthquake, Ice Beam, Surf, Toxic
    SKARMORY   Leftovers      Drill Peck, Steel Wing, Toxic, Rock Slide"""
oak_teams.TEAMS['heracross'] = """
    HERACROSS  Silver Powder  Brick Break, Megahorn, Earthquake, Facade
    STARMIE    Lum Berry      Surf, Thunderbolt, Ice Beam, Psychic"""
oak_teams.TEAMS['heracross alone'] = """
    HERACROSS  Silver Powder  Brick Break, Megahorn, Earthquake, Facade"""
bad = 0


def check(what: str, ok: bool, seen: object = '') -> None:
    global bad
    bad += not ok
    print('ok    ' if ok else 'FAILED', what, '' if ok else seen, flush=True)


class Position(OakBot):
    """A battle in which each of the player's attacks knocks out (a cheat), to see whom OAK sends next."""

    def __init__(self, team: str, stats: int | None = None) -> None:
        super().__init__(team, 1)
        self.asked = False
        e = self.emu
        for line in ('boot', 'setflag FLAG_RECEIVED_RAINBOW_WING', 'setflag FLAG_CHEAT_ONE_HIT_KO', 'setflag FLAG_CHEAT_NO_DAMAGE', 'press UP'):
            emu_run_line(e, line)
        self.give_team()
        e.raw(f'w8 {e.addr("gPlayerPartyCount")} {len(oak_teams.team(team))}')
        for _ in range(100):
            if in_battle(e):
                break
            self.press('A', 30)
        self.menu()
        if stats is not None:                                 # what he cannot see: the real attack, defense, ... of the one in battle
            for i in range(5):
                e.raw(f'w16 {e.addr("gBattleMons") + 2 + 2 * i} {stats}')

    def menu(self) -> None:
        emu_run_line(self.emu, 'wait battle-menu 9000')
        self.emu.raw('frames 30')

    def knock_out_with(self, move: str) -> int:
        """Use the move; the slot of the POKeMON OAK sends next. No "Will you switch?" may come in between."""
        e = self.emu
        before = e.r16(e.addr('gBattlerPartyIndexes') + 2)
        self.use_move(self.fighter(0)['moves'].index(M[move]))
        for _ in range(600):
            if e.r32('gBattlerControllerFuncs') in self.f_action:
                break
            self.asked |= 'change' in decode_text(e.read('gDisplayedStringBattle', 120))
            self.press('B', 10)
        e.raw('frames 30')
        slot = e.r16(e.addr('gBattlerPartyIndexes') + 2)
        if slot == before:
            raise SystemExit(f'{move}: OAK sent nobody')
        return slot

    def shown(self) -> list[list[int]]:
        raw = struct.unpack('<24H', self.emu.read('sShownMoves', 48))
        return [[m for m in raw[i * 4:i * 4 + 4] if m] for i in range(6)]


p = Position('quagsire')
check('he has seen nothing at the start', p.shown() == [[]] * 6, p.shown())
first = p.knock_out_with('EARTHQUAKE')
check('he remembers EARTHQUAKE, and only that', p.shown() == [[M['EARTHQUAKE']]] + [[]] * 5, p.shown())
check('after EARTHQUAKE: DRAGONITE, though QUAGSIRE has an ICE BEAM he has not seen', first == DRAGONITE, NAMES[first])
second = p.knock_out_with('ICE_BEAM')
check('he remembers both, in the order shown', p.shown()[0] == [M['EARTHQUAKE'], M['ICE_BEAM']], p.shown())
check('after ICE BEAM too: SNORLAX, the one EARTHQUAKE does not hurt much', second == SNORLAX, NAMES[second])
p.emu.close()

for stats in (1, 999):
    p = Position('quagsire', stats)
    check(f"the same with QUAGSIRE's real stats set to {stats}", (p.knock_out_with('EARTHQUAKE'), p.knock_out_with('ICE_BEAM')) == (first, second))
    p.emu.close()

p = Position('heracross')
fighting = p.knock_out_with('BRICK_BREAK')
check('after BRICK BREAK: not SNORLAX or MAGNETON', fighting in (DRAGONITE, METAGROSS), NAMES[fighting])
check("he has seen none of the second POKeMON's moves", p.shown()[1] == [], p.shown())
p.emu.close()
p = Position('heracross alone')
check('the same whoever waits in the party', p.knock_out_with('BRICK_BREAK') == fighting)
order = [fighting]
while len(order) < 5:
    order.append(p.knock_out_with('BRICK_BREAK'))
check('MEW is not offered while another can battle (he revives two)', MEW not in order, [NAMES[i] for i in order])
check('the game never asked "Will you switch?"', not p.asked)
p.emu.close()
raise SystemExit(bool(bad))
