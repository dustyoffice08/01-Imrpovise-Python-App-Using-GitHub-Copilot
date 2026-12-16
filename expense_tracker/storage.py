import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator

from expense_tracker.models import Expense


class ExpenseStore:
    """SQLite persistence for expenses and monthly budgets."""

    def __init__(self, db_path: str | Path = "expenses.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                    category TEXT NOT NULL,
                    expense_date TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT ''
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS budgets (
                    month TEXT PRIMARY KEY,
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0)
                )
                """
            )

    @staticmethod
    def _to_expense(row: sqlite3.Row) -> Expense:
        return Expense(
            id=row["id"],
            amount_cents=row["amount_cents"],
            category=row["category"],
            spent_on=date.fromisoformat(row["expense_date"]),
            description=row["description"],
        )

    def add_expense(
        self, amount_cents: int, category: str, spent_on: date, description: str
    ) -> Expense:
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO expenses (amount_cents, category, expense_date, description)
                VALUES (?, ?, ?, ?)
                """,
                (amount_cents, category, spent_on.isoformat(), description),
            )
            expense_id = cursor.lastrowid
        return Expense(expense_id, amount_cents, category, spent_on, description)

    def list_expenses(self) -> list[Expense]:
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT id, amount_cents, category, expense_date, description
                FROM expenses
                ORDER BY expense_date DESC, id DESC
                """
            ).fetchall()
        return [self._to_expense(row) for row in rows]

    def daily_total(self, spent_on: date) -> int:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT COALESCE(SUM(amount_cents), 0) FROM expenses WHERE expense_date = ?",
                (spent_on.isoformat(),),
            ).fetchone()
        return row[0]

    def monthly_total(self, month: str) -> int:
        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT COALESCE(SUM(amount_cents), 0)
                FROM expenses
                WHERE substr(expense_date, 1, 7) = ?
                """,
                (month,),
            ).fetchone()
        return row[0]

    def monthly_category_totals(self, month: str) -> dict[str, int]:
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT category, SUM(amount_cents) AS total
                FROM expenses
                WHERE substr(expense_date, 1, 7) = ?
                GROUP BY category
                ORDER BY category
                """,
                (month,),
            ).fetchall()
        return {row["category"]: row["total"] for row in rows}

    def set_budget(self, month: str, amount_cents: int) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO budgets (month, amount_cents)
                VALUES (?, ?)
                ON CONFLICT(month) DO UPDATE SET amount_cents = excluded.amount_cents
                """,
                (month, amount_cents),
            )

    def get_budget(self, month: str) -> int | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT amount_cents FROM budgets WHERE month = ?", (month,)
            ).fetchone()
        return row["amount_cents"] if row else None
