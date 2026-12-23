"""Run baseline checks, then record independent six-deck simulations."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import sys
import unittest
from unittest.mock import patch

import basic_strategy as game
import test_basic_strategy as original_tests


class RegressionTests(unittest.TestCase):
    def test_exact_shuffle_boundary(self):
        sizes = []

        def controlled_round(shoe):
            sizes.append(len(shoe))
            if len(shoe) == 312:
                self.assertEqual(Counter(shoe), Counter({**dict.fromkeys(range(1, 10), 24), 10: 96}))
            shoe.pop()
            return [0]

        with patch.object(game, "play_round", controlled_round):
            game.simulate(235, seed=7)
        self.assertEqual(sizes, list(range(312, 78, -1)) + [312])

    def test_cut_crossed_during_round(self):
        sizes = []

        def take_five(shoe):
            sizes.append(len(shoe))
            del shoe[-5:]
            return [0]

        with patch.object(game, "play_round", take_five):
            game.simulate(48, seed=7)
        self.assertEqual(sizes[-2:], [82, 312])

    def test_three_card_soft_hands(self):
        for up in range(1, 11):
            self.assertEqual(game.decide([1, 3, 5], up), "stand")
            self.assertEqual(game.decide([1, 2, 4], up), "hit")
        self.assertEqual(game.decide([1, 7], 2), "stand")
        self.assertEqual(game.score([1, 7, 9]), (17, False))

    def test_combined_split_results(self):
        with patch.object(game, "play_round", side_effect=[[1, -1], [1, -2], [-1, 2], [1.5]]):
            result = game.simulate(4, seed=1)
        self.assertEqual(result, Counter(wins=2, losses=1, even=1, hands=7, net=1.5))

    def test_split_aces_and_dealer_peek(self):
        for deal, expected in [
            ([1, 10, 1, 7, 1, 9], [-1, 1]),
            ([1, 6, 1, 10, 10, 10, 4], [1, 1]),
            ([8, 1, 8, 10], [-1]),
            ([5, 10, 6, 9, 2], [-2]),
        ]:
            shoe = deal[::-1]
            self.assertEqual(game.play_round(shoe), expected)
            self.assertFalse(shoe)

    def test_interval(self):
        stats = summarize([-0.01, 0, 0.01])
        self.assertAlmostEqual(stats["standard_error"], 0.01 / math.sqrt(3))
        low, high = stats["ci95"]
        self.assertAlmostEqual(high, 0.02484, places=5)
        self.assertAlmostEqual(low, -high)


def summarize(values):
    # Two-sided Student t critical values at 95%. Use the next lower
    # tabulated degrees of freedom between entries for a wider interval.
    critical = (0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365,
                2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131,
                2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069,
                2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042)
    df = len(values) - 1
    table = dict(enumerate(critical))
    table.update({39: 2.023, 49: 2.010, 60: 2.000, 100: 1.984, 200: 1.972, 500: 1.965})
    used = max(k for k in table if k <= df)
    mean = statistics.mean(values)
    se = statistics.stdev(values) / math.sqrt(len(values))
    margin = table[used] * se
    return {"mean_return": mean, "standard_error": se, "ci95": [mean - margin, mean + margin],
            "method": "Student t across independent run returns", "table_df": used,
            "critical_value": table[used]}


def run_checks():
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite([loader.loadTestsFromModule(original_tests),
                                loader.loadTestsFromTestCase(RegressionTests)])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit("Validation incomplete. No simulation performed.")
    return result.testsRun


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=20, help="Independent runs (minimum 2)")
    parser.add_argument("--rounds", type=int, default=50000, help="Rounds per run")
    parser.add_argument("--seed", type=int, default=1, help="First seed, increments by one")
    parser.add_argument("--output", type=Path, help="New JSON report path")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if args.runs < 2 or args.rounds < 1 or args.seed < 0:
        parser.error("Use at least two runs, positive rounds and a nonnegative seed.")
    checked = run_checks()
    if args.check_only:
        return
    start = datetime.now(timezone.utc)
    path = args.output or Path("results") / start.strftime("baseline_%Y%m%d_%H%M%S_%f.json")
    if path.exists():
        parser.error(f"Choose a new report path. File already exists: {path}")
    files = [Path(f) for f in (game.__file__, original_tests.__file__, __file__)]
    report = {
        "started_utc": start.isoformat(), "tests_passed": checked,
        "python": sys.version, "platform": platform.platform(),
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "rules": {"decks": len(game.SHOE) // 52, "cut_cards_remaining": game.CUT,
                  "strategy": "total-dependent basic strategy, no counting",
                  "dealer": "peek, stand on soft 17", "blackjack_profit": 1.5,
                  "max_hands": 4, "double": "two cards including after split",
                  "split_aces": "one card each, no resplit", "surrender": False,
                  "insurance": False},
        "rounds_per_run": args.rounds, "run_count": args.runs, "first_seed": args.seed,
        "total_rounds": args.rounds * args.runs, "runs": [],
    }
    totals = Counter()
    for i in range(args.runs):
        seed = args.seed + i
        stats = game.simulate(args.rounds, seed)
        if sum(stats[key] for key in ("wins", "losses", "even")) != args.rounds:
            raise RuntimeError("Round counts do not balance")
        totals.update(stats)
        report["runs"].append({"seed": seed, "return": stats["net"] / args.rounds,
                               **{k: stats[k] for k in ("wins", "losses", "even", "hands", "net")}})
        print(f"Run {i+1}/{args.runs}   seed {seed}   return {stats['net']/args.rounds:+.3%}", flush=True)
    summary = summarize([row["return"] for row in report["runs"]])
    report.update(totals=dict(totals), summary=summary, finished_utc=datetime.now(timezone.utc).isoformat())
    low, high = summary["ci95"]
    print(f"Rounds: {report['total_rounds']:,}   Hands: {totals['hands']:,}")
    print(f"Wins: {totals['wins']:,}   Losses: {totals['losses']:,}   Even: {totals['even']:,}")
    print(f"Mean net return per initial unit: {summary['mean_return']:+.3%}")
    print(f"Approximate 95% confidence interval: {low:+.3%} to {high:+.3%}")
    destinations = [path]
    if args.output is None:
        destinations.append(Path.home() / "BlackjackReports" / path.name)
    for destination in destinations:
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("x", encoding="utf-8") as output:
                json.dump(report, output, indent=2)
        except OSError as error:
            print(f"Could not save to {destination}: {error}", file=sys.stderr)
            continue
        print(f"Report: {destination.resolve()}")
        return
    print(json.dumps(report, indent=2))
    raise SystemExit("Report printed above because the file could not be saved.")


if __name__ == "__main__":
    main()
