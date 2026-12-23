# Blackjack

This project compares four six-deck blackjack players to isolate how counting affects playing decisions, initial stakes and their combined results. It also includes a single-deck terminal game and a simpler simulator for experimenting with hit thresholds.

## Quick start

Use Python 3.10 or later. All scripts use the standard library. If you already have the project open in VS Code, open a terminal in the project folder and skip the clone step.

```sh
git clone https://github.com/FpGK-bot/blackjack.git
cd blackjack
```

### Choose a simulator

Open any of these four files in VS Code and click **Run Python File**, or use the commands from the repository root. Specify the same seed and round count for comparisons.

| Player | Count changes moves | Count changes initial stake | Command |
|---|---|---|---|
| [Basic strategy](basic_strategy.py) | No | No | `python basic_strategy.py --seed 42` |
| [Hi-Lo moves only](strategies/hi_lo/hi_lo_moves_only.py) | Yes | No | `python strategies/hi_lo/hi_lo_moves_only.py --seed 42` |
| [Hi-Lo bet sizing only](strategies/hi_lo/hi_lo_bet_sizing_only.py) | No | Yes | `python strategies/hi_lo/hi_lo_bet_sizing_only.py --seed 42` |
| [Hi-Lo both](strategies/hi_lo/hi_lo_both.py) | Yes | Yes | `python strategies/hi_lo/hi_lo_both.py --seed 42` |

Each command defaults to 100,000 rounds. Append `--rounds 1000000` for one million. The scripts in [strategies/hi_lo](strategies/hi_lo/) share the playing and sizing logic in the project root.

### Additional tools

| Goal | Command | What to look for |
|---|---|---|
| [Track Hi-Lo](hi_lo_count.py) without changing play | `python hi_lo_count.py --rounds 100000 --seed 42` | Average return grouped by count before each deal |
| [Compare stake sizing for both players](hi_lo_strategy_bet_sizing.py) | `python hi_lo_strategy_bet_sizing.py --both --rounds 100000 --seed 42` | Fixed and variable stakes on the same deals within each strategy |
| [Validate the baseline](validate_strategy.py) | `python validate_strategy.py` | Tests and a JSON report with a confidence interval |
| [Play in the terminal](blackjack.py) | `python blackjack.py` | Your cards and the dealer's visible card |
| [Test a fixed threshold](auto.py) | `python auto.py --games 10000 --hit 17` | Wins, losses and ties |

On Windows, you can use `py` in place of `python`. Keep the Python files together so the simulators can import the shared game rules.

### How to compare the results

A **round** can produce several **hands** through splitting. If one hand wins two units and another loses one, the round counts as a win worth one net unit. Divide net units by the sum of initial stakes to compare returns across schedules. The fixed-stake players start each round with one unit.

With the same seed, round count and Python version, the passive counter should reproduce the baseline's net return. The active player may draw different cards, which changes later deals. Its decision count compares each move with what basic strategy would choose in that same situation. A single round can contain several changed decisions.

### Example run

These results use 1,000,000 rounds and seed 42. The active player's 34,552 changes included 21,321 hits changed to stands, 9,444 stands changed to hits, 2,891 hits changed to doubles and 896 stands changed to splits.

| Six-deck mode | Hands including splits | Changed decisions | Net return |
|---|---:|---:|---:|
| Basic strategy | 1,027,825 | 0 | −0.355% |
| Passive Hi-Lo | 1,027,825 | 0 | −0.355% |
| Active Hi-Lo | 1,028,677 | 34,552 | −0.361% |

This example shows that the count affects play. To assess which strategy performs better, repeat both strategies across independent seeds and estimate uncertainty in the return difference. The current validation report covers basic strategy only.

## Play against the dealer

Run [blackjack.py](blackjack.py). The dealer shows one card. Type `h` to hit or `s` to stand. At 21 your turn ends automatically. After the result, enter `y` to play again or `n` to quit.

## Simulate basic strategy without counting

```sh
python basic_strategy.py --rounds 1000000 --seed 42
```

Omit the seed for a new shuffle sequence. The player follows the [multi-deck strategy chart](https://wizardofodds.com/games/blackjack/strategy/4-decks/) using the current hand and dealer upcard. The six decks stay in play until a round ends with 78 cards or fewer left. The dealer checks for blackjack and stands on soft 17. Players may double on any first two cards, including after splitting, and split to four hands. Split aces get one card each and cannot be split again. There is no surrender or insurance.

A natural blackjack pays 3 to 2. Split-hand 21 pays even money. Wins, losses and break-even rounds use the combined net result of all split hands. Return divides net units by initial rounds and includes doubles and splits. This is a separate simulation from the fixed-threshold game.

## Observe Hi-Lo on the same deals

```sh
python hi_lo_count.py --rounds 1000000 --seed 42
```

[hi_lo_count.py](hi_lo_count.py) measures an error-free [Hi-Lo count](https://wizardofodds.com/games/blackjack/card-counting/high-low/) alongside the six-deck player. With the same seed and rounds it reproduces the basic-strategy outcomes. Initial stakes stay at one unit and the player makes no count-based changes.

The running count starts at zero after every shuffle. Cards 2 through 6 add one, 7 through 9 add zero, and aces and ten-valued cards subtract one. The simulation assumes all cards become visible by settlement, including the dealer's hidden card after a player bust. Each round uses only cards observed in earlier rounds. True count divides the running count by the exact number of remaining decks.

The table groups returns by pre-deal true count. For example, the interval `[-1, 0)` includes −1 and excludes 0. Small groups can have wide uncertainty. To save one row per round, append `--csv observations.csv` using a new writable path. The file records shoe and round numbers, cards remaining, both counts, cards dealt, final hand count and net units.

## Play with count-dependent decisions

```sh
python hi_lo_strategy.py --rounds 1000000 --seed 42
```

[hi_lo_strategy.py](hi_lo_strategy.py) applies the 17 playing decisions from the [Illustrious 18](https://wizardofodds.com/games/blackjack/card-counting/high-low/) available under this game's rules. Insurance is disabled. The initial stake stays at one unit. Doubles and splits still change the total amount at risk.

The player updates the running count as cards become visible, excludes the dealer's hidden card until settlement and starts at zero after a shuffle. Each decision uses the unrounded count divided by the exact number of decks still in the shoe. The summary counts changes relative to basic strategy on hands the active player actually encountered. Different moves can consume different cards, so the same seed does not guarantee matching rounds between strategies.

## Compare fixed and variable stakes

```sh
python hi_lo_strategy_bet_sizing.py --both --rounds 1000000 --seed 42
```

This command reports all four variants. Omit `--both` to compare only the two players using Hi-Lo decisions. The original basic-strategy file remains the no-count control.

Each player runs once with two simultaneous ledgers. One records a single initial unit per round. The other uses an experimental pre-deal true count rounded down and bounded between one and four simulated units. Both use the same payouts, including doubles, splits and natural blackjacks. Only the active player uses the count for playing decisions. Neither ledger affects which cards are dealt.

Return is net units divided by total initial stakes. Extra stakes on doubles and splits affect net units only. Maximum drawdown is the largest drop in cumulative net units from an earlier peak, measured after each round. The simulation assumes unlimited funding and has no stopping rule. The schedule is a research assumption. One seed cannot establish profitability or an optimal schedule.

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

## Validate basic strategy and save a report

Run the nine baseline checks without starting a batch.

```sh
python validate_strategy.py --check-only
```

For a million rounds, run 20 independent simulations of 50,000 rounds each with seeds 1 through 20. These are the defaults. The script runs the checks first and stops if any fail or are skipped.

```sh
python validate_strategy.py --runs 20 --rounds 50000 --seed 1
```

The JSON report records the game rules, seeds, Python version, source hashes, individual results and totals. The approximate 95% confidence interval estimates uncertainty in the mean net return per original unit. It uses the variation across run averages and a Student's t critical value. Use at least two runs.

The script prints the saved path. It tries `results/` in the current directory first, then `BlackjackReports/` in your home directory if the first save fails. Use `--output results/my_run.json` to choose a new file explicitly. Explicit paths have no fallback and existing reports are never overwritten.

## Tests

```sh
python -m unittest -v
```

The standard suite checks game outcomes, Hi-Lo card values, shuffle resets, hidden-card handling, decision thresholds and agreement with basic strategy when deviations are disabled. Run the separate validation command above for additional baseline and reporting checks.

## License

[MIT](LICENSE)
