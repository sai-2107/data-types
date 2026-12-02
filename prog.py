
import json
import os
import random
import datetime
from collections import defaultdict

# ==========================================
# PERSONAL FINANCE MANAGEMENT SYSTEM
# ==========================================

DATA_FILE = "finance_data.json"


class FinanceManager:

    def __init__(self):
        self.data = self.load_data()
        self.current_user = None

    # --------------------------------------
    # DATA MANAGEMENT
    # --------------------------------------

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                print("Warning: Data file is corrupted.")

        return {"users": {}}

    def save_data(self):
        with open(DATA_FILE, "w") as file:
            json.dump(self.data, file, indent=4)

    # --------------------------------------
    # USER AUTHENTICATION
    # --------------------------------------

    def register(self):
        print("\n========== CREATE ACCOUNT ==========")

        username = input("Enter username: ").strip()

        if not username:
            print("Username cannot be empty.")
            return

        if username in self.data["users"]:
            print("Username already exists.")
            return

        password = input("Create password: ")

        if len(password) < 4:
            print("Password must contain at least 4 characters.")
            return

        self.data["users"][username] = {
            "password": password,
            "balance": 0.0,
            "budget": 0.0,
            "transactions": []
        }

        self.save_data()

        print("\nAccount created successfully!")

    def login(self):
        print("\n========== USER LOGIN ==========")

        username = input("Username: ").strip()
        password = input("Password: ")

        user = self.data["users"].get(username)

        if user and user["password"] == password:
            self.current_user = username
            print(f"\nWelcome back, {username}!")
            return True

        print("\nInvalid username or password.")
        return False

    # --------------------------------------
    # USER DATA ACCESS
    # --------------------------------------

    def get_user(self):
        return self.data["users"][self.current_user]

    # --------------------------------------
    # TRANSACTION MANAGEMENT
    # --------------------------------------

    def add_transaction(self, transaction_type):

        print("\n========== ADD TRANSACTION ==========")

        try:
            amount = float(input("Enter amount: "))

            if amount <= 0:
                print("Amount must be greater than zero.")
                return

        except ValueError:
            print("Please enter a valid amount.")
            return

        categories = [
            "Food",
            "Travel",
            "Education",
            "Shopping",
            "Entertainment",
            "Healthcare",
            "Bills",
            "Other"
        ]

        print("\nAvailable Categories:")

        for index, category in enumerate(categories, 1):
            print(f"{index}. {category}")

        try:
            choice = int(input("\nSelect category: "))

            if choice < 1 or choice > len(categories):
                print("Invalid category.")
                return

            category = categories[choice - 1]

        except ValueError:
            print("Invalid input.")
            return

        description = input("Enter description: ")

        user = self.get_user()

        transaction = {
            "type": transaction_type,
            "amount": amount,
            "category": category,
            "description": description,
            "date": datetime.datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        }

        user["transactions"].append(transaction)

        if transaction_type == "income":
            user["balance"] += amount
        else:
            if amount > user["balance"]:
                print("Warning: Expense exceeds current balance.")

            user["balance"] -= amount

        self.save_data()

        print("\nTransaction added successfully!")

    # --------------------------------------
    # VIEW BALANCE
    # --------------------------------------

    def show_balance(self):

        user = self.get_user()

        print("\n========== ACCOUNT BALANCE ==========")
        print(f"Username : {self.current_user}")
        print(f"Balance  : Rs. {user['balance']:.2f}")

    # --------------------------------------
    # TRANSACTION HISTORY
    # --------------------------------------

    def show_transactions(self):

        transactions = self.get_user()["transactions"]

        print("\n========== TRANSACTION HISTORY ==========")

        if not transactions:
            print("No transactions found.")
            return

        for index, transaction in enumerate(transactions, 1):

            print(f"\nTransaction #{index}")
            print("-" * 40)

            print("Type       :", transaction["type"].upper())
            print("Amount     :", transaction["amount"])
            print("Category   :", transaction["category"])
            print("Description:", transaction["description"])
            print("Date       :", transaction["date"])

    # --------------------------------------
    # CATEGORY ANALYSIS
    # --------------------------------------

    def category_analysis(self):

        transactions = self.get_user()["transactions"]

        expenses = defaultdict(float)

        for transaction in transactions:

            if transaction["type"] == "expense":
                expenses[transaction["category"]] += (
                    transaction["amount"]
                )

        print("\n========== EXPENSE ANALYSIS ==========")

        if not expenses:
            print("No expense records available.")
            return

        total = sum(expenses.values())

        for category, amount in expenses.items():

            percentage = (amount / total) * 100

            bar = "#" * int(percentage / 2)

            print(
                f"{category:15} "
                f"Rs.{amount:10.2f} "
                f"{percentage:6.2f}% {bar}"
            )

        print("-" * 50)
        print(f"Total Expenses: Rs. {total:.2f}")

    # --------------------------------------
    # MONTHLY REPORT
    # --------------------------------------

    def monthly_report(self):

        transactions = self.get_user()["transactions"]

        current_month = datetime.datetime.now().strftime("%Y-%m")

        income = 0
        expenses = 0

        for transaction in transactions:

            if transaction["date"].startswith(current_month):

                if transaction["type"] == "income":
                    income += transaction["amount"]

                elif transaction["type"] == "expense":
                    expenses += transaction["amount"]

        print("\n========== MONTHLY FINANCIAL REPORT ==========")

        print("Month          :", current_month)
        print(f"Total Income   : Rs. {income:.2f}")
        print(f"Total Expenses : Rs. {expenses:.2f}")
        print(f"Net Savings    : Rs. {income - expenses:.2f}")

    # --------------------------------------
    # BUDGET MANAGEMENT
    # --------------------------------------

    def set_budget(self):

        user = self.get_user()

        try:
            budget = float(input("\nEnter monthly budget: "))

            if budget <= 0:
                print("Budget must be positive.")
                return

            user["budget"] = budget

            self.save_data()

            print("Monthly budget updated successfully!")

        except ValueError:
            print("Invalid budget amount.")

    def check_budget(self):

        user = self.get_user()

        budget = user["budget"]

        if budget <= 0:
            print("No budget has been configured.")
            return

        current_month = datetime.datetime.now().strftime("%Y-%m")

        total_expenses = sum(
            transaction["amount"]
            for transaction in user["transactions"]
            if transaction["type"] == "expense"
            and transaction["date"].startswith(current_month)
        )

        remaining = budget - total_expenses

        print("\n========== BUDGET STATUS ==========")

        print(f"Monthly Budget : Rs. {budget:.2f}")
        print(f"Spent          : Rs. {total_expenses:.2f}")
        print(f"Remaining      : Rs. {remaining:.2f}")

        if remaining < 0:
            print("WARNING: You have exceeded your budget!")

        elif remaining < budget * 0.2:
            print("Alert: You have used over 80% of your budget.")

        else:
            print("You are within your budget.")

    # --------------------------------------
    # SEARCH TRANSACTIONS
    # --------------------------------------

    def search_transactions(self):

        keyword = input("\nEnter search keyword: ").lower()

        transactions = self.get_user()["transactions"]

        results = [
            transaction
            for transaction in transactions
            if keyword in transaction["description"].lower()
            or keyword in transaction["category"].lower()
        ]

        print("\n========== SEARCH RESULTS ==========")

        if not results:
            print("No matching transactions found.")
            return

        for transaction in results:

            print(
                f"{transaction['date']} | "
                f"{transaction['type']} | "
                f"Rs.{transaction['amount']:.2f} | "
                f"{transaction['category']} | "
                f"{transaction['description']}"
            )

    # --------------------------------------
    # DELETE TRANSACTION
    # --------------------------------------

    def delete_transaction(self):

        user = self.get_user()

        transactions = user["transactions"]

        if not transactions:
            print("No transactions to delete.")
            return

        self.show_transactions()

        try:
            index = int(
                input("\nEnter transaction number to delete: ")
            )

            if index < 1 or index > len(transactions):
                print("Invalid transaction number.")
                return

            transaction = transactions.pop(index - 1)

            if transaction["type"] == "income":
                user["balance"] -= transaction["amount"]
            else:
                user["balance"] += transaction["amount"]

            self.save_data()

            print("Transaction deleted successfully!")

        except ValueError:
           