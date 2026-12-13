import json
import unittest
from pathlib import Path
from sys import path
path.insert(0, str(Path(__file__).resolve().parents[1]))
from allocate import solve


class AllocationTests(unittest.TestCase):
    def test_capacity_and_value(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "example.json").read_text())
        result = solve(data)
        self.assertEqual(result["total_value"], 24)
        self.assertEqual(len({a["slot"] for a in result["allocations"]}), 3)
        self.assertLessEqual(result["group_counts"]["spin"], 2)


if __name__ == "__main__":
    unittest.main()
