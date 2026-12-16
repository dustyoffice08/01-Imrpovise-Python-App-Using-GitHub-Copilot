from datetime import date

from expense_tracker.models import CATEGORIES, Expense
from expense_tracker.storage import ExpenseStore


class ExpenseService:
    """Application rules shared by the interface and persistence layer."""

    def __init__(self, store: ExpenseStore) -> None:
        self.store = store

    def add_expense(
        self, amount_cents: int, category: str, spent_on: date, description: str = ""
    ) -> Expense:
        if amount_cents <= 0:
            raise ValueError("Amount must be greater than zero.")
        if category not in CATEGORIES:
            raise ValueError(f"Choose a category from: {', '.join(CATEGORIES)}.")
        if not isinstance(spent_on, date):
            raise ValueError("Expense date must be a valid date.")
        return self.store.add_expense(
            amount_cents, category, spent_on, description.strip()
        )

    def set_budget(self, month: str, amount_cents: int) -> None:
        if amount_cents <= 0:
            raise ValueError("Budget must be greater than zero.")
        self.store.set_budget(month, amount_cents)

    def budget_balance(self, month: str) -> tuple[int | None, int]:
        budget = self.store.get_budget(month)
        spent = self.store.monthly_total(month)
        return budget, (budget - spent) if budget is not None else 0
