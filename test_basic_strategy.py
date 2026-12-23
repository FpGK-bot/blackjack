import unittest

from basic_strategy import SHOE, decide, play_round, simulate


class BasicStrategyTests(unittest.TestCase):
    def test_upcard_chart(self):
        # Columns are 2 through 10, then ace. P denotes split.
        rows = [
            ([4, 5], "HDDDDHHHHH"),
            ([5, 5], "DDDDDDDDHH"),
            ([5, 6], "DDDDDDDDDH"),
            ([10, 2], "HHSSSHHHHH"),
            ([10, 6], "SSSSSHHHHH"),
            ([1, 2], "HHHDDHHHHH"),
            ([1, 5], "HHDDDHHHHH"),
            ([1, 6], "HDDDDHHHHH"),
            ([1, 7], "SDDDDSSHHH"),
            ([1, 1, 6], "SSSSSSSHHH"),
            ([2, 2], "PPPPPPHHHH"),
            ([3, 3], "PPPPPPHHHH"),
            ([4, 4], "HHHPPHHHHH"),
            ([6, 6], "PPPPPHHHHH"),
            ([7, 7], "PPPPPPHHHH"),
            ([8, 8], "PPPPPPPPPP"),
            ([9, 9], "PPPPPSPPSS"),
            ([10, 10], "SSSSSSSSSS"),
            ([1, 1], "PPPPPPPPPP"),
        ]
        codes = {"hit": "H", "stand": "S", "split": "P", "double": "D"}
        for hand, row in rows:
            with self.subTest(hand=hand):
                self.assertEqual("".join(codes[decide(hand, up)] for up in
                                         (2, 3, 4, 5, 6, 7, 8, 9, 10, 1)), row)
        self.assertEqual(decide([8, 8], 10, can_split=False), "hit")

    def test_settlement(self):
        for deal, payouts in [
            ([1, 9, 10, 10], [1.5]),
            ([1, 1, 10, 10], [0]),
            ([8, 10, 8, 1], [-1]),
            ([10, 1, 7, 6], [0]),
            ([5, 6, 6, 10, 10, 10], [2]),
            ([1, 6, 1, 10, 10, 1, 4], [1, -1]),
            ([8, 6, 8, 10, 3, 10, 10, 4], [2, -1]),
            ([8, 6, 8, 10, 8, 8, 8, 10, 10, 10, 10], [1, 1, 1, 1]),
        ]:
            with self.subTest(deal=deal):
                shoe = deal[::-1]
                self.assertEqual(play_round(shoe), payouts)
                self.assertFalse(shoe)

    def test_repeatable(self):
        self.assertEqual(len(SHOE), 312)
        stats = simulate(1000, 42)
        self.assertEqual(stats, simulate(1000, 42))
        self.assertEqual(stats["wins"] + stats["losses"] + stats["even"], 1000)
