"""Use visible cards to choose Hi-Lo playing deviations at a fixed initial stake."""

import argparse
from collections import Counter
import random

import basic_strategy as game
from hi_lo_count import Shoe, tag


# Illustrious 18 excluding insurance, which is unavailable in this game.
# https://wizardofodds.com/games/blackjack/card-counting/high-low/
STAND = {
    (16, 10): 0, (15, 10): 4, (16, 9): 5,
    (12, 2): 3, (12, 3): 2, (12, 4): 0, (12, 5): -2, (12, 6): -1,
    (13, 2): -1, (13, 3): -2,
}
DOUBLE = {(10, 10): 4, (11, 1): 1, (9, 2): 1, (10, 1): 4, (9, 7): 3}
SPLIT_TENS = {5: 5, 6: 4}


def adjust(hand, upcard, can_split, true_count, basic):
    """Keep normal splits and soft hands. Compare unrounded counts to indices."""
    if basic == "split":
        return basic
    if can_split and hand == [10, 10] and upcard in SPLIT_TENS:
        return "split" if true_count >= SPLIT_TENS[upcard] else "stand"
    total, soft = game.score(hand)
    if soft:
        return basic
    key = total, upcard
    if key in STAND:
        return "stand" if true_count >= STAND[key] else "hit"
    if len(hand) == 2 and key in DOUBLE:
        return "double" if true_count >= DOUBLE[key] else "hit"
    return basic


class Player:
    def __init__(self):
        self.running = 0
        self.changes = Counter()

    def play(self, shoe):
        """Only exposed cards contribute during play. Reveal the hole at settlement."""
        shoe.draws.clear()
        observed = 0

        def choose(hand, upcard, can_split):
            nonlocal observed
            while observed < len(shoe.draws):
                # The fourth draw is always the dealer's face-down card.
                if observed != 3:
                    self.running += tag(shoe.draws[observed])
                observed += 1
            true_count = self.running * 52 / len(shoe)
            basic = game.decide(hand, upcard, can_split)
            action = adjust(hand, upcard, can_split, true_count, basic)
            if action != basic:
                self.changes[basic, action] += 1
            return action

        payouts = game.play_round(shoe, choose)
        # A natural can end a round before any decision or observation.
        if observed:
            self.running += tag(shoe.draws[3])
        self.running += sum(map(tag, shoe.draws[observed:]))
        return payouts


def simulate(rounds, seed=1):
    if rounds < 1:
        raise ValueError("Rounds must be positive")
    rng = random.Random(seed)
    player = Player()
    shoe = Shoe([])
    stats = Counter()
    for _ in range(rounds):
        if len(shoe) <= game.CUT:
            shoe = Shoe(game.SHOE)
            rng.shuffle(shoe)
            player.running = 0
        payouts = player.play(shoe)
        net = sum(payouts)
        stats["net"] += net
        stats["hands"] += len(payouts)
        stats["wins" if net > 0 else "losses" if net < 0 else "even"] += 1
    return stats, player.changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    stats, changes = simulate(args.rounds, args.seed)
    print(f"Hi-Lo decisions | seed {args.seed} | {args.rounds:,} rounds | {stats['hands']:,} hands")
    for key in ("wins", "losses", "even"):
        print(f"{key.title()}: {stats[key]:,}")
    print(f"Net units: {stats['net']:+,.1f}")
    print(f"Net return per initial unit: {stats['net'] / args.rounds:+.4%}")
    print(f"Decisions changed from basic strategy: {sum(changes.values()):,}")
    for (basic, action), count in sorted(changes.items()):
        print(f"  {basic} -> {action}: {count:,}")


if __name__ == "__main__":
    main()
