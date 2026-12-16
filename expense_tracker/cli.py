from datetime import date, datetime
from pathlib import Path

from expense_tracker.models import CATEGORIES
from expense_tracker.money import format_amount, parse_amount
from expense_tracker.service import ExpenseService
from expense_tracker.storage import ExpenseStore


def _prompt_date() -> date:
    value = input(f"Date (YYYY-MM-DD, blank for {date.today().isoformat()}): ").strip()
    if not value:
        return date.today()
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError("Use a valid date in YYYY-MM-DD format.") from error


def _prompt_month() -> str:
    default_month = date.today().strftime("%Y-%m")
    value = input(f"Month (YYYY-MM, blank for {default_month}): ").strip()
    value = value or default_month
    try:
        parsed = datetime.strptime(value, "%Y-%m")
    except ValueError as error:
        raise ValueError("Use a valid month in YYYY-MM format.") from error
    if parsed.strftime("%Y-%m") != value:
        raise ValueError("Use a valid month in YYYY-MM format.")
    return value


def _add_expense(service: ExpenseService) -> None:
    amount = parse_amount(input("Amount: "))
    print(f"Categories: {', '.join(CATEGORIES)}")
    category = input("Category: ").strip().casefold()
    category_by_key = {item.casefold(): item for item in CATEGORIES}
    if category not in category_by_key:
        raise ValueError(f"Choose a category from: {', '.join(CATEGORIES)}.")
    spent_on = _prompt_date()
    description = input("Description (optional): ")
    expense = service.add_expense(
        amount, category_by_key[category], spent_on, description
    )
    print(f"Saved expense #{expense.id}.")


def _list_expenses(service: ExpenseService) -> None:
    expenses = service.store.list_expenses()
    if not expenses:
        print("No expenses recorded yet.")
        return
    print("\nDate       Amount    Category   Description")
    print("-" * 60)
    for expense in expenses:
        print(
            f"{expense.spent_on.isoformat()}  "
            f"{format_amount(expense.amount_cents):>8}  "
            f"{expense.category:<10} {expense.description}"
        )


def _show_summary(service: ExpenseService) -> None:
    spent_on = _prompt_date()
    month = _prompt_month()
    print(f"\nSpending on {spent_on.isoformat()}: "
          f"{format_amount(service.store.daily_total(spent_on))}")
    print(f"Spending in {month}: "
          f"{format_amount(service.store.monthly_total(month))}")
    category_totals = service.store.monthly_category_totals(month)
    if category_totals:
        print("By category:")
        for category, total in category_totals.items():
            print(f"  {category}: {format_amount(total)}")


def _set_budget(service: ExpenseService) -> None:
    month = _prompt_month()
    amount = parse_amount(input("Monthly budget: "))
    service.set_budget(month, amount)
    print(f"Budget for {month} set to {format_amount(amount)}.")


def _show_budget(service: ExpenseService) -> None:
    month = _prompt_month()
    budget, remaining = service.budget_balance(month)
    if budget is None:
        print(f"No budget is set for {month}.")
        return
    spent = service.store.monthly_total(month)
    print(f"Budget:    {format_amount(budget)}")
    print(f"Spent:     {format_amount(spent)}")
    print(f"Remaining: {format_amount(remaining)}")
    if remaining < 0:
        print(f"Over budget by {format_amount(-remaining)}.")


def run(db_path: str | Path = "expenses.db") -> None:
    service = ExpenseService(ExpenseStore(db_path))
    actions = {
        "1": ("Add expense", lambda: _add_expense(service)),
        "2": ("View expenses", lambda: _list_expenses(service)),
        "3": ("Spending summary", lambda: _show_summary(service)),
        "4": ("Set monthly budget", lambda: _set_budget(service)),
        "5": ("View budget", lambda: _show_budget(service)),
    }

    while True:
        print(
            "\nPersonal Expense Tracker\n"
            "1. Add expense\n"
            "2. View expenses\n"
            "3. Spending summary\n"
            "4. Set monthly budget\n"
            "5. View budget\n"
            "6. Exit"
        )
        choice = input("Choose an option: ").strip()
        if choice == "6":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from 1 to 6.")
            continue
        try:
            action[1]()
        except ValueError as error:
            print(f"Invalid input: {error}")
