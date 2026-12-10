from datetime import date
import requests

# Fixed category tuples so they cannot be changed while running
INCOME_CATEGORIES = ("Salary", "Side Job")
EXPENSE_CATEGORIES = ("Rent", "Utilities", "Groceries", "Entertainment")

# Free Frankfurter API endpoint (no API key needed)
API_URL = "https://api.frankfurter.dev/v2/rate"


class Transaction:
    # Stores a single income or expense record
    def __init__(self, amount, category, trans_type, trans_date):
        self.amount = amount
        self.category = category
        self.trans_type = trans_type
        self.trans_date = trans_date

    def __str__(self):
        return f"{self.trans_date} | {self.trans_type} | {self.category} | ${self.amount:.2f}"


class BudgetManager:
    # Holds all transactions and tracks unique categories and dates
    def __init__(self):
        self.transactions = []
        self.categories_used = set()
        self.dates_used = set()

    def add_transaction(self, transaction):
        self.transactions.append(transaction)
        self.categories_used.add(transaction.category)
        self.dates_used.add(transaction.trans_date)

    def view_transactions(self):
        if len(self.transactions) == 0:
            print("\nNo transactions yet. Log one with option 1.")
            return

        print("\n--- All Transactions ---")
        for i, item in enumerate(self.transactions, 1):
            print(f"{i}. {item}")

        print("\nCategories used:", ", ".join(sorted(self.categories_used)))
        print("Days with activity:", len(self.dates_used))

    def calculate_totals(self):
        total_income = 0
        total_expenses = 0
        for item in self.transactions:
            if item.trans_type == "income":
                total_income += item.amount
            else:
                total_expenses += item.amount
        return total_income, total_expenses

    def get_net_balance(self):
        total_income, total_expenses = self.calculate_totals()
        return total_income - total_expenses

    def convert_balance(self, currency_code):
        # Call Frankfurter API and parse JSON response into a dictionary
        url = f"{API_URL}/USD/{currency_code}"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            rate = data["rate"]
            return self.get_net_balance() * rate, rate
        except requests.exceptions.RequestException:
            print("Could not reach the exchange rate service. Check your internet or currency code.")
            return None
        except (KeyError, ValueError):
            print("Unexpected response from the exchange rate API.")
            return None


def pick_category(options):
    # Loop until the user enters a valid category number
    while True:
        for i, name in enumerate(options, 1):
            print(f"  {i}. {name}")
        choice = input("Number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return options[int(choice) - 1]
        print("Invalid choice. Pick a number from the list.")


def main():
    manager = BudgetManager()

    while True:
        print("\n=== Construction Worker Budget Tracker ===")
        print("1. Log a new transaction")
        print("2. View all transactions")
        print("3. Show net balance")
        print("4. Convert balance to another currency")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            trans_type = input("Type (income or expense): ").strip().lower()
            if trans_type not in ("income", "expense"):
                print("Invalid type. Enter 'income' or 'expense'.")
                continue

            if trans_type == "income":
                print("\nChoose an income category:")
                category = pick_category(INCOME_CATEGORIES)
            else:
                print("\nChoose an expense category:")
                category = pick_category(EXPENSE_CATEGORIES)

            # Loop until user enters a positive number
            while True:
                try:
                    amount = float(input("Amount: $"))
                    if amount <= 0:
                        print("Amount must be greater than zero.")
                        continue
                    break
                except ValueError:
                    print("Please enter a valid number.")

            today = str(date.today())
            manager.add_transaction(Transaction(amount, category, trans_type, today))
            print(f"Saved: {trans_type} of ${amount:.2f} for {category}.")

        elif choice == "2":
            manager.view_transactions()

        elif choice == "3":
            if len(manager.transactions) == 0:
                print("\nNo transactions yet, so the balance is $0.00.")
            else:
                income, expenses = manager.calculate_totals()
                print("\n--- Balance ---")
                print(f"Total income:   ${income:.2f}")
                print(f"Total expenses: ${expenses:.2f}")
                print(f"Net balance:    ${manager.get_net_balance():.2f}")

        elif choice == "4":
            if len(manager.transactions) == 0:
                print("\nAdd some transactions first, then convert your balance.")
                continue

            code = input("Currency code (for example EUR, MXN, CAD): ").strip().upper()
            if len(code) != 3 or not code.isalpha():
                print("A currency code must be 3 letters, like EUR.")
                continue

            result = manager.convert_balance(code)
            if result is not None:
                converted, rate = result
                print(f"\n1 USD = {rate} {code}")
                print(f"Your balance: {converted:.2f} {code}")

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
