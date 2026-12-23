"""Run with python -m unittest -v."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import auto
import blackjack


class BlackjackTests(unittest.TestCase):
    def test_decks(self):
        deck = blackjack.new_deck()
        cards = [blackjack.random_card(deck) for _ in range(52)]
        self.assertEqual(len(set(cards)), 52)
        self.assertEqual(blackjack.new_deck()["of Hearts"], blackjack.card_nr)
        self.assertCountEqual([blackjack.hand_value([c]) if c[0] != "A" else 1
                               for c in cards], auto.DECK)

    def test_fixed_deals(self):
        # Player, dealer, player, dealer, followed by any hits in order.
        cases = [
            ([1, 1, 10, 10], [], "Tie", "Both have blackjack! Tie."),
            ([1, 7, 10, 7], [], "Player", "Blackjack! You win."),
            ([5, 1, 6, 10], [], "Dealer", "Dealer has blackjack. You lose."),
            ([1, 10, 1, 7, 5], ["hit", "s"], "Tie", "Tie."),
            ([10, 1, 7, 6], ["s"], "Tie", "Tie."),
            ([10, 1, 8, 1, 8], ["s"], "Dealer", "Dealer wins."),
            ([10, 8, 6, 8, 9], ["h"], "Dealer", "You bust. Dealer wins."),
            ([10, 9, 8, 7, 10], ["stand"], "Player", "Dealer busts. You win!"),
            ([10, 10, 5, 10, 6], ["h"], "Player", "You win!"),
            ([1, 9, 2, 9, 1, 9, 6], ["h", "h", "h", "s"], "Player", "You win!"),
        ]
        for ranks, answers, winner, message in cases:
            with self.subTest(ranks=ranks):
                deck = ranks[::-1]
                self.assertEqual(auto.play_round(deck, 17), winner)
                self.assertEqual(deck, [])
                cards = [("A" if rank == 1 else rank, "of Hearts") for rank in ranks]
                with (
                    patch.object(blackjack, "random_card", side_effect=cards) as draw,
                    patch.object(blackjack, "sleep_timer", 0),
                    patch("builtins.input", side_effect=answers),
                    redirect_stdout(StringIO()),
                ):
                    self.assertEqual(blackjack.play_round(), message)
                    self.assertEqual(draw.call_count, len(cards))

    def test_hidden_card(self):
        with redirect_stdout(StringIO()) as output:
            blackjack.print_status([(4, "of Clubs")], [(5, "of Hearts"), ("K", "of Clubs")])
        self.assertIn("[face down]", output.getvalue())
        self.assertNotIn("K of Clubs", output.getvalue())
        self.assertNotIn("(15)", output.getvalue())

    def test_threshold(self):
        self.assertEqual(auto.play_round([8, 6, 10, 10], 16), "Dealer")
        self.assertEqual(auto.play_round([5, 8, 6, 10, 10], 17), "Player")

    def test_simulation_counts(self):
        for threshold in range(1, 22):
            results = auto.simulate(100, threshold)
            self.assertEqual(sum(results.values()), 100)
            self.assertLessEqual(set(results), {"Player", "Dealer", "Tie"})

    def test_batch_summary(self):
        batches = [auto.Counter(Player=1, Dealer=3), auto.Counter(Player=3, Tie=1)]
        args = ["auto.py", "--simulations", "2", "--games", "4", "--hit", "16"]
        with (
            patch("sys.argv", args),
            patch.object(auto, "simulate", side_effect=batches) as simulate,
            redirect_stdout(StringIO()) as output,
        ):
            auto.main()
        self.assertEqual([call.args for call in simulate.call_args_list], [(4, 16)] * 2)
        for expected in ("Games: 8", "Average: 50.00%", "Minimum: 25.00%",
                         "Maximum: 75.00%", "Standard deviation: 25.00 percentage points"):
            self.assertIn(expected, output.getvalue())

    def test_invalid_settings(self):
        for games, threshold in [(0, 17), (1, 0), (1, 22)]:
            with self.assertRaises(ValueError):
                auto.simulate(games, threshold)
