import csv
import io
import unittest
from unittest.mock import patch

import basic_strategy
import hi_lo_count as hi_lo


class HiLoTests(unittest.TestCase):
    def test_tags_and_balance(self):
        self.assertEqual(list(map(hi_lo.tag, range(1, 11))), [-1, 1, 1, 1, 1, 1, 0, 0, 0, -1])
        self.assertEqual(sum(map(hi_lo.tag, basic_strategy.SHOE)), 0)

    def test_predeal_and_reset(self):
        # Two rounds per shoe. The first is a natural against 2 and 10.
        deal = [1, 2, 10, 10, 10, 7, 7, 10]
        with (patch.object(basic_strategy, "SHOE", deal[::-1]),
              patch.object(basic_strategy, "CUT", 3),
              patch.object(hi_lo.random.Random, "shuffle", lambda self, cards: None)):
            rows = list(hi_lo.observe(3))
        self.assertEqual([r.shoe_id for r in rows], [1, 1, 2])
        self.assertEqual([r.running_count for r in rows], [0, -2, 0])
        self.assertEqual(rows[1].true_count, -2 * 52 / 4)

    def test_split_and_double_draws(self):
        deal = [8, 6, 8, 10, 3, 10, 9, 4, 10, 7, 7, 10]
        with (patch.object(basic_strategy, "SHOE", deal[::-1]),
              patch.object(basic_strategy, "CUT", 3),
              patch.object(hi_lo.random.Random, "shuffle", lambda self, cards: None)):
            first, second = hi_lo.observe(2)
        self.assertEqual((first.dealt, first.hands, first.net), (8, 2, 1))
        self.assertEqual(second.running_count, 1)

    def test_same_deals_and_totals(self):
        for seed in (1, 42, 101):
            stats, counts, returns = hi_lo.simulate(5000, seed)
            self.assertEqual(stats, basic_strategy.simulate(5000, seed))
            self.assertEqual(sum(counts.values()), 5000)
            self.assertEqual(sum(returns.values()), stats["net"])

    def test_export_and_fractional_count(self):
        output = io.StringIO()
        hi_lo.simulate(100, 42, output)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))
        self.assertEqual(len(rows), 100)
        for row in rows:
            self.assertAlmostEqual(float(row["true_count"]),
                                   int(row["running_count"]) * 52 / int(row["remaining"]))
