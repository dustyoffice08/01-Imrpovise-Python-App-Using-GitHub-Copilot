# Personal Expense Tracker

A beginner-friendly command-line application for students and working
professionals to record expenses, review spending, and manage monthly budgets.
Data is stored locally in a SQLite database (`expenses.db`), which is created
the first time the app runs.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Run the application

From the project directory, run:

```bash
python main.py
```

Choose a menu option to add or view expenses, see daily and monthly totals,
review monthly spending by category, set a monthly budget, or check the
remaining budget. Expense amounts accept up to two decimal places. Dates use
`YYYY-MM-DD`; budget and report months use `YYYY-MM`.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

The tests use temporary databases, so they do not change your personal
`expenses.db` data.

## Project structure

```text
main.py                    Application entry point
expense_tracker/
  cli.py                   Interactive command-line menu and prompts
  models.py                Expense data model and supported categories
  money.py                 Safe currency parsing and formatting
  service.py               Application rules and validation
  storage.py               SQLite database operations
tests/
  test_expense_tracker.py  Unit tests using temporary database files
```

## Build it step by step with GitHub Copilot

1. Start with the requirements: capture the expense fields, categories,
   summary calculations, budget behavior, and local persistence.
2. Ask Copilot to propose a small Python package structure and explain how
   each module supports one responsibility.
3. Implement and test currency handling, then the SQLite storage layer.
4. Add application validation and the command-line menu, keeping calculations
   separate from prompts and database code.
5. Run the tests after each step; then manually run `python main.py` and try
   adding an expense, viewing the summary, and setting a budget.
6. Ask Copilot to review changes for correctness and readability, and verify
   its suggestions by running the tests again.
