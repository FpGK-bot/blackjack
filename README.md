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

## Simulate a strategy

```sh
python auto.py
```

Enter the number of rounds and the total at which the player should stand. For example, enter `10000` and then `16` to draw on 15 or less and stand on 16 or more. The same threshold applies to soft hands, where an ace counts as 11. The player ignores the dealer's visible card.

The summary shows player wins, dealer wins and ties as counts and percentages of all rounds. Try a second run with a threshold of 17. Results vary because each round starts with a new shuffle. The simulation tracks outcomes only, with no bets or payouts.

[auto.py](auto.py) contains the simulator. The earlier command `python blackjack_v2.py` also works.

## Rules in both modes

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
