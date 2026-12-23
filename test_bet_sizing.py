import unittest
from unittest.mock import patch

import basic_strategy
import hi_lo_strategy
import hi_lo_strategy_bet_sizing as sizing
from strategies.hi_lo import hi_lo_bet_sizing_only, hi_lo_both, hi_lo_moves_only


class SizingTests(unittest.TestCase):
    def test_variant_selection(self):
        basic = basic_strategy.simulate(5000, 42)
        moves, _ = hi_lo_moves_only.simulate(5000, 42)
        for module, control in [(hi_lo_bet_sizing_only, basic), (hi_lo_both, moves)]:
            sized = module.simulate(5000, 42)
            for key in ("hands", "wins", "losses", "even"):
                self.assertEqual(sized[key], control[key])
            self.assertGreater(sized["initial_units"], 5000)
            with patch.object(sizing, "initial_stake", return_value=1):
                self.assertEqual(module.simulate(5000, 42)["net"], control["net"])

    def test_schedule(self):
        self.assertEqual([sizing.initial_stake(n, 104) for n in (-5, 0, 3, 4, 6, 8, 20)],
                         [1, 1, 1, 2, 3, 4, 4])

    def test_payouts_and_drawdown(self):
        ledger = sizing.Ledger()
        ledger.settle(2, 1.5)
        ledger.settle(3, -2)
        ledger.settle(4, 1)
        self.assertEqual((ledger.initial_units, ledger.net, ledger.drawdown), (9, 1, 6))
        self.assertEqual(ledger.rate, 1 / 9)

    def test_stake_locked_before_deal_and_reset(self):
        # Two rounds per tiny shoe. Hard 13 against a dealer who busts,
        # then a natural. The next fresh shoe starts at the minimum again.
        deal = [7, 6, 6, 6, 10, 1, 8, 10, 9]
        for active in (False, True):
            with (patch.object(basic_strategy, "SHOE", deal[::-1]),
                  patch.object(basic_strategy, "CUT", 3),
                  patch.object(sizing.random.Random, "shuffle", lambda self, cards: None)):
                fixed, sized, _ = sizing.simulate(3, active=active)
            self.assertEqual((fixed.net, sized.net, sized.initial_units), (3.5, 8, 6))

    def test_matches_original_players(self):
        for active in (False, True):
            ref = (hi_lo_strategy.simulate(5000, 42)[0] if active
                   else basic_strategy.simulate(5000, 42))
            fixed, sized, stats = sizing.simulate(5000, 42, active)
            self.assertEqual(fixed.net, ref["net"])
            self.assertEqual(stats, {k: ref[k] for k in ("wins", "losses", "even", "hands")})
            self.assertGreater(sized.initial_units, fixed.initial_units)
            with patch.object(sizing, "initial_stake", return_value=1):
                flat, control, _ = sizing.simulate(5000, 42, active)
            self.assertEqual(flat, control)
