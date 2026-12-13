import json
import unittest
from pathlib import Path
from sys import path
path.insert(0, str(Path(__file__).resolve().parents[1]))
from allocate import solve
from milp import solve_milp


class MilpTests(unittest.TestCase):
    def test_priority_and_fairness(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "example.json").read_text())
        fast, exact = solve_milp(data), solve(data)
        self.assertEqual(fast["total_value"], exact["total_value"])
        self.assertEqual(max(fast["group_counts"].values()) - min(fast["group_counts"].values()),
                         max(exact["group_counts"].values()) - min(exact["group_counts"].values()))


if __name__ == "__main__":
    unittest.main()
