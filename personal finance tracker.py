# to the personal manager
# my name is k.vamsi sathwik and this project is about the finance system
print("=" * 60)
print("          PERSONAL FINANCE TRACKER")
print("=" * 60)

# ==============================
# IMPORT REQUIRED MODULES
# ==============================
import json
import csv
import os
from datetime import datetime
from collections import defaultdict

# ==============================
# FILE PATH CONFIGURATION
# ==============================
DATA_FILE = "expenses.json"
BACKUP_FILE = "backup.json"
CSV_FILE = "expenses.csv"

# ==============================
# STEP 1: EXPENSE CLASS
# ==============================
class Expense:
    """
    Represents a single expense entry
    """
    def __init__(self, date, amount, category, description):
        self.date = self.validate_date(date)
        self.amount = self.validate_amount(amount)
        self.category = category.strip()
        self.description = description.strip()

    # Validate date format
    def validate_date(self, date):
        try:
            return datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")

    # Validate amount (must be positive)
    def validate_amount(self, amount):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Amount must be positive")
        return amount

    # Convert object to dictionary for storage
    def to_dict(self):
        return {
            "date": str(self.date),
            "amount": self.amount,
            "category": self.category,
            "description": self.description
        }

# ==============================
# STEP 2: EXPENSE MANAGER CLASS
# ==============================
class ExpenseManager:
    """
    Handles list of expenses
    """
    def __init__(self):
        self.expenses = []

    # Add new expense
    def add_expense(self, expense):
        self.expenses.append(expense)

    # Remove expense by index
    def remove_expense(self, index):
        try:
            del self.expenses[index]
        except IndexError:
            print("Invalid index!")

    # Search by keyword
    def search(self, keyword):
        return [e for e in self.expenses if keyword.lower() in e.description.lower()]

    # Filter by category
    def filter_by_category(self, category):
        return [e for e in self.expenses if e.category.lower() == category.lower()]

# ==============================
# STEP 3: FILE HANDLING FUNCTIONS
# ==============================

# Save data to JSON
def save_to_json(expenses):
    try:
        with open(DATA_FILE, "w") as f:
            json.dump([e.to_dict() for e in expenses], f, indent=4)
    except Exception as e:
        print("Error saving file:", e)

# Load data from JSON
def load_from_json():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("File corrupted! Recovering from backup...")
        return recover_backup()
    except Exception as e:
        print("Error loading file:", e)
        return []

# Backup data
def backup_data():
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as src, open(BACKUP_FILE, "w") as dst:
                dst.write(src.read())
    except Exception as e:
        print("Backup failed:", e)

# Recover from backup
def recover_backup():
    try:
        with open(BACKUP_FILE, "r") as f:
            return json.load(f)
    except Exception:
        print("Backup recovery failed.")
        return []

# Export data to CSV
def export_to_csv(expenses):
    try:
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["date", "amount", "category", "description"])
            writer.writeheader()
            for e in expenses:
                writer.writerow(e.to_dict())
        print("Exported to CSV successfully!")
    except Exception as e:
        print("CSV export error:", e)

# ==============================
# STEP 4: REPORT FUNCTIONS
# ==============================

# Category-wise summary
def category_summary(expenses):
    summary = defaultdict(float)
    for e in expenses:
        summary[e.category] += e.amount
    return summary

# Monthly summary
def monthly_summary(expenses):
    summary = defaultdict(float)
    for e in expenses:
        month = str(e.date)[:7]
        summary[month] += e.amount
    return summary

# Simple text visualization (bar chart)
def print_bar_chart(data):
    print("\n--- Expense Chart ---")
    for key, value in data.items():
        print(f"{key}: {'#' * int(value // 10)} ({value})")

# ==============================
# STEP 5: USER MENU SYSTEM
# ==============================

def menu():
    print("\n====== EXPENSE TRACKER ======")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Search Expenses")
    print("4. Filter by Category")
    print("5. Reports")
    print("6. Export to CSV")
    print("7. Exit")

# ==============================
# STEP 6: MAIN APPLICATION LOGIC
# ==============================

def main():
    manager = ExpenseManager()

    # Load existing data
    data = load_from_json()
    for d in data:
        try:
            manager.add_expense(Expense(**d))
        except Exception:
            continue  # Skip invalid entries

    while True:
        menu()
        choice = input("Enter choice: ")

        try:
            # ADD EXPENSE
            if choice == "1":
                date = input("Date (YYYY-MM-DD): ")
                amount = input("Amount: ")
                category = input("Category: ")
                description = input("Description: ")

                expense = Expense(date, amount, category, description)
                manager.add_expense(expense)

                backup_data()
                save_to_json(manager.expenses)

                print("Expense added successfully!")

            # VIEW ALL EXPENSES
            elif choice == "2":
                for i, e in enumerate(manager.expenses):
                    print(i, e.to_dict())

            # SEARCH
            elif choice == "3":
                keyword = input("Enter keyword: ")
                results = manager.search(keyword)
                for e in results:
                    print(e.to_dict())

            # FILTER
            elif choice == "4":
                category = input("Enter category: ")
                results = manager.filter_by_category(category)
                for e in results:
                    print(e.to_dict())

            # REPORTS
            elif choice == "5":
                print("\n1. Category Summary")
                print("2. Monthly Summary")
                opt = input("Choose: ")

                if opt == "1":
                    data = category_summary(manager.expenses)
                    print_bar_chart(data)
                elif opt == "2":
                    data = monthly_summary(manager.expenses)
                    print_bar_chart(data)

            # EXPORT CSV
            elif choice == "6":
                export_to_csv(manager.expenses)

            # EXIT
            elif choice == "7":
                print("Goodbye!")
                break

            else:
                print("Invalid choice!")

        except Exception as e:
            print("Error:", e)

# ==============================
# PROGRAM ENTRY POINT
# ==============================
if __name__ == "__main__":
    main()