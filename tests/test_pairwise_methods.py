"""Checks for the methodological errors that would change a published ranking."""

import unittest

from pairwise_methods import (bh_adjust, binomial_summary, count_wins,
                              fit_bradley_terry, predict_win, resolve_vote,
                              resolve_votes)


class PairwiseMethodsTests(unittest.TestCase):
    def test_ambiguous_vote_and_duplicate_are_auditable(self):
        base = {"item_a": 1, "item_b": 2}
        self.assertEqual(resolve_vote({**base, "winner": [1, 2]}).status, "draw")
        self.assertEqual(resolve_vote({**base, "winner": [1, 1]}).status, "deduplicated")
        self.assertEqual(resolve_vote({**base, "winner": [1, 99]}).status, "excluded")
        self.assertEqual(resolve_vote({**base, "winner": [1, 99]}, repair=True).status, "repaired")
        votes = resolve_votes([{**base, "winner": [1, 1]}])
        self.assertEqual(count_wins(votes), {1: (1, 1), 2: (0, 1)})

    def test_exact_p_value_keeps_fractional_precision(self):
        votes = resolve_votes([{"item_a": 1, "item_b": 2, "winner": 1} for _ in range(10)])
        result = binomial_summary(votes)
        self.assertAlmostEqual(result[0]["p_value"], 0.001953125)
        self.assertNotEqual(result[0]["p_value"], 0)
        self.assertTrue(all(row["significant_bh"] for row in result))

    def test_bh_is_step_up_and_restores_original_order(self):
        adjusted = bh_adjust([0.01, 0.04, 0.03, 0.2])
        for observed, expected in zip(adjusted, [0.04, 0.0533333333, 0.0533333333, 0.2]):
            self.assertAlmostEqual(observed, expected)
        # The rank-2 raw threshold fails, while rank 3 passes: BH keeps the prefix.
        step_up = bh_adjust([0.01, 0.04, 0.035])
        self.assertTrue(all(value <= 0.05 for value in step_up))
        self.assertEqual(bh_adjust([]), [])

    def test_indirect_bradley_terry_prediction(self):
        rows = ([{"item_a": 1, "item_b": 2, "winner": 1} for _ in range(8)]
                + [{"item_a": 1, "item_b": 2, "winner": 2} for _ in range(2)]
                + [{"item_a": 2, "item_b": 3, "winner": 2} for _ in range(8)]
                + [{"item_a": 2, "item_b": 3, "winner": 3} for _ in range(2)])
        abilities = fit_bradley_terry(resolve_votes(rows))
        self.assertGreater(abilities[1], abilities[2])
        self.assertGreater(abilities[2], abilities[3])
        self.assertGreater(predict_win(abilities, 1, 3), 0.5)
        self.assertAlmostEqual(sum(abilities.values()), 0, places=7)

    def test_disconnected_pairs_are_rejected(self):
        votes = resolve_votes([{"item_a": 1, "item_b": 2, "winner": 1},
                               {"item_a": 3, "item_b": 4, "winner": 3}])
        with self.assertRaises(ValueError):
            fit_bradley_terry(votes)

    def test_repair_does_not_modify_input(self):
        rows = [{"item_a": 1, "item_b": 2, "winner": [1, 99]}]
        resolve_votes(rows, repair=True)
        self.assertEqual(rows[0]["winner"], [1, 99])


if __name__ == "__main__":
    unittest.main()
