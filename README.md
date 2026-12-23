# Blackjack

Play a hand in the terminal or simulate thousands of rounds to see how often a fixed hit strategy wins. Both modes use Python's standard library.

## Quick start

With Python 3.10 or later installed, run these commands in a terminal.

```sh
git clone https://github.com/FpGK-bot/blackjack.git
cd blackjack
python blackjack.py
```

On Windows, you can use `py` in place of `python`.

## Play against the dealer

Run [blackjack.py](blackjack.py). The dealer shows one card. Type `h` to hit or `s` to stand. At 21 your turn ends automatically. After the result, enter `y` to play again or `n` to quit.

## Simulate basic strategy without counting

```sh
python basic_strategy.py --rounds 1000000 --seed 42
```

Omit the seed for a new shuffle sequence. The player follows the [multi-deck strategy chart](https://wizardofodds.com/games/blackjack/strategy/4-decks/) using the current hand and dealer upcard. The six decks stay in play until a round ends with 78 cards or fewer left. The dealer checks for blackjack and stands on soft 17. Players may double on any first two cards, including after splitting, and split to four hands. Split aces get one card each and cannot be split again. There is no surrender or insurance.

A natural blackjack pays 3 to 2. Split-hand 21 pays even money. Wins, losses and break-even rounds use the combined net result of all split hands. Return divides net units by initial rounds and includes doubles and splits. This is a separate simulation from the fixed-threshold game.

## Simulate a fixed threshold

```sh
python auto.py
```

Enter the number of rounds and the total at which the player should stand. For example, enter `10000` and then `16` to draw on 15 or less and stand on 16 or more. The same threshold applies to soft hands, where an ace counts as 11. The player ignores the dealer's visible card.

The summary shows player wins, dealer wins and ties as counts and percentages of all rounds. Try a second run with a threshold of 17. Results vary because each round starts with a new shuffle. The simulation tracks outcomes only, with no bets or payouts.

[auto.py](auto.py) contains the simulator. The earlier command `python blackjack_v2.py` also works.

### Run 1,000 simulations automatically

```sh
python auto.py --simulations 1000 --games 1000 --hit 17
```

This plays one million games in 1,000 groups of 1,000. The player stands on 17 or higher. The program reports overall counts and the average, minimum, maximum and population standard deviation of the player win rates across groups. Omit `--simulations` to run a single group.

## Rules for interactive and fixed-threshold modes

- A fresh 52-card deck is dealt without replacement each round.
- Face cards count as 10. An ace counts as 11 when possible and 1 otherwise.
- A two-card 21 is blackjack. It wins immediately unless both hands have blackjack, in which case they tie.
- A player who goes over 21 loses immediately. Otherwise the dealer draws below 17 and stands on every 17, including ace and six.
- A dealer bust gives the player the win. Otherwise the higher total wins and equal totals tie.

## Tests

```sh
python -m unittest -v
```

The tests use fixed deals to check both modes against the same expected outcomes.

## License

[MIT](LICENSE)
