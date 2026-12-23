"""Observe six-deck basic strategy with an error-free Hi-Lo count."""

import argparse
from collections import Counter
import csv
import math
import random
from typing import NamedTuple

import basic_strategy as game


def tag(rank):
    """The baseline encodes aces as 1 and all ten-valued cards as 10."""
    if rank in (1, 10):
        return -1
    if 2 <= rank <= 6:
        return 1
    if 7 <= rank <= 9:
        return 0
    raise ValueError("Expected a card value from 1 to 10")


class Observation(NamedTuple):
    shoe_id: int
    round_id: int
    remaining: int
    running_count: int
    true_count: float
    dealt: int
    hands: int
    net: float


class Shoe(list):
    """Capture draws without changing the baseline's dealing order."""

    def __init__(self, cards):
        super().__init__(cards)
        self.draws = []

    def pop(self):
        card = super().pop()
        self.draws.append(card)
        return card


def observe(rounds, seed=1):
    """Record pre-deal counts and the subsequent round's net return."""
    if rounds < 1:
        raise ValueError("Rounds must be positive")
    rng = random.Random(seed)
    shoe = Shoe([])
    shoe_id = 0
    for round_id in range(1, rounds + 1):
        if len(shoe) <= game.CUT:
            shoe = Shoe(game.SHOE)
            rng.shuffle(shoe)
            shoe_id += 1
            running = 0
        remaining = len(shoe)
        before = running
        true_count = before * 52 / remaining
        payouts = game.play_round(shoe)
        # All dealt cards, including the hole card, are revealed at settlement.
        running += sum(map(tag, shoe.draws))
        dealt = len(shoe.draws)
        shoe.draws.clear()
        yield Observation(shoe_id, round_id, remaining, before, true_count,
                          dealt, len(payouts), sum(payouts))


def simulate(rounds, seed=1, output=None):
    writer = csv.writer(output) if output is not None else None
    if writer:
        writer.writerow(Observation._fields)
    stats = Counter()
    counts = Counter()
    returns = Counter()
    for row in observe(rounds, seed):
        if writer:
            writer.writerow(row)
        bucket = math.floor(row.true_count)
        counts[bucket] += 1
        returns[bucket] += row.net
        stats["net"] += row.net
        stats["hands"] += row.hands
        stats["wins" if row.net > 0 else "losses" if row.net < 0 else "even"] += 1
    return stats, counts, returns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--csv", help="New CSV file for individual round observations")
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    if args.csv:
        try:
            with open(args.csv, "x", newline="", encoding="utf-8") as output:
                stats, counts, returns = simulate(args.rounds, args.seed, output)
        except OSError as error:
            parser.error(str(error))
    else:
        stats, counts, returns = simulate(args.rounds, args.seed)
    print(f"Hi-Lo observer | seed {args.seed} | {args.rounds:,} rounds | {stats['hands']:,} hands")
    print("Fixed basic strategy, one initial unit per round")
    print(f"Overall return: {stats['net'] / args.rounds:+.3%}")
    print("Pre-deal true count     Rounds    Mean return")
    for k in sorted(counts):
        label = f"[{k}, {k + 1})"
        print(f"{label:<19} {counts[k]:>10,} {returns[k] / counts[k]:>13.3%}")
    print("Small groups can have highly variable returns.")


if __name__ == "__main__":
    main()
