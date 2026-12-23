"""Compare two simulated stake schedules on identical rounds for each player."""

import argparse
from collections import Counter
from dataclasses import dataclass
import math
import random

import basic_strategy as game
from hi_lo_count import Shoe, tag
from hi_lo_strategy import Player


def initial_stake(running, remaining):
    """Experimental linear schedule in simulated units, capped at four."""
    return min(4, max(1, math.floor(running * 52 / remaining)))


@dataclass
class Ledger:
    initial_units: int = 0
    net: float = 0
    peak: float = 0
    drawdown: float = 0

    def settle(self, stake, net_per_unit):
        self.initial_units += stake
        self.net += stake * net_per_unit
        self.peak = max(self.peak, self.net)
        self.drawdown = max(self.drawdown, self.peak - self.net)

    @property
    def rate(self):
        return self.net / self.initial_units


def simulate(rounds, seed=1, active=True):
    """Score each deal twice. Neither ledger affects the next decision or shuffle."""
    if rounds < 1:
        raise ValueError("Rounds must be positive")
    rng = random.Random(seed)
    shoe = Shoe([])
    player = Player()
    fixed, sized = Ledger(), Ledger()
    stats = Counter()
    for _ in range(rounds):
        if len(shoe) <= game.CUT:
            shoe = Shoe(game.SHOE)
            rng.shuffle(shoe)
            player.running = 0
        # Lock both initial stakes before the first card of this round.
        stake = initial_stake(player.running, len(shoe))
        if active:
            payouts = player.play(shoe)
        else:
            shoe.draws.clear()
            payouts = game.play_round(shoe)
            player.running += sum(map(tag, shoe.draws))
        net = sum(payouts)
        fixed.settle(1, net)
        sized.settle(stake, net)
        stats["hands"] += len(payouts)
        stats["wins" if net > 0 else "losses" if net < 0 else "even"] += 1
    return fixed, sized, stats


def simulate_variant(rounds, seed, active):
    _, sized, stats = simulate(rounds, seed, active)
    stats.update(net=sized.net, initial_units=sized.initial_units, drawdown=sized.drawdown)
    return stats


def run_variant(description, play):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--rounds", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    stats = play(args.rounds, args.seed)
    print(description)
    print(f"Seed {args.seed} | {args.rounds:,} rounds | {stats['hands']:,} hands")
    print(f"Wins {stats['wins']:,} | Losses {stats['losses']:,} | Even {stats['even']:,}")
    print(f"Initial units: {stats['initial_units']:,} | Net units: {stats['net']:+,.1f}")
    print(f"Return: {stats['net']/stats['initial_units']:+.4%}")
    print(f"Maximum drawdown: {stats['drawdown']:,.1f} units")


def compare(rounds, seed, active=True):
    fixed, sized, stats = simulate(rounds, seed, active)
    name = "Hi-Lo" if active else "Basic"
    print(f"{name} decisions | seed {seed} | {rounds:,} rounds | {stats['hands']:,} hands")
    print(f"Wins {stats['wins']:,} | Losses {stats['losses']:,} | Even {stats['even']:,}")
    print("Stakes    Initial units    Net units    Return    Max drawdown")
    for label, ledger in (("Fixed", fixed), ("Sized", sized)):
        print(f"{label:<8} {ledger.initial_units:>13,} {ledger.net:>+12,.1f} "
              f"{ledger.rate:>9.3%} {ledger.drawdown:>15,.1f}")
    print(f"Return difference: {(sized.rate - fixed.rate)*100:+.3f} percentage points")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--both", action="store_true", help="Also compare basic-strategy decisions")
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    if args.both:
        compare(args.rounds, args.seed, active=False)
    compare(args.rounds, args.seed)


if __name__ == "__main__":
    main()
