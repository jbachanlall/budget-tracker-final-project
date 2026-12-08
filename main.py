"""Budget Tracker for a construction worker.

Run with:  python main.py
Needs:     pip install requests
"""

from datetime import date

import requests

# ---------------------------------------------------------------------------
# Constants (tuples cannot be changed while the program runs)
# ---------------------------------------------------------------------------
INCOME_CATEGORIES = ("Salary", "Freelance")
EXPENSE_CATEGORIES = ("Rent", "Utilities", "Groceries", "Entertainment")

# Free API, no key needed. Format: .../rate/<from>/<to>
API_URL = "https://api.frankfurter.dev/v2/rate"


# ---------------------------------------------------------------------------
# Part 1: Transaction class (one record)
# ---------------------------------------------------------------------------
class Transaction:
    """Stores one income or expense record."""

    def __init__(self, amount, category, trans_type, trans_date):
        self.amount = amount
        self.category = category
        self.trans_type = trans_type  # "income" or "expense"
        self.trans_date = trans_date  # text like "2026-12-07"

    def __str__(self):
        return (f"{self.trans_date} | {self.trans_type:<7} | "
                f"{self.category:<13} | ${self.amount:,.2f}")


# ---------------------------------------------------------------------------
# Part 1 and 2: BudgetManager class (holds and manages all records)
# ---------------------------------------------------------------------------
class BudgetManager:
    """Keeps the list of transactions and does the calculations."""

    def __init__(self):
        self.transactions = []        # list of Transaction objects
        self.categories_used = set()  # set: no duplicate categories
        self.dates_used = set()       # set: unique days with activity

    def add_transaction(self, transaction):
        """Save a transaction and remember its category and date."""
        self.transactions.append(transaction)
        self.categories_used.add(transaction.category)
        self.dates_used.add(transaction.trans_date)

    def view_transactions(self):
        """Print every transaction, or a message if there are none."""
        if not self.transactions:
            print("\nNo transactions yet. Log one with option 1.")
            return

        print("\n--- All Transactions ---")
        for number, item in enumerate(self.transactions, start=1):
            print(f"{number}. {item}")

        # sorted() turns the set into an ordered list for printing
        print("\nCategories used:", ", ".join(sorted(self.categories_used)))
        print("Days with activity:", len(self.dates_used))

    def calculate_totals(self):
        """Return (total_income, total_expenses)."""
        total_income = 0
        total_expenses = 0
        for item in self.transactions:
            if item.trans_type == "income":
                total_income += item.amount
            else:
                total_expenses += item.amount
        return total_income, total_expenses

    def get_net_balance(self):
        """Total income minus total expenses."""
        total_income, total_expenses = self.calculate_totals()
        return total_income - total_expenses

    def convert_balance(self, currency_code):
        """Convert the net balance from USD using the live API.

        Returns (converted_amount, rate) or None if something went wrong.
        """
        url = f"{API_URL}/USD/{currency_code}"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()   # error for bad codes (404, etc.)
            data = response.json()        # JSON text -> Python dictionary
            rate = data["rate"]           # pull the rate out of the dict
        except requests.exceptions.RequestException:
            print("Could not reach the exchange rate service. "
                  "Check your internet and the currency code.")
            return None
        except (KeyError, ValueError):
            print("Got an unexpected reply from the service.")
            return None

        return self.get_net_balance() * rate, rate


# ---------------------------------------------------------------------------
# Part 3: input helpers (these stop bad input from crashing the program)
# ---------------------------------------------------------------------------
def get_amount():
    """Keep asking until the user types a positive number."""
    while True:
        text = input("Amount: $").strip()
        try:
            amount = float(text)
        except ValueError:
            print("Please enter a number, like 250 or 99.50.")
            continue
        if amount <= 0:
            print("Amount must be greater than zero.")
            continue
        return amount


def choose_from(options, label):
    """Show a numbered list and return the option the user picks."""
    while True:
        print(f"\nChoose {label}:")
        for number, name in enumerate(options, start=1):
            print(f"  {number}. {name}")
        choice = input("Number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return options[int(choice) - 1]
        print("Invalid choice. Pick a number from the list.")


def log_transaction(manager):
    """Menu option 1: ask for the details and add a transaction."""
    kind = choose_from(("income", "expense"), "the type")

    if kind == "income":
        category = choose_from(INCOME_CATEGORIES, "an income category")
    else:
        category = choose_from(EXPENSE_CATEGORIES, "an expense category")

    amount = get_amount()
    today = date.today().isoformat()  # e.g. "2026-12-07"

    manager.add_transaction(Transaction(amount, category, kind, today))
    print(f"Saved: {kind} of ${amount:,.2f} for {category}.")


def show_balance(manager):
    """Menu option 3: print income, expenses and net balance."""
    if not manager.transactions:
        print("\nNo transactions yet, so the balance is $0.00.")
        return
    income, expenses = manager.calculate_totals()
    print("\n--- Balance ---")
    print(f"Total income:   ${income:,.2f}")
    print(f"Total expenses: ${expenses:,.2f}")
    print(f"Net balance:    ${manager.get_net_balance():,.2f}")


def convert_currency(manager):
    """Menu option 4: convert the net balance to another currency."""
    if not manager.transactions:
        print("\nAdd some transactions first, then convert your balance.")
        return

    code = input("Currency code (for example EUR, MXN, CAD): ").strip().upper()
    if len(code) != 3 or not code.isalpha():
        print("A currency code is 3 letters, like EUR.")
        return

    result = manager.convert_balance(code)
    if result is not None:
        converted, rate = result
        print(f"\n1 USD = {rate} {code}")
        print(f"Your balance: {converted:,.2f} {code}")


# ---------------------------------------------------------------------------
# Part 3: main menu loop
# ---------------------------------------------------------------------------
def print_menu():
    print("\n=== Construction Worker Budget Tracker ===")
    print("1. Log a new transaction")
    print("2. View all transactions")
    print("3. Show net balance")
    print("4. Convert balance to another currency")
    print("5. Exit")


def main():
    manager = BudgetManager()

    while True:
        print_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            log_transaction(manager)
        elif choice == "2":
            manager.view_transactions()
        elif choice == "3":
            show_balance(manager)
        elif choice == "4":
            convert_currency(manager)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
