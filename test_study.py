import json
from pathlib import Path
import unittest
from study import validate, metrics, rank, evaluate


class Retrieval(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path(__file__).with_name("features.json").read_text())

    def test_hand_calculated_average_precision(self):
        self.assertEqual(metrics([False, True, True, False, False]), (0, .4, (.5+2/3)/2))

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            validate(self.rows + self.rows[:1])

    def test_nonfinite(self):
        self.rows[0]["colour"][1] = float("nan")
        with self.assertRaises(ValueError):
            validate(self.rows)

    def test_ties_ignore_labels(self):
        gallery = [dict(colour=[1]*3, id=i) for i in [4, 2]]
        self.assertEqual(rank(self.rows[0], gallery, ["colour"])[0]["id"], 2)

    def test_permutation(self):
        self.assertEqual(evaluate(self.rows), evaluate(self.rows[::-1]))
