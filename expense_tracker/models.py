from dataclasses import dataclass
from datetime import date


CATEGORIES = ("Food", "Travel", "Shopping", "Bills", "Other")


@dataclass(frozen=True)
class Expense:
    id: int
    amount_cents: int
    category: str
    spent_on: date
    description: str
