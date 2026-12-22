"""Play PROF. OAK's last battle many times against simulated players (docs/oak-battle-plan.md).

    tools/reclamation.py build-playtest oak, then:
    tools/reclamation.py py tools/oak_trials.py [--teams offense,status] [--runs 40] [--json FILE]
    tools/reclamation.py py tools/oak_trials.py --teams setup --log 3        one battle, every decision explained

Each run boots the playtest ROM in its own emulator, puts one of the seven teams of oak_teams.py in the party and
plays with one policy. Neither side has items: the BAG stays shut in this battle and OAK carries none (the project
owner, 2026-12-20). The policy gives every option (4 moves, 5 switches) a number in the same unit, the
share of a full HP bar: what it does to the foe, minus what the foe does meanwhile, plus how the two then stand for
the turn after. It takes the best. So it attacks, switches, heals, sets up and spreads status when each is worth most,
and takes a "Will you switch?" offer when that helps (OAK's battle has none since 2026-12-20).

What it knows: OAK's moves and stats, as a player who has fought him before does, but never what he chose this turn.
What it lacks: plans longer than two turns and guesses about OAK's switches. A thoughtful person does better.
With --reader it does guess: where OAK left a matchup before, it expects him to leave again for the same POKeMON and
plays against that one. That is the player a predictable OAK loses to.

The numbers about OAK: `doomed` counts his turns with a POKeMON above half HP that the player's best attack (an average
roll) knocks out, while one that would survive two such hits waits in his party; `left` is how many of those he
switched out of. `best sent` counts the replacements for a fainted POKeMON that stood as well against the player's as
any he had (within .05), and `short by` is how far the others fell short on average.
"""
import argparse, collections, json, os, statistics, struct
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations

import reclamation_trials
from oak_teams import SPECIES, TEAMS, legal, team
from reclamation_trials import FULL_RESTORE, HYPER_POTION, MON_SIZE, REVIVE, Bot
from reclamation import EmuError, decode_text, defines, emu_run_line, in_battle, offsetof

reclamation_trials.ROM = 'playtest'                    # --rom plays another build
USE_ITEM, SWITCH, MEW = 1, 2, 5
ITEM_NAMES = {19: 'FULL RESTORE', 24: 'REVIVE'}
MAX_TURNS = 300
M = {k[5:]: v for k, v in defines('include/constants/moves.h').items() if k.startswith('MOVE_')}
MOVE_NAME = {v: k for k, v in M.items()}
SPECIES_NAME = {v: k[8:] for k, v in defines('include/constants/species.h').items() if k.startswith('SPECIES_')}
T = {k[5:]: v for k, v in defines('include/constants/pokemon.h').items() if k.startswith('TYPE_')}
THICK_FAT, MAGNET_PULL = 47, 42
SLEEP, TOXIC, BURN, PARALYSIS = 0x07, 0x88, 0x10, 0x40
# the move -> what it causes, its accuracy, the types it does nothing to (as in this game: Electric types can be paralysed)
STATUS = {M['TOXIC']: (TOXIC, .85, ('POISON', 'STEEL')), M['THUNDER_WAVE']: (PARALYSIS, 1, ('GROUND',)),
          M['WILL_O_WISP']: (BURN, .75, ('FIRE',)), M['SPORE']: (SLEEP, 1, ()), M['SLEEP_POWDER']: (SLEEP, .75, ()),
          M['HYPNOSIS']: (SLEEP, .6, ())}
# the move -> the stages it gives: attack, defense, speed, sp. attack, sp. defense
SETUP = {M['CURSE']: (1, 1, -1, 0, 0), M['DRAGON_DANCE']: (1, 0, 1, 0, 0), M['SWORDS_DANCE']: (2, 0, 0, 0, 0), M['CALM_MIND']: (0, 0, 0, 1, 1)}
RECOVERY = {M['SOFT_BOILED'], M['MILK_DRINK'], M['RECOVER'], M['MOONLIGHT']}
BOOSTS = {'TWISTED_SPOON': 'PSYCHIC', 'MYSTIC_WATER': 'WATER', 'BLACK_GLASSES': 'DARK', 'CHARCOAL': 'FIRE', 'SILVER_POWDER': 'BUG',
          'SILK_SCARF': 'NORMAL', 'DRAGON_FANG': 'DRAGON', 'SPELL_TAG': 'GHOST', 'MIRACLE_SEED': 'GRASS', 'SHARP_BEAK': 'FLYING',
          'SOFT_SAND': 'GROUND', 'MAGNET': 'ELECTRIC', 'POISON_BARB': 'POISON', 'HARD_STONE': 'ROCK', 'NEVER_MELT_ICE': 'ICE',
          'BLACK_BELT': 'FIGHTING', 'METAL_COAT': 'STEEL'}
ITEM_BOOST = {v: T[BOOSTS[k[5:]]] for k, v in defines('include/constants/items.h').items() if k[5:] in BOOSTS}
STATS = ('atk', 'def', 'speed', 'spa', 'spd')
IV, EV = 20, 85
NEUTRAL = (0,) * 5


def staged(value: float, stage: int) -> float:
    return value * (2 + stage) / 2 if stage >= 0 else value * 2 / (2 - stage)


class OakBot(Bot):
    off = offsetof('struct BattleStruct', ['chosenItem', 'monToSwitchIntoId'])

    def __init__(self, team_name: str, seed: int, items: bool = False, log: bool = False, level: int = 95, reader: bool = False) -> None:
        super().__init__(seed, items, log)
        self.reader = reader
        self.habit: dict[tuple[int, int], int] = {}     # (his POKeMON, mine) -> the one he switched to the last time
        self.prev: tuple[int, int, int] | None = None
        self.team_name, self.level = team_name, level
        self.did: list[int] = []
        self.used: list[str] = []
        self.mine: collections.Counter = collections.Counter()
        self.doomed = self.left = self.wasted = self.statused = self.sent = self.sent_best = 0
        self.regret = 0.0
        self.facing: tuple[int, int] | None = None
        self.early = False
        self.next_foe: int | None = None        # the one he is about to send, when the game says so
        self.last_switch = -9
        self.moves: dict[int, tuple[int, int, int]] = {}

    def move(self, m: int) -> tuple[int, int, int]:
        if m not in self.moves:                               # the ROM's table: ask the emulator once
            self.moves[m] = super().move(m)
        return self.moves[m]

    # --- the team
    def give_team(self) -> None:
        e = self.emu
        old = e.read('gPlayerParty', 100)                     # the owner's id and name: the new ones must obey
        for slot, (species, item, moves) in enumerate(team(self.team_name)):
            sid = SPECIES[species]
            info = e.read(e.addr('gSpeciesInfo') + sid * 28, 28)
            pid = 50 * (1000 * self.seed + slot)              # nature 0, HARDY, changes nothing; even: the first ability
            exp = e.r32(e.addr('gExperienceTables') + info[19] * 101 * 4 + self.level * 4)
            pps = [e.r8(e.addr('gBattleMoves') + m * 12 + 4) for m in moves]
            parts = {'G': struct.pack('<HHIBBH', sid, item, exp, 0, 255, 0), 'A': struct.pack('<4H4B', *moves, *pps),
                     'E': bytes([EV] * 6 + [0] * 6), 'M': struct.pack('<BBHII', 0, 0, 0, sum(IV << 5 * i for i in range(6)), 0)}
            order = [p for p in permutations('GAEM')][pid % 24]
            plain = b''.join(parts[p] for p in order)
            key = pid ^ struct.unpack('<I', old[4:8])[0]
            secure = b''.join(struct.pack('<I', w ^ key) for w in struct.unpack('<12I', plain))
            base = [(2 * info[i] + IV + EV // 4) * self.level // 100 for i in range(6)]
            hp, stats = base[0] + self.level + 10, [b + 5 for b in base[1:]]
            nick = bytes(0xBB + ord(c) - 65 if c.isalpha() else 0xA1 + int(c) for c in species[:10]).ljust(10, b'\xFF')
            mon = (struct.pack('<I', pid) + old[4:8] + nick + bytes([2, 2]) + old[20:27] + b'\0'
                   + struct.pack('<HH', sum(struct.unpack('<24H', plain)) & 0xFFFF, 0) + secure
                   + struct.pack('<IBBHH5H', 0, self.level, 0xFF, hp, hp, *stats))
            assert len(mon) == 100
            for i, w in enumerate(struct.unpack('<25I', mon)):
                e.raw(f'w32 {e.addr("gPlayerParty") + slot * 100 + i * 4} {w}')
        e.raw(f'w8 {e.addr("gPlayerPartyCount")} 6')

    # --- what stands in the battle
    def fighter(self, i: int) -> dict:
        b = self.emu.read(self.emu.addr('gBattleMons') + i * MON_SIZE, MON_SIZE)
        out = self.battler(i)
        out.update(stages=tuple(x - 6 for x in b[0x19:0x1E]), status=struct.unpack('<I', b[0x4C:0x50])[0],
                   item=struct.unpack('<H', b[0x2E:0x30])[0], side=self.emu.r16(self.emu.addr('gSideStatuses') + 2 * i),
                   personality=struct.unpack('<I', b[0x48:0x4C])[0])
        return self.badged(out) if i == 0 else out

    @staticmethod
    def badged(m: dict) -> dict:
        """The BADGES raise every stat but HP by a tenth in the player's battles (CalculateBaseDamage, GetWhoStrikesFirst)."""
        return {**m, **{k: m[k] * 1.1 for k in STATS}}

    def members(self, which: str) -> list[dict]:
        """A party as it stands in memory, as fighters with nothing raised or lowered."""
        e, out = self.emu, []
        side = e.r16(e.addr('gSideStatuses') + 2 * (which == 'gEnemyParty'))
        for i, m in enumerate(e.party(which, 6)):
            b = e.read(e.addr(which) + i * 100 + 80, 20)
            info = e.read(e.addr('gSpeciesInfo') + m['species'] * 28, 28)
            m = {**m, **dict(zip(STATS, struct.unpack('<5H', b[10:20]))), 'types': (info[6], info[7]), 'ability': info[22],
                        'pp': m['pp'] + [0] * (4 - len(m['pp'])), 'stages': NEUTRAL, 'status': struct.unpack('<I', b[:4])[0], 'side': side, 'slot': i}
            out.append(self.badged(m) if which == 'gPlayerParty' else m)
        return out

    # --- judging, all in shares of a full HP bar
    def hit(self, a: dict, d: dict, m: int) -> tuple[float, float]:
        """(expected, when it hits) damage of a's move m on d, with stages, burn, held items, screens and THICK FAT."""
        power, typ, _ = self.move(m)
        raised = {**a, 'atk': staged(a['atk'], a['stages'][0]) / (2 if a['status'] & BURN else 1), 'spa': staged(a['spa'], a['stages'][3])}
        lowered = {**d, 'def': staged(d['def'], d['stages'][1]), 'spd': staged(d['spd'], d['stages'][4])}
        expected, full = self.damage(raised, lowered, m)
        if ITEM_BOOST.get(a['item']) == typ:
            expected, full = expected * 1.1, full * 1.1
        if d['side'] & (1 if typ < 9 else 2):
            expected, full = expected / 2, full / 2
        if d['ability'] == THICK_FAT and typ in (T['FIRE'], T['ICE']):
            expected, full = expected / 2, full / 2
        return expected, full

    def strongest(self, a: dict, d: dict) -> tuple[int | None, float]:
        """a's best attack on d: its place in the list, and the share of d's full HP it takes (no more than d has)."""
        best: tuple[int | None, float] = (None, 0.0)
        for i, m in enumerate(a['moves']):
            if m and a['pp'][i]:
                expected, full = self.hit(a, d, m)
                share = min(expected, d['hp'] * expected / full if full else 0) / d['max_hp']
                if share > best[1]:
                    best = (i, share)
        idle = .35 if a['status'] & SLEEP else .75 if a['status'] & PARALYSIS else 1
        return best[0], best[1] * idle

    def speed(self, a: dict) -> float:
        return staged(a['speed'], a['stages'][2]) / (4 if a['status'] & PARALYSIS else 1)

    def stand(self, a: dict, d: dict) -> float:
        """How a and d stand for one more turn: what a does, minus what d does; the faster one's knockout comes first."""
        _, mine = self.strongest(a, d)
        _, theirs = self.strongest(d, a)
        my_hp, his_hp = a['hp'] / a['max_hp'], d['hp'] / d['max_hp']
        kills, dies = mine >= .95 * his_hp, theirs >= .95 * my_hp
        if kills and (not dies or self.speed(a) > self.speed(d)):
            return mine + .5
        if dies:
            return (mine if self.speed(a) > self.speed(d) else 0) - theirs - .5
        return mine - theirs

    def options(self, me: dict, foe: dict, bench: list[dict]) -> list[tuple[float, str, object]]:
        """[(value, kind, what)], best first."""
        _, threat = self.strongest(foe, me)
        my_hp, his_hp = me['hp'] / me['max_hp'], foe['hp'] / foe['max_hp']
        first = self.speed(me) > self.speed(foe)
        dies = threat >= .95 * my_hp
        after = max((self.stand(b, foe) for b in bench), default=-1)         # how the turn after looks if this one falls
        idle = .35 if me['status'] & SLEEP else .75 if me['status'] & PARALYSIS else 1
        out: list[tuple[float, str, object]] = []

        def turn(gain: float, then: dict, foe_then: dict) -> float:
            """A turn spent on something: its gain if it comes before the knockout, the foe's hit, the turn after."""
            if dies:
                return (gain if first else 0) - threat - .5 + .5 * after
            return gain - threat + self.stand({**then, 'hp': max(1, then['hp'] - threat * me['max_hp'])}, foe_then)

        for i, m in enumerate(me['moves']):
            if not m or not me['pp'][i]:
                continue
            expected, full = self.hit(me, foe, m)
            share = min(expected, foe['hp'] * expected / full if full else 0) / foe['max_hp'] * idle
            if share:
                if full * .93 >= foe['hp']:                                  # it falls: no hit back if I am first
                    sure = expected / full * idle
                    value = share + .5 * sure - (threat + .5 * dies) * (1 - sure if first else 1)
                else:
                    value = turn(share, me, {**foe, 'hp': max(1, foe['hp'] - share * foe['max_hp'])})
                out.append((value + .1 * share, 'move', i))                  # between two that take as many turns, the harder
            elif m in STATUS and not foe['status']:
                what, chance, immune = STATUS[m]
                if any(T[t] in foe['types'] for t in immune):
                    continue
                _, mine = self.strongest(me, foe)
                worth = {TOXIC: .45 * his_hp if mine < .4 else .1, PARALYSIS: .2, BURN: .2, SLEEP: .3}[what]
                out.append((turn(worth * chance * idle, me, {**foe, 'status': what} if chance > .7 else foe), 'move', i))
            elif m in SETUP and max(me['stages'][0], me['stages'][3]) < 4:
                then = {**me, 'stages': tuple(min(6, s + x) for s, x in zip(me['stages'], SETUP[m]))}
                out.append((turn(.15 * idle, then, foe) + .5 * (self.strongest(then, foe)[1] - self.strongest(me, foe)[1]), 'move', i))
            elif m in RECOVERY or m == M['REST']:
                healed = min(1 - my_hp, 1 if m == M['REST'] else .5)
                cost = threat if m == M['REST'] else 0                       # asleep for two more turns
                out.append((turn(0, {**me, 'hp': me['hp'] + healed * me['max_hp']}, foe) + .6 * healed * idle - cost, 'move', i))
        if not (foe['ability'] == MAGNET_PULL and T['STEEL'] in me['types']):
            hit_by = [m for i, m in enumerate(foe['moves']) if m and foe['pp'][i]]
            aimed = max(hit_by, key=lambda m: self.hit(foe, me, m)[0], default=None)
            for b in bench:                                                  # he aims at the one in front of him
                taken = (.6 * self.hit(foe, b, aimed)[0] / b['max_hp'] if aimed else 0) + .4 * self.strongest(foe, b)[1]
                hp = b['hp'] / b['max_hp'] - taken
                value = -taken + (self.stand({**b, 'hp': hp * b['max_hp']}, foe) if hp > .02 else -1)
                out.append((value - .15 - (.4 if self.turns - self.last_switch < 2 else 0), 'switch', b))
        if self.items:
            bag = self.bag()
            for item, heals in ((FULL_RESTORE, 1.0), (HYPER_POTION, 200 / me['max_hp'])):
                if item in bag:
                    then = {**me, 'hp': min(me['max_hp'], me['hp'] + heals * me['max_hp'])}
                    if item == FULL_RESTORE:
                        then['status'] = 0
                    left = then['hp'] / me['max_hp'] - threat
                    if left > .05:
                        gain = .6 * (then['hp'] - me['hp']) / me['max_hp'] + (.15 if then['status'] != me['status'] else 0)
                        out.append((gain - threat + self.stand({**then, 'hp': left * me['max_hp']}, foe) - .25, 'item', item))
            fallen = [m for m in self.members('gPlayerParty') if not m['hp']]
            if REVIVE in bag and fallen and my_hp - threat > .3:
                out.append((turn(.45, me, foe) - .25, 'item', REVIVE))
        return sorted(out, key=lambda o: -o[0])

    # --- acting
    def observe(self, me: dict, foe: dict) -> None:
        """What OAK chose this turn (final before the player's menu opens), and whether it was sensible."""
        e = self.emu
        did = e.r8(e.addr('gChosenActionByBattler') + 1)
        self.did.append(did)
        if did == USE_ITEM:
            self.used.append(ITEM_NAMES[e.r16(e.r32('gBattleStruct') + self.off['chosenItem'])])
        if foe['hp'] > .5 * foe['max_hp']:
            worst = max((self.hit(me, foe, m)[1] for i, m in enumerate(me['moves']) if m and me['pp'][i]), default=0)
            active = e.r16(e.addr('gBattlerPartyIndexes') + 2)
            safe = [m for m in self.members('gEnemyParty') if m['hp'] and m['slot'] not in (active, MEW)
                    and self.strongest(me, m)[1] < .5 * m['hp'] / m['max_hp']]
            if worst >= foe['hp'] and safe:
                self.doomed += 1
                self.left += did == SWITCH
        move = e.r16(e.addr('gChosenMoveByBattler') + 2)
        if did == 0 and move in STATUS:
            self.statused += 1
            self.wasted += bool(me['status']) or any(T[t] in me['types'] for t in STATUS[move][2])
        if self.verbose:
            move_text = MOVE_NAME.get(move) if did == 0 else {USE_ITEM: self.used[-1] if self.used else '', SWITCH: 'switches'}.get(did)
            self.log(f"turn {self.turns}: {SPECIES_NAME[me['species']]} {me['hp']}/{me['max_hp']} st {me['status']:x} {me['stages']}  v  "
                     f"{SPECIES_NAME[foe['species']]} {foe['hp']}/{foe['max_hp']} st {foe['status']:x} {foe['stages']}; OAK: {move_text}")

    def replaced(self, me: dict) -> None:
        """If OAK has just replaced a fainted POKeMON, judge the choice with everything known: how it stands against the
        one it was chosen to face, beside the others he had."""
        e = self.emu
        his = self.members('gEnemyParty')
        now, before = (e.r16(e.addr('gBattlerPartyIndexes') + 2), me['personality']), self.facing
        self.facing = now
        if before and now[0] != before[0] and now[1] == before[1] and not his[before[0]]['hp']:
            could = {m['slot']: self.stand(m, me) for m in his if m['hp'] and m['slot'] != MEW}
            if len(could) > 1 and now[0] in could:
                self.sent += 1
                self.sent_best += could[now[0]] >= max(could.values()) - .05
                self.regret += max(could.values()) - could[now[0]]

    def bench(self) -> list[dict]:
        active = self.emu.r16('gBattlerPartyIndexes')
        return [m for m in self.members('gPlayerParty') if m['hp'] and m['slot'] != active]

    def act(self) -> None:
        e = self.emu
        e.raw('frames 30')                                    # the menu takes input a moment after it shows
        self.next_foe = None
        self.turns += 1
        me, foe = self.fighter(0), self.fighter(1)
        self.replaced(me)
        self.observe(me, foe)
        bench = self.bench()
        now = (e.r16(e.addr('gBattlerPartyIndexes') + 2), e.r16('gBattlerPartyIndexes'))
        if self.prev and self.prev[2] == SWITCH and now[0] != self.prev[0]:
            self.habit[self.prev[:2]] = now[0]
        self.prev = (*now, self.did[-1])
        expected = self.members('gEnemyParty')[self.habit[now]] if self.reader and now in self.habit else None
        if expected and expected['hp']:                       # he left this matchup before: play against the one he brought
            self.mine['read'] += 1
            foe = {**foe, **expected}
        options = self.options(me, foe, bench)
        if self.verbose:
            self.log('   ' + ', '.join(f"{MOVE_NAME[me['moves'][w]] if k == 'move' else SPECIES_NAME[w['species']] if k == 'switch' else 'item ' + str(w)} {v:.2f}"
                                       for v, k, w in options[:5]))
        if not options:                                       # nothing worth doing and nobody to send
            left = [i for i, m in enumerate(me['moves']) if m and me['pp'][i]]
            if left:
                return self.use_move(left[0])
            e.raw(f'w8 {e.addr("gActionSelectionCursor")} 0')       # no PP at all: FIGHT brings STRUGGLE
            self.press('A', 30)
            return
        _, kind, what = options[0]
        self.mine[kind if kind != 'move' else 'attack' if self.move(me['moves'][what])[0] else
                  'status' if me['moves'][what] in STATUS else 'setup' if me['moves'][what] in SETUP else 'recovery'] += 1
        if kind == 'move':
            self.use_move(what)
        elif kind == 'switch':
            self.last_switch = self.turns
            e.raw(f'w8 {e.addr("gActionSelectionCursor")} 2')
            self.press('A')
            self.pick_in_party_menu(what['personality'])
        else:
            fallen = [m for m in self.members('gPlayerParty') if not m['hp']]
            self.use_item(what, max(fallen, key=lambda m: m['max_hp'])['personality'] if what == REVIVE else me['personality'])

    def coming(self) -> dict:
        return self.fighter(1) if self.next_foe is None else self.members('gEnemyParty')[self.next_foe]

    def send_next(self) -> None:
        foe = self.coming()
        self.emu.raw('frames 60')
        pick = max((m for m in self.members('gPlayerParty') if m['hp']), key=lambda m: self.stand(m, foe))
        self.log(f"sends {SPECIES_NAME[pick['species']]} against {SPECIES_NAME[foe['species']]}")
        self.pick_in_party_menu(pick['personality'])

    def question(self) -> bool:
        """Answer a YES/NO box if one is open. "Will you switch?": YES when another stands clearly better."""
        e = self.emu
        if e.r8(e.r32('gBattlescriptCurrInstr')) != 0x67 or e.r8('gBattleCommunication') != 1:     # the script command yesnobox
            return False
        text = decode_text(e.read('gDisplayedStringBattle', 120))
        if 'change' not in text:
            self.press('B', 10)
            return True
        self.next_foe = e.r8(e.r32('gBattleStruct') + self.off['monToSwitchIntoId'] + 1)
        foe, me = self.coming(), self.fighter(0)
        better = max((self.stand(b, foe) for b in self.bench()), default=-9) > self.stand(me, foe) + .25
        self.log(f"offered a switch against {SPECIES_NAME[foe['species']]}: {'yes' if better else 'no'}")
        self.mine['free switch'] += better
        self.press('A' if better else 'B', 30)
        return True

    def run(self) -> dict:
        e = self.emu
        for line in ('boot', 'setflag FLAG_RECEIVED_RAINBOW_WING', 'press UP'):
            emu_run_line(e, line)
        self.give_team()
        e.raw(f'w32 {e.addr("gRngValue")} {self.seed * 2654435761 % 2**32}')
        for _ in range(100):
            if in_battle(e):
                break
            self.press('A', 30)
        else:
            raise EmuError(f'{self.team_name} {self.seed}: no battle')
        outcome = 0
        while self.turns < MAX_TURNS:
            outcome = e.r8('gBattleOutcome')
            if outcome:
                break
            if in_battle(e) and e.r16(e.addr('gBattlerPartyIndexes') + 2) == MEW and self.did and not self.early:
                self.early = any(m['hp'] for m in e.party('gEnemyParty', 5))
            if self.cb2() == self.cb_party:
                self.send_next()
            elif not in_battle(e):
                e.raw('frames 10')
            elif e.r32('gBattlerControllerFuncs') in self.f_action:
                self.act()
            elif not self.question():
                self.press('B', 10)
        out = dict(team=self.team_name, seed=self.seed, won=outcome == 1, turns=self.turns, his=sum(m['hp'] > 0 for m in e.party('gEnemyParty', 6)),
                   mine=sum(m['hp'] > 0 for m in e.party()), switched=self.did.count(SWITCH), used=len(self.used), doomed=self.doomed,
                   left=self.left, statused=self.statused, wasted=self.wasted, early=self.early, sent=self.sent, sent_best=self.sent_best,
                   regret=self.regret, did=dict(self.mine))
        e.close()
        return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--teams', default=','.join(TEAMS))
    p.add_argument('--runs', type=int, default=40)
    p.add_argument('--level', type=int, default=95)
    p.add_argument('--log', type=int, metavar='SEED', help='play one battle with this seed and print every decision')
    p.add_argument('--rom', default='playtest', help='another build to play, with its .sym beside it')
    p.add_argument('--json', metavar='FILE', help='write every battle to FILE')
    p.add_argument('--reader', action='store_true', help="the player expects OAK to leave a matchup the way he left it before, and plays against the one he brought")
    a = p.parse_args()
    teams = a.teams.split(',')
    reclamation_trials.ROM = a.rom
    if wrong := legal():
        raise SystemExit('not legal: ' + ', '.join(wrong))
    if a.log is not None:
        print(OakBot(teams[0], a.log, False, True, a.level, a.reader).run())
        return

    def play(job: tuple[str, int]) -> dict:
        try:
            return OakBot(*job, False, level=a.level, reader=a.reader).run()
        except Exception as x:                                # one stuck battle must not lose the others; it is counted below
            return dict(team=job[0], seed=job[1], error=str(x)[:200])

    with ThreadPoolExecutor(min(10, os.cpu_count() or 4)) as pool:
        runs = list(pool.map(play, [(t, s) for t in teams for s in range(1, a.runs + 1)]))
    if a.json:
        json.dump(runs, open(a.json, 'w'))
    print(f"{'team':10} {'won':>6} {'turns':>6} {'he switches':>11} {'left/doomed':>11} {'wasted status':>13} {'MEW early':>9} {'best sent':>10} {'short by':>8}  the player, per battle")
    for t in [*teams, 'all']:
        rs = [r for r in runs if t in (r['team'], 'all') and 'error' not in r]
        if not rs:
            continue
        did: collections.Counter = collections.Counter()
        for r in rs:
            did.update(r['did'])
        s = {k: sum(r[k] for r in rs) for k in ('won', 'switched', 'doomed', 'left', 'statused', 'wasted', 'early', 'sent', 'sent_best', 'regret')}
        print(f"{t:10} {s['won']:>3}/{len(rs):<3}{statistics.median(r['turns'] for r in rs):>6.0f} "
              f"{s['switched'] / len(rs):>11.2f} {s['left']:>5}/{s['doomed']:<5} {s['wasted']:>6}/{s['statused']:<6} {s['early']:>9} {s['sent_best']:>5}/{s['sent']:<4} {s['regret'] / max(1, s['sent']):>8.2f}  "
              + ', '.join(f'{k} {v / len(rs):.1f}' for k, v in did.most_common()))
    for r in runs:
        if 'error' in r:
            print('ERROR', r)
    if long := sum(r.get('turns', 0) >= MAX_TURNS for r in runs):
        print(f'{long} battles stopped at {MAX_TURNS} turns, counted as not won')


if __name__ == '__main__':
    main()
