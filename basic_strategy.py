"""Six-deck blackjack, no counting. Aces are 1 and face cards are 10.

Strategy reference: https://wizardofodds.com/games/blackjack/strategy/4-decks/
"""

import argparse
import random
from collections import Counter


SHOE = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10) * 24
CUT = 78  # Finish the round when 75% of the shoe has been dealt.
SPLIT = {
    1: range(1, 11),
    2: range(2, 8),
    3: range(2, 8),
    4: (5, 6),
    6: range(2, 7),
    7: range(2, 8),
    8: range(1, 11),
    9: (2, 3, 4, 5, 6, 8, 9),
}


def score(hand):
    low = sum(hand)
    soft = 1 in hand and low <= 11
    return (low + 10 if soft else low), soft


def decide(hand, upcard, can_split=True):
    """Choose using only the player's cards, dealer upcard and split eligibility."""
    two = len(hand) == 2
    if two and can_split and hand[0] == hand[1] and upcard in SPLIT.get(hand[0], ()):
        return "split"
    total, soft = score(hand)
    if soft:
        if two and 13 <= total <= 18:
            minimum = 5 if total <= 14 else 4 if total <= 16 else 3
            if minimum <= upcard <= 6:
                return "double"
        if total >= 19 or (total == 18 and 2 <= upcard <= 8):
            return "stand"
        return "hit"

    if two and ((total == 9 and 3 <= upcard <= 6)
                or (total == 10 and 2 <= upcard <= 9)
                or (total == 11 and upcard != 1)):
        return "double"
    if total >= 17 or (total == 12 and 4 <= upcard <= 6):
        return "stand"
    if 13 <= total <= 16 and 2 <= upcard <= 6:
        return "stand"
    return "hit"


def play_round(shoe, choose=None):
    """Return each final hand's net payout in units of the original stake."""
    if choose is None:
        choose = decide
    player = [shoe.pop()]
    dealer = [shoe.pop()]
    player.append(shoe.pop())
    dealer.append(shoe.pop())
    # US peek. Resolve naturals before accepting doubles or splits.
    natural = score(player)[0] == 21
    if score(dealer)[0] == 21:
        return [0 if natural else -1]
    if natural:
        return [1.5]

    pending = [player]
    finished = []
    hand_count = 1
    while pending:
        hand = pending.pop()
        if len(hand) == 1:
            hand.append(shoe.pop())
            if hand[0] == 1:  # Split aces get one card each.
                finished.append((score(hand)[0], 1))
                continue
        while True:
            action = choose(hand, dealer[0], hand_count < 4)
            if action == "split":
                pending.extend([[hand[1]], [hand[0]]])
                hand_count += 1
                break
            if action in ("hit", "double"):
                hand.append(shoe.pop())
            total = score(hand)[0]
            if action != "hit" or total >= 21:
                finished.append((total, 2 if action == "double" else 1))
                break

    house = score(dealer)[0]
    if any(total <= 21 for total, _ in finished):
        while house < 17:
            dealer.append(shoe.pop())
            house = score(dealer)[0]
    payouts = []
    for total, stake in finished:
        if total > 21 or total < house <= 21:
            payouts.append(-stake)
        elif house > 21 or total > house:
            payouts.append(stake)
        else:
            payouts.append(0)
    return payouts


def simulate(rounds, seed=None):
    if rounds < 1:
        raise ValueError("Rounds must be positive.")
    rng = random.Random(seed)
    shoe = []
    stats = Counter()
    for _ in range(rounds):
        if len(shoe) <= CUT:
            shoe = list(SHOE)
            rng.shuffle(shoe)
        payouts = play_round(shoe)
        net = sum(payouts)
        stats["net"] += net
        stats["hands"] += len(payouts)
        stats["wins" if net > 0 else "losses" if net < 0 else "even"] += 1
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=100_000)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    stats = simulate(args.rounds, args.seed)
    print(f"Rounds: {args.rounds:,} | Hands including splits: {stats['hands']:,}")
    for key in ("wins", "losses", "even"):
        print(f"{key.title()}: {stats[key]:,} ({stats[key] / args.rounds:.2%})")
    print(f"Net units: {stats['net']:+,.1f}")
    print(f"Return per initial unit: {stats['net'] / args.rounds:+.3%}")


if __name__ == "__main__":
    main()
