import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from tracker import Expense, ExpenseTracker


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.tracker = ExpenseTracker(budget=1000)
        self.tracker.add(Expense("Lunch", 250, "FOOD"))
        self.tracker.add(Expense("Matatu", 100, "TRANSPORT"))
        self.tracker.add(Expense("Supper", 150, "FOOD"))

    def test_total_and_remaining(self):
        self.assertEqual(self.tracker.total(), 500)
        self.assertEqual(self.tracker.remaining(), 500)

    def test_by_category_sorted_biggest_first(self):
        totals = self.tracker.by_category()
        self.assertEqual(list(totals), ["FOOD", "TRANSPORT"])
        self.assertEqual(totals["FOOD"], 400)

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            Expense("Lunch", 0)
        with self.assertRaises(ValueError):
            Expense("  ", 100)
        with self.assertRaises(ValueError):
            Expense("Lunch", 100, "PIZZA")
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        with self.assertRaises(ValueError):
            Expense("Lunch", 100, date=tomorrow)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            self.tracker.save(path)
            loaded = ExpenseTracker.load(path)
        self.assertEqual(loaded.budget, 1000)
        self.assertEqual(loaded.total(), 500)


if __name__ == "__main__":
    unittest.main()
