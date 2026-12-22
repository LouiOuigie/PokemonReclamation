"""Play the Reclamation battle against Executive Max many times and count the wins (ADR 0006, #29).

    tools/reclamation.py py tools/reclamation_trials.py [--runs 20] [--no-items] [--log SEED]

Each run boots the `reclamation` debug start in its own headless emulator, seeds the game's random
numbers differently, and plays the fight with a fixed policy standing in for a careful player:

- attack with the move that should do the most damage (type, STAB, stats, accuracy; never a move the
  target's ability absorbs);
- when a POKeMON faints, send the one with the best matchup (its damage minus the damage it takes);
- with items: FULL RESTORE, then HYPER POTION, when HP is under 40% and the foe won't fall first;
  REVIVE the highest-level fainted POKeMON while the one in battle is above half HP.
It never switches by choice and never uses status moves, so a good player does somewhat better.
"""
import argparse, os, struct, sys
from concurrent.futures import ThreadPoolExecutor

from reclamation import Emu, EmuError, MAIN_CALLBACK2, STATE_DIR, decode_text, defines, emu_run_line, in_battle, rom_path

ROM = 'reclamation'
MON_SIZE = 0x58                        # struct BattlePokemon
FULL_RESTORE, HYPER_POTION, REVIVE = 19, 21, 24
SB1_BAG_ITEMS = 0x310                  # SaveBlock1.bagPocket_Items (reclamation.py offsetof "struct SaveBlock1" bagPocket_Items)
ABSORBS = {10: 13, 11: 11, 18: 10, 26: 4}   # VOLT ABSORB, WATER ABSORB, FLASH FIRE, LEVITATE -> the type
HALF_POWER = ('MOVE_HYPER_BEAM', 'MOVE_FLY', 'MOVE_DIG', 'MOVE_SOLAR_BEAM', 'MOVE_SKY_ATTACK')  # two turns each


class Bot:
    def __init__(self, seed, items=True, log=False):
        self.emu = Emu(rom_path(ROM))
        self.seed, self.items, self.verbose = seed, items, log
        e = self.emu
        self.cb_party = e.addr('CB2_UpdatePartyMenu') | 1
        self.cb_bag = e.addr('CB2_BagMenuRun') | 1
        self.f_action = {x | 1 for x in e.addrs('HandleInputChooseAction')}
        self.f_move = {x | 1 for x in e.addrs('HandleInputChooseMove')}
        moves = defines('include/constants/moves.h')
        self.half = {moves[m] for m in HALF_POWER}
        self.dragon_rage = moves['MOVE_DRAGON_RAGE']
        self.chart = {}
        raw = e.read('gTypeEffectiveness', 336)
        for i in range(0, 336, 3):
            a, d, m = raw[i:i + 3]
            if a == 0xFF:
                break
            if a != 0xFE:                  # FE FE: the FORESIGHT marker; the rows after it still apply
                self.chart[a, d] = m / 10
        self.turns, self.said = 0, ''

    def log(self, *a):
        if self.verbose:
            print(f'[{self.seed}]', *a, flush=True)

    # --- reading the game
    def cb2(self):
        return self.emu.r32(self.emu.addr('gMain') + MAIN_CALLBACK2)

    def move(self, m):
        effect, power, typ, acc = self.emu.read(self.emu.addr('gBattleMoves') + m * 12, 4)
        return power, typ, acc or 100

    def battler(self, i):
        b = self.emu.read(self.emu.addr('gBattleMons') + i * MON_SIZE, MON_SIZE)
        sp, atk, df, spe, spa, spd = struct.unpack('<6H', b[:12])
        return {'species': sp, 'atk': atk, 'def': df, 'speed': spe, 'spa': spa, 'spd': spd,
                'moves': struct.unpack('<4H', b[12:20]), 'pp': b[0x24:0x28], 'ability': b[0x20],
                'types': (b[0x21], b[0x22]), 'hp': struct.unpack('<H', b[0x28:0x2A])[0], 'level': b[0x2A],
                'max_hp': struct.unpack('<H', b[0x2C:0x2E])[0]}

    def party(self):
        """The player's party as it stands in memory (field order; the party menu's order while it is open)."""
        e, out = self.emu, []
        for i, m in enumerate(e.party()):
            b = e.read(e.addr('gPlayerParty') + i * 100 + 90, 10)
            atk, df, spe, spa, spd = struct.unpack('<5H', b)
            t = e.read(e.addr('gSpeciesInfo') + m['species'] * 28 + 6, 2)
            out.append({**m, 'atk': atk, 'def': df, 'speed': spe, 'spa': spa, 'spd': spd, 'types': (t[0], t[1]),
                        'pp': [1] * 4, 'ability': 0})
        return out

    def bench(self):
        return [m for m in self.party() if m['hp']]

    def bag(self):
        e = self.emu
        raw = e.read(e.r32('gSaveBlock1Ptr') + SB1_BAG_ITEMS, 42 * 4)
        return [i for i in struct.unpack('<' + 'HH' * 42, raw)[::2] if i]

    # --- judging
    def damage(self, a, d, m):
        """Expected damage of a's move m on d (average roll, times accuracy), and the damage when it hits."""
        power, typ, acc = self.move(m)
        if m == self.dragon_rage:
            return 40 * acc / 100, 40
        if power < 2 or ABSORBS.get(d['ability']) == typ:
            return 0, 0
        if m in self.half:
            power /= 2
        A, D = (a['atk'], d['def']) if typ < 9 else (a['spa'], d['spd'])
        dmg = ((2 * a['level'] / 5 + 2) * power * A / D / 50 + 2) * 0.925
        if typ in a['types']:
            dmg *= 1.5
        for t in set(d['types']):
            dmg *= self.chart.get((typ, t), 1)
        return dmg * acc / 100, dmg

    def best(self, a, d):
        """(index, expected damage capped at d's HP) of a's best move against d."""
        scored = []
        for i, m in enumerate(a['moves']):
            if m and a['pp'][i]:
                expected, hit = self.damage(a, d, m)
                scored.append((min(expected, d['hp'] * expected / hit if hit else 0), i))
        return max(scored)[::-1] if scored else (0, 0)

    # --- acting
    def press(self, keys, after=20):
        self.emu.raw(f'press {keys} 4 {after}')

    def wait(self, test, limit=600, what=''):
        for _ in range(limit // 5):
            if test():
                return
            self.emu.raw('frames 5')
        raise EmuError(f'seed {self.seed}: waited {limit} frames for {what}')

    def cursor_to(self, where, want):
        for _ in range(10):
            at = where()
            if at == want:
                return
            self.press('DOWN' if at < want else 'UP', 12)
        raise EmuError(f'seed {self.seed}: the cursor did not reach row {want}')

    def use_move(self, i):
        e = self.emu
        e.raw(f'w8 {e.addr("gActionSelectionCursor")} 0')
        self.press('A')
        self.wait(lambda: e.r32('gBattlerControllerFuncs') in self.f_move, what='the move list')
        e.raw(f'w8 {e.addr("gMoveSelectionCursor")} {i}')
        self.press('A', 30)

    def pick_in_party_menu(self, personality):
        """With the party menu open: choose the POKeMON with this personality, and the first option."""
        e = self.emu
        self.wait(lambda: self.cb2() == self.cb_party, what='the party menu')
        e.raw('frames 60')                                    # its fade-in
        slot = [m['personality'] for m in self.party()].index(personality)
        self.cursor_to(lambda: e.r8(e.addr('gPartyMenu') + 9), slot)   # gPartyMenu.slotId
        self.press('A', 30)
        self.press('A', 30)
        for _ in range(60):                                   # "HP was restored", then back to the battle
            if in_battle(e):
                return
            self.press('B', 20)
        raise EmuError(f'seed {self.seed}: the party menu did not close')

    def use_item(self, item, personality):
        e = self.emu
        e.raw(f'w8 {e.addr("gActionSelectionCursor")} 1')
        self.press('A')
        self.wait(lambda: self.cb2() == self.cb_bag, what='the bag')
        e.raw('frames 60')
        bag = e.addr('gBagMenuState')                         # the ITEMS pocket: itemsAbove[0] + cursorPos[0]
        self.cursor_to(lambda: e.r16(bag + 8) + e.r16(bag + 14), self.bag().index(item))
        self.press('A', 30)                                   # the item, then USE
        self.press('A', 30)
        self.pick_in_party_menu(personality)

    def act(self):
        self.emu.raw('frames 30')                             # the menu takes input a moment after it shows
        me, foe = self.battler(0), self.battler(1)
        party = self.emu.party()
        active = party[self.emu.r16('gBattlerPartyIndexes')]
        i, mine = self.best(me, foe)
        _, theirs = self.best(foe, me)
        self.turns += 1
        if self.items:
            bag = self.bag()
            heal = FULL_RESTORE if FULL_RESTORE in bag else HYPER_POTION if HYPER_POTION in bag else None
            falls_first = mine >= foe['hp'] and me['speed'] > foe['speed']
            if heal and me['hp'] < 0.4 * me['max_hp'] and not falls_first:
                self.log(f'turn {self.turns}: heal ({me["hp"]}/{me["max_hp"]})')
                return self.use_item(heal, active['personality'])
            fainted = [m for m in party if m['hp'] == 0]
            if REVIVE in bag and fainted and me['hp'] > 0.5 * me['max_hp']:
                self.log(f'turn {self.turns}: revive')
                return self.use_item(REVIVE, max(fainted, key=lambda m: m['level'])['personality'])
        if mine < 0.1 * foe['max_hp']:                        # nothing that hurts it: switch if another can
            bench = [m for m in self.bench() if m['personality'] != active['personality']]
            pick = max(bench, key=lambda m: self.best(m, foe)[1], default=None)
            if pick and self.best(pick, foe)[1] >= 0.25 * foe['max_hp']:
                self.log(f'turn {self.turns}: switch to species {pick["species"]}')
                e = self.emu
                e.raw(f'w8 {e.addr("gActionSelectionCursor")} 2')
                self.press('A')
                return self.pick_in_party_menu(pick['personality'])
        self.log(f'turn {self.turns}: {me["hp"]}/{me["max_hp"]} vs foe {foe["species"]} {foe["hp"]}/{foe["max_hp"]}: '
                 f'move {i} (~{mine:.0f}; it does ~{theirs:.0f})')
        self.use_move(i)

    def send_next(self):
        foe = self.battler(1)
        self.emu.raw('frames 60')
        alive = [m for m in self.party() if m['hp']]

        def matchup(m):
            m = {**m, 'hp': m['hp']}
            return self.best(m, foe)[1] / foe['hp'] - self.best(foe, m)[1] / m['hp']
        pick = max(alive, key=lambda m: (matchup(m), m['level']))
        self.log(f'send species {pick["species"]}')
        self.pick_in_party_menu(pick['personality'])

    def run(self):
        e = self.emu
        emu_run_line(e, 'boot')
        emu_run_line(e, 'walk up 2')                          # through the office door: the scene begins
        e.raw('frames 150')
        e.raw(f'w32 {e.addr("gRngValue")} {self.seed * 2654435761 % 2**32}')
        for _ in range(100):                                  # Max's speech
            if in_battle(e):
                break
            self.press('B', 30)
        else:
            raise EmuError(f'seed {self.seed}: no battle')
        for _ in range(60000):
            outcome = e.r8('gBattleOutcome')
            if outcome:
                break
            cb2 = self.cb2()
            if cb2 == self.cb_party:
                self.send_next()
            elif not in_battle(e):
                e.raw('frames 10')
            elif e.r32('gBattlerControllerFuncs') in self.f_action:
                self.act()
            else:
                if self.verbose:                              # --log: Max's items, as the battle's text says
                    text = decode_text(e.read('gDisplayedStringBattle', 60))
                    if text != self.said and ('used' in text and 'MAX' in text or 'back' in text or 'sent' in text):
                        self.log(' '.join(text.split('?')))
                        e.raw(f'shot {os.path.join(STATE_DIR, "shots", f"max-item-{self.turns}.png")}')
                    self.said = text
                self.press('B', 10)                           # text; NO to "Will you switch?"
        else:
            raise EmuError(f'seed {self.seed}: the battle did not end')
        foes = [m['hp'] for m in e.party('gEnemyParty', 6)]
        result = {'seed': self.seed, 'won': outcome == 1, 'turns': self.turns,
                  'foes_left': sum(1 for h in foes if h), 'mine_left': sum(1 for m in e.party() if m['hp']),
                  'levels': [m['level'] for m in e.party()]}
        e.close()
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--runs', type=int, default=20)
    p.add_argument('--no-items', action='store_true', help='never open the bag')
    p.add_argument('--log', type=int, metavar='SEED', help='play one run with this seed and print every turn')
    a = p.parse_args()
    if a.log is not None:
        print(Bot(a.log, not a.no_items, log=True).run())
        return
    with ThreadPoolExecutor(a.runs) as pool:                  # each emulator is its own process
        results = list(pool.map(lambda s: Bot(s, not a.no_items).run(), range(1, a.runs + 1)))
    for r in results:
        print(f"seed {r['seed']:2d}  {'WON ' if r['won'] else 'lost'}  turns {r['turns']:3d}  "
              f"Max's left {r['foes_left']}  mine left {r['mine_left']}")
    wins = sum(r['won'] for r in results)
    levels = results[0]['levels']
    print(f"won {wins} of {len(results)} ({wins / len(results):.0%}); the player's levels {levels}, "
          f"average {sum(levels) / len(levels):.1f}; items {'off' if a.no_items else 'on'}")


if __name__ == '__main__':
    main()
