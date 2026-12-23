import unittest
from unittest.mock import patch

import basic_strategy as game
import hi_lo_strategy as active
from hi_lo_count import Shoe, tag


def action(hand, up, count, split=True):
    return active.adjust(hand, up, split, count, game.decide(hand, up, split))


class ActiveTests(unittest.TestCase):
    def test_decision_boundaries(self):
        for hand, up, threshold, low, high in [
            ([10, 6], 10, 0, "hit", "stand"),
            ([10, 2], 5, -2, "hit", "stand"),
            ([5, 5], 10, 4, "hit", "double"),
            ([10, 10], 6, 4, "stand", "split"),
        ]:
            self.assertEqual(action(hand, up, threshold - 0.01), low)
            self.assertEqual(action(hand, up, threshold), high)
        self.assertEqual(action([2, 3, 5], 10, 6), "hit")
        self.assertEqual(action([8, 8], 10, 6), "split")
        self.assertEqual(action([10, 10], 6, 8, False), "stand")
        self.assertEqual(action([1, 5], 10, 6), "hit")

    def test_hidden_card_and_live_draw(self):
        for hole in (2, 10):
            player = active.Player()
            # 11 vs 10 doubles, so instead start with hard 8, hit to 16.
            deal = [4, 10, 4, hole, 8, 10]
            shoe = Shoe([9] * 100 + deal[::-1])
            with patch.object(active, "adjust", wraps=active.adjust) as spy:
                player.play(shoe)
            self.assertEqual(spy.call_count, 2)
            self.assertAlmostEqual(spy.call_args_list[0].args[3], 52 / 102)
            self.assertAlmostEqual(spy.call_args_list[1].args[3], 52 / 101)
            self.assertEqual(player.changes["hit", "stand"], 1)
            self.assertEqual(player.running, sum(map(tag, shoe.draws)))

    def test_count_after_every_round(self):
        import random
        rng = random.Random(12)
        player = active.Player()
        for _ in range(50):
            shoe = Shoe(game.SHOE)
            rng.shuffle(shoe)
            player.running = 0
            while len(shoe) > game.CUT:
                player.play(shoe)
                self.assertEqual(player.running, -sum(map(tag, shoe)))

    def test_disabled_deviations_match_baseline(self):
        with patch.object(active, "adjust", side_effect=lambda h, u, s, t, b: b):
            stats, changes = active.simulate(3000, 42)
        self.assertEqual(stats, game.simulate(3000, 42))
        self.assertFalse(changes)
        self.assertTrue(active.simulate(3000, 42)[1])
