"""Simulate blackjack with a fixed player hit threshold and a fresh deck per round."""

import argparse
import random
import statistics
from collections import Counter


# Aces start at 1. Each suit has four ten-value cards (10, J, Q, K).
DECK = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10) * 4


def hand_value(hand):
    total = sum(hand)
    if 1 in hand and total + 10 <= 21:
        total += 10
    return total


def draw_until(hand, deck, threshold):
    total = hand_value(hand)
    while total < threshold:
        hand.append(deck.pop())
        total = hand_value(hand)
    return total


def play_round(deck, player_hit):
    """Deal from the end of the shuffled deck, alternating player and dealer."""
    player, dealer = [], []
    for _ in range(2):
        player.append(deck.pop())
        dealer.append(deck.pop())

    # A two-card blackjack beats any other 21.
    player_blackjack = hand_value(player) == 21
    dealer_blackjack = hand_value(dealer) == 21
    if player_blackjack and dealer_blackjack:
        return "Tie"
    if player_blackjack:
        return "Player"
    if dealer_blackjack:
        return "Dealer"

    player_total = draw_until(player, deck, player_hit)
    if player_total > 21:
        return "Dealer"

    # The dealer stands on all 17s, including ace + 6.
    dealer_total = draw_until(dealer, deck, 17)
    if dealer_total > 21 or player_total > dealer_total:
        return "Player"
    if player_total < dealer_total:
        return "Dealer"
    return "Tie"


def simulate(repetitions, player_hit):
    if repetitions < 1:
        raise ValueError("Repetitions must be positive.")
    if not 1 <= player_hit <= 21:
        raise ValueError("Hit threshold must be between 1 and 21.")

    results = Counter()
    for _ in range(repetitions):
        deck = list(DECK)
        random.shuffle(deck)
        winner = play_round(deck, player_hit)
        results[winner] += 1
    return results


def read_number(prompt, maximum=None):
    while True:
        try:
            number = int(input(prompt))
            if number >= 1 and (maximum is None or number <= maximum):
                return number
        except ValueError:
            pass
        if maximum is None:
            print("Enter a positive whole number.")
        else:
            print(f"Enter a whole number from 1 to {maximum}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulations", type=int, default=1, help="Number of simulations")
    parser.add_argument("--games", type=int, help="Games per simulation")
    parser.add_argument("--hit", type=int, choices=range(1, 22), help="Hit below this total")
    args = parser.parse_args()
    if args.simulations < 1 or (args.games is not None and args.games < 1):
        parser.error("Simulations and games must both be positive.")
    games = args.games or read_number("Games per simulation: ")
    player_hit = args.hit or read_number("Player hits below (1-21): ", 21)
    results = Counter()
    rates = []
    print(f"Running {args.simulations:,} simulation(s) of {games:,} games...", flush=True)
    for _ in range(args.simulations):
        batch = simulate(games, player_hit)
        results.update(batch)
        rates.append(batch["Player"] / games)

    total = games * args.simulations
    print(f"\nGames: {total:,}")
    print(f"Player hits below {player_hit}. Dealer stands on all 17s.")
    for outcome, label in [("Player", "Player wins"), ("Dealer", "Dealer wins"), ("Tie", "Ties")]:
        count = results[outcome]
        print(f"{label:<12} {count:>10,}  {count / total:>7.2%}")

    if args.simulations > 1:
        print("\nPlayer win rate across simulations")
        print(f"Average: {statistics.mean(rates):.2%}")
        print(f"Minimum: {min(rates):.2%}")
        print(f"Maximum: {max(rates):.2%}")
        print(f"Standard deviation: {statistics.pstdev(rates) * 100:.2f} percentage points")


if __name__ == "__main__":
    main()
