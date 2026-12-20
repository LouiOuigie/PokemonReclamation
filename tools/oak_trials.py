"""Play PROF. OAK's last battle many times against a simulated player (docs/oak-battle-plan.md).

    tools/tbd.py build-playtest oak, then: tools/tbd.py py tools/oak_trials.py [--runs 20] [--no-items]

The player is reclamation_trials.py's: it attacks with its best move and, with items, heals and revives from its BAG;
it uses no status moves, so a thoughtful player does better. Says who won, how long it took, how often OAK switched
by choice, what he used, and whether MEW ever came out before its turn (it must not).
"""
import argparse, os, statistics
from concurrent.futures import ThreadPoolExecutor

import reclamation_trials
from reclamation_trials import Bot
from tbd import emu_run_line, in_battle, offsetof

reclamation_trials.ROM = 'playtest'
USE_ITEM, SWITCH, MEW = 1, 2, 5
NAMES = {19: 'FULL RESTORE', 24: 'REVIVE'}


class OakBot(Bot):
    chosen_item = offsetof('struct BattleStruct', ['chosenItem'])['chosenItem']

    def act(self) -> None:
        self.did.append(self.emu.r8(self.emu.addr('gChosenActionByBattler') + 1))     # chosen before the player's menu opens
        if self.did[-1] == USE_ITEM:
            self.used.append(NAMES[self.emu.r16(self.emu.r32('gBattleStruct') + self.chosen_item)])
        super().act()

    def run(self) -> dict:
        e = self.emu
        self.did, self.used, self.early = [], [], False
        for line in ('boot', 'setflag FLAG_RECEIVED_RAINBOW_WING', 'press UP'):
            emu_run_line(e, line)
        e.raw(f'w32 {e.addr("gRngValue")} {self.seed * 2654435761 % 2**32}')
        for _ in range(100):
            if in_battle(e):
                break
            self.press('A', 30)
        for _ in range(60000):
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
            else:
                self.press('B', 10)
        out = dict(seed=self.seed, won=outcome == 1, turns=self.turns, his=sum(m['hp'] > 0 for m in e.party('gEnemyParty', 6)),
                   mine=sum(m['hp'] > 0 for m in e.party()), switched=self.did.count(SWITCH), used=self.used, early=self.early)
        e.close()
        return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--runs', type=int, default=20)
    p.add_argument('--no-items', action='store_true')
    a = p.parse_args()
    with ThreadPoolExecutor(min(10, os.cpu_count() or 4)) as pool:
        runs = list(pool.map(lambda s: OakBot(s, items=not a.no_items).run(), range(1, a.runs + 1)))
    for r in runs:
        print(r)
    print(f"player won {sum(r['won'] for r in runs)}/{len(runs)}; median {statistics.median(r['turns'] for r in runs)} turns; "
          f"OAK's items per battle {statistics.mean(len(r['used']) for r in runs):.1f}, most {max(len(r['used']) for r in runs)}; "
          f"switches by choice {sum(r['switched'] for r in runs)}; MEW early in {sum(r['early'] for r in runs)}")


if __name__ == '__main__':
    main()
