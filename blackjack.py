import random as rd
import time


card_nr = ["A", 2, 3, 4, 5, 6, 7, 8, 9, 10, "J", "Q", "K"]
suits = ["of Spades", "of Hearts", "of Clubs", "of Diamonds"]
sleep_timer = 2


def new_deck():
    return {suit: card_nr.copy() for suit in suits}


def random_card(deck):
    remaining = [(rank, suit) for suit in deck for rank in deck[suit]]
    if not remaining:
        raise ValueError("The deck is empty.")
    rank, suit = rd.choice(remaining)
    deck[suit].remove(rank)
    return rank, suit


def hand_value(hand):
    """Count all aces as 1, then upgrade one to 11 if it fits."""
    total = 0
    has_ace = False
    for rank, suit in hand:
        if rank == "A":
            has_ace = True
            total += 1
        elif rank in ("J", "Q", "K"):
            total += 10
        else:
            total += rank

    if has_ace and total + 10 <= 21:
        total += 10
    return total


def describe(hand):
    cards = ", ".join(f"{rank} {suit}" for rank, suit in hand)
    return f"{cards} ({hand_value(hand)})"


def print_status(player, dealer, hidden=True):
    print("-" * 48)
    print("Player:", describe(player))
    if hidden:
        print("Dealer:", describe(dealer[:1]), "+ [face down]")
    else:
        print("Dealer:", describe(dealer))


def ask(prompt, yes, no):
    while True:
        answer = input(prompt).strip().lower()
        if answer in (yes, yes[0]):
            return True
        if answer in (no, no[0]):
            return False
        print(f"Enter {yes} ({yes[0]}) or {no} ({no[0]}).")


def play_round():
    deck = new_deck()
    player = []
    dealer = []
    print("----------------- Start Game -----------------")
    for _ in range(2):
        player.append(random_card(deck))
        dealer.append(random_card(deck))
    print_status(player, dealer)

    # Check natural blackjacks before either side draws another card.
    player_blackjack = hand_value(player) == 21
    dealer_blackjack = hand_value(dealer) == 21
    if player_blackjack or dealer_blackjack:
        print_status(player, dealer, hidden=False)
        if player_blackjack and dealer_blackjack:
            return "Both have blackjack! Tie."
        if player_blackjack:
            return "Blackjack! You win."
        return "Dealer has blackjack. You lose."

    while hand_value(player) < 21:
        if not ask("Hit or stand? ", "hit", "stand"):
            break
        player.append(random_card(deck))
        print_status(player, dealer)

    if hand_value(player) > 21:
        return "You bust. Dealer wins."

    print("Dealer reveals the hidden card.")
    print_status(player, dealer, hidden=False)
    # The dealer stands on all 17s, including soft 17.
    while hand_value(dealer) < 17:
        time.sleep(sleep_timer)
        dealer.append(random_card(deck))
        print_status(player, dealer, hidden=False)

    player_total = hand_value(player)
    dealer_total = hand_value(dealer)
    if dealer_total > 21:
        return "Dealer busts. You win!"
    if player_total > dealer_total:
        return "You win!"
    if player_total < dealer_total:
        return "Dealer wins."
    return "Tie."


def main():
    print("Welcome to Blackjack!")
    while True:
        print(play_round())
        if not ask("Play again? ", "yes", "no"):
            break


if __name__ == "__main__":
    main()
