"""PROF. OAK's own thinking (src/oak_ai.c), tried in set positions in the emulator.

Run: tools/reclamation.py build-playtest oak, then
  tools/reclamation.py py tools/tests/check_oak_ai.py
His memory holds the moves a POKeMON has used and no others. He leaves a matchup he has seen to be lost, and not
straight back. His moves: no status on a target that has one or cannot get it, PROTECT, ROAR, REST when they help. His replacement for a fainted POKeMON avoids the moves he
has seen, does not know the ones he has not, and stays the same when what he cannot see is changed (the player's real
stats, the rest of the party). Whole battles: tools/oak_trials.py.
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import oak_teams
from oak_trials import M, MOVE_NAME, OakBot, SPECIES_NAME
from reclamation import decode_text, emu_run_line, in_battle

BLASTOISE, DRAGONITE, MAGNETON, METAGROSS, SNORLAX, MEW = range(6)
NAMES = 'BLASTOISE DRAGONITE MAGNETON METAGROSS SNORLAX MEW'.split()
oak_teams.TEAMS['quagsire'] = """
    QUAGSIRE   Soft Sand      Earthquake, Ice Beam, Surf, Toxic
    STARMIE    Lum Berry      Surf, Thunderbolt, Ice Beam, Psychic"""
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

    def switch_to(self, species: str, stats: int) -> None:
        """Bring in another of the player's POKeMON (the turn passes), with these real stats."""
        e = self.emu
        e.raw(f'w8 {e.addr("gActionSelectionCursor")} 2')
        self.press('A')
        self.pick_in_party_menu(next(m['personality'] for m in self.members('gPlayerParty') if SPECIES_NAME[m['species']] == species))
        self.menu()
        for i in range(5):
            e.raw(f'w16 {e.addr("gBattleMons") + 2 + 2 * i} {stats}')

    def use(self, move: str) -> int:
        """Use the move and wait for the next turn; the slot of OAK's POKeMON then."""
        self.use_move(self.fighter(0)['moves'].index(M[move]))
        for _ in range(600):
            if self.emu.r32('gBattlerControllerFuncs') in self.f_action:
                break
            self.press('B', 10)
        self.emu.raw('frames 30')
        return self.emu.r16(self.emu.addr('gBattlerPartyIndexes') + 2)

    def leaving(self) -> bool:
        """With the player's menu open: has OAK chosen to switch this turn? (His choice is final by then.)"""
        return self.emu.r8(self.emu.addr('gChosenActionByBattler') + 1) == 2

    def bring(self, slot: int) -> None:
        """Make OAK's POKeMON in battle the one in this slot: the others (but MEW) faint, and his first is knocked out."""
        e = self.emu
        for other in set(range(5)) - {slot, BLASTOISE}:
            e.raw(f'w16 {e.addr("gEnemyParty") + other * 100 + 86} 0')
        came = self.knock_out_with('EARTHQUAKE')
        assert came == slot, NAMES[came]
        emu_run_line(e, 'clearflag FLAG_CHEAT_ONE_HIT_KO')

    def choice(self) -> str:
        """With the player's menu open: the move OAK has chosen for this turn, or 'switch'."""
        e = self.emu
        return MOVE_NAME[e.r16(e.addr('gChosenMoveByBattler') + 2)] if e.r8(e.addr('gChosenActionByBattler') + 1) == 0 else 'switch'

    def after_turns(self, n: int) -> list[str]:
        """Pass n turns (the player uses TOXIC, which changes little); what OAK chose for each turn after."""
        out = []
        for _ in range(n):
            self.use('TOXIC')
            out.append(self.choice())
        return out

    def poke(self, battler: int, offset: int, value: int, size: int = 8) -> None:
        self.emu.raw(f'w{size} {self.emu.addr("gBattleMons") + battler * 0x58 + offset} {value}')

    def read(self) -> dict:
        """What he has read in the player so far (sRead in src/oak_ai.c)."""
        raw = self.emu.read('sRead', 13)
        return dict(zip(('carried', 'dodged', 'fled', 'stood', 'stall'), raw[7:12]))

    def his_hp(self, slot: int, hp: int | None = None) -> None:
        """Set the HP of one of OAK's POKeMON waiting in its BALL (None: all of it)."""
        at = self.emu.addr('gEnemyParty') + slot * 100
        self.emu.raw(f'w16 {at + 86} {self.emu.r16(at + 88) if hp is None else hp}')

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
check('after ICE BEAM too: not MAGNETON, which EARTHQUAKE flattens', second in (METAGROSS, SNORLAX), NAMES[second])
p.emu.close()

for stats in (1, 999):
    p = Position('quagsire', stats)
    check(f"the same with QUAGSIRE's real stats set to {stats}", (p.knock_out_with('EARTHQUAKE'), p.knock_out_with('ICE_BEAM')) == (first, second))
    p.emu.close()

# switching: DRAGONITE in front of a STARMIE whose real attacks are too weak to hurt (he cannot know); SNORLAX waits,
# healthy, and two that could not take a hit
for stats in (1, 5):
    p = Position('quagsire')
    check('DRAGONITE comes in', p.knock_out_with('EARTHQUAKE') == DRAGONITE)
    emu_run_line(p.emu, 'clearflag FLAG_CHEAT_ONE_HIT_KO')
    for weak in (MAGNETON, METAGROSS):                    # 1 HP left: no hit to take on the way in
        p.emu.raw(f'w16 {p.emu.addr("gEnemyParty") + weak * 100 + 86} 1')
    p.switch_to('STARMIE', stats)
    check(f'DRAGONITE stays while STARMIE has shown nothing (real stats {stats})', not p.leaving())
    check('and stays in for the ICE BEAM', p.use('ICE_BEAM') == DRAGONITE)
    check('having seen ICE BEAM, he calls DRAGONITE back', p.leaving())
    after = p.use('ICE_BEAM')
    check('for SNORLAX', after == SNORLAX, NAMES[after])
    check('and does not switch straight back', not p.leaving() and p.use('ICE_BEAM') == SNORLAX and not p.leaving())
    p.emu.close()

# moves. QUAGSIRE (Water and Ground) with real stats of 1, so that nothing it does matters
p = Position('quagsire', 1)
emu_run_line(p.emu, 'clearflag FLAG_CHEAT_ONE_HIT_KO')
p.poke(0, 0x4C, 0x08, 32)                                    # poisoned already
seen = p.after_turns(6)
check('BLASTOISE: no TOXIC on a poisoned target', 'TOXIC' not in seen, seen)
check('and no PROTECT twice running', all(a != 'PROTECT' or b != 'PROTECT' for a, b in zip(seen, seen[1:])), seen)
p.emu.close()

p = Position('quagsire', 1)
p.bring(MAGNETON)
check('MAGNETON against a healthy Ground type: TOXIC, not THUNDER WAVE or THUNDERBOLT', p.choice() == 'TOXIC', p.choice())
seen = p.after_turns(3)
check('and once it is poisoned, neither status move again', 'TOXIC' not in seen and 'THUNDER_WAVE' not in seen, seen)
p.emu.close()

p = Position('quagsire', 1)
p.bring(DRAGONITE)
before = p.after_turns(1)
p.poke(0, 0x18 + 1, 6 + 3)                                   # three stages of attack
after = p.after_turns(1)
check('DRAGONITE: ROAR once the player has raised its attack, not before', 'ROAR' not in before and after == ['ROAR'], (before, after))
p.emu.close()

p = Position('quagsire', 1)
p.bring(SNORLAX)
before = p.after_turns(1)
p.poke(1, 0x28, p.fighter(1)['max_hp'] * 3 // 10, 16)
after = p.after_turns(1)
check('SNORLAX: REST at 30% of its HP, not at full', 'REST' not in before and after == ['REST'], (before, after))
asleep = p.after_turns(1)
check('and SLEEP TALK while asleep', asleep == ['SLEEP_TALK'], asleep)
p.emu.close()

oak_teams.TEAMS['immune'] = """
    SNORLAX    Leftovers      Body Slam, Earthquake, Curse, Rest"""
p = Position('immune')                                       # this SNORLAX has IMMUNITY; its species may have THICK FAT
emu_run_line(p.emu, 'clearflag FLAG_CHEAT_ONE_HIT_KO')
seen = [p.choice()]
for _ in range(5):
    p.use('CURSE')
    seen.append(p.choice())
check('BLASTOISE: TOXIC on a SNORLAX twice at most when nothing comes of it', 1 <= seen.count('TOXIC') <= 2, seen)
p.emu.close()

# stage 6. Reading the player: DRAGONITE faces a LAPRAS that has shown ICE BEAM. SNORLAX is the only one who can come
# in for it (the others have 1 HP).
oak_teams.TEAMS['lapras'] = """
    QUAGSIRE   Soft Sand      Earthquake, Ice Beam, Surf, Toxic
    LAPRAS     Mystic Water   Surf, Thunderbolt, Ice Beam, Body Slam"""


def dragonite_feared() -> Position:
    p = Position('lapras')
    check('DRAGONITE comes in', p.knock_out_with('EARTHQUAKE') == DRAGONITE)
    emu_run_line(p.emu, 'clearflag FLAG_CHEAT_ONE_HIT_KO')
    for weak in (MAGNETON, METAGROSS, SNORLAX):
        p.his_hp(weak, 1)
    p.switch_to('LAPRAS', 1)                                  # its real stats: 1, so that DRAGONITE lives through all of it
    return p


p = dragonite_feared()
p.his_hp(SNORLAX)
p.use('ICE_BEAM')
check('he has seen ICE BEAM and does not know the player: DRAGONITE leaves for SNORLAX', p.leaving())
p.emu.close()

p = dragonite_feared()
p.use('ICE_BEAM')
for _ in range(3):                                            # the move of a player who expects him to leave
    p.use('SURF')
check('three times the ICE BEAM he feared did not come: he has counted them', p.read()['dodged'] == 3 and p.read()['carried'] <= 1, p.read())
for _ in range(6):
    p.use('SURF')
p.his_hp(SNORLAX)
p.use('SURF')
check('after ten such turns he keeps DRAGONITE in, though SNORLAX is ready', not p.leaving(), p.read())
p.use('ICE_BEAM')
check('the ICE BEAM comes after all: counted too', p.read()['carried'] >= 1, p.read())
p.emu.close()

# the player calls back whatever METAGROSS is about to knock out, four times: he uses the next such turn for AGILITY
p = Position('quagsire', 1)
p.bring(METAGROSS)
p.poke(0, 0x28, p.fighter(0)['max_hp'] // 10, 16)
p.emu.raw(f'w16 {p.emu.addr("gPlayerParty") + 100 + 86} 20')
p.use('TOXIC')
seen = [p.choice()]
for i in range(6):
    p.switch_to('QUAGSIRE' if i % 2 else 'STARMIE', 1)
    seen.append(p.choice())
check('METAGROSS: an attack on a POKeMON about to fall, while he does not know the player', seen[0] in ('METEOR_MASH', 'EARTHQUAKE', 'SHADOW_BALL'), seen)
check('it is called back every time: one of the next such turns he uses for AGILITY, and only one',
      p.read()['fled'] == 6 and seen.count('AGILITY') == 1 and 'AGILITY' not in seen[:2], (p.read(), seen))
p.emu.close()

# nothing he does brings the HP bar down (the cheat that keeps the player's POKeMON whole): he tries another
oak_teams.TEAMS['starmie'] = """
    STARMIE    Leftovers      Surf, Thunderbolt, Ice Beam, Recover"""
p = Position('starmie', 1)
emu_run_line(p.emu, 'clearflag FLAG_CHEAT_ONE_HIT_KO')
seen = [p.leaving()]
for _ in range(7):
    p.use('RECOVER')
    seen.append(p.leaving())
check('BLASTOISE getting nowhere against a STARMIE: he stays three turns, then brings another', not any(seen[:3]) and any(seen[3:]), seen)
p.emu.close()

# two attacks worth about the same: he uses both, the better one more
p = Position('quagsire', 1)
p.bring(DRAGONITE)
seen = [p.choice()]
for _ in range(19):
    p.use('SURF')
    seen.append(p.choice())
check('DRAGONITE against QUAGSIRE: DRAGON CLAW mostly, EARTHQUAKE now and then, nothing else',
      set(seen) == {'DRAGON_CLAW', 'EARTHQUAKE'} and seen.count('DRAGON_CLAW') > seen.count('EARTHQUAKE'), seen)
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
check('MEW comes when nobody else can battle, and not before', MEW not in order[:4] and order[4] == MEW, [NAMES[i] for i in order])
check('the game never asked "Will you switch?"', not p.asked)
p.emu.close()
raise SystemExit(bool(bad))
