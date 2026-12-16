import tempfile
import unittest
from datetime import date
from pathlib import Path

from expense_tracker.money import format_amount, parse_amount
from expense_tracker.service import ExpenseService
from expense_tracker.storage import ExpenseStore


class MoneyTests(unittest.TestCase):
    def test_parse_amount_converts_decimal_to_cents(self) -> None:
        self.assertEqual(parse_amount("12.34"), 1234)
        self.assertEqual(format_amount(1234), "$12.34")

    def test_parse_amount_rejects_invalid_values(self) -> None:
        for value in ("0", "-1", "1.001", "not money"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_amount(value)


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "expenses.db"
        self.store = ExpenseStore(db_path)
        self.service = ExpenseService(self.store)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_expenses_are_saved_and_summarized_by_day_month_and_category(self) -> None:
        self.service.add_expense(1250, "Food", date(2026, 6, 3), "Lunch")
        self.service.add_expense(3000, "Travel", date(2026, 6, 3), "Train")
        self.service.add_expense(500, "Food", date(2026, 7, 1), "Coffee")

        self.assertEqual(self.store.daily_total(date(2026, 6, 3)), 4250)
        self.assertEqual(self.store.monthly_total("2026-06"), 4250)
        self.assertEqual(
            self.store.monthly_category_totals("2026-06"),
            {"Food": 1250, "Travel": 3000},
        )
        self.assertEqual(len(self.store.list_expenses()), 3)

    def test_monthly_budget_persists_and_reports_remaining_balance(self) -> None:
        self.service.add_expense(2500, "Bills", date(2026, 6, 3))
        self.service.set_budget("2026-06", 10000)

        self.assertEqual(self.service.budget_balance("2026-06"), (10000, 7500))

        reopened_store = ExpenseStore(self.store.db_path)
        self.assertEqual(reopened_store.get_budget("2026-06"), 10000)

    def test_service_rejects_unknown_categories(self) -> None:
        with self.assertRaises(ValueError):
            self.service.add_expense(100, "Unknown", date(2026, 6, 3))


if __name__ == "__main__":
    unittest.main()
