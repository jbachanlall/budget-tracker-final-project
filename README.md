# Budget Tracker - Final Project

A command-line budget tracker written in Python, designed for a construction
worker who earns a salary and does freelance work on the side.

## Features

- Log income (Salary, Freelance) and expenses (Rent, Utilities, Groceries, Entertainment)
- View all transactions
- Calculate net balance (total income minus total expenses)
- Convert the balance to another currency using live exchange rates
- Input checking so bad entries do not crash the program

## How to run

1. Install Python 3
2. Install the requests library:

       pip install requests

3. Start the program:

       python main.py

## Project files

| File | Purpose |
|------|---------|
| `main.py` | The whole program: classes, menu and API call |
| `docs/Budget_Tracker_Outline.pdf` | My planning outline for the project |
| `README.md` | This file |

## How it works

- **Tuples** hold the fixed income and expense categories.
- **Transaction** class stores one record (amount, category, type, date).
- **BudgetManager** class holds a list of transactions and two sets
  (categories used and dates with activity, so there are no duplicates).
- **Menu** runs in a `while True` loop and exits with `break`.
- **API:** exchange rates come from the free Frankfurter API using the
  `requests` library. The JSON reply is read as a Python dictionary.




