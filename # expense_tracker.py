# expense_tracker.py
# A tiny parent->child wallet tracker using pandas + CSV.
# Files created on first run: wallet.csv, transactions.csv

import os
import time
from datetime import datetime
import pandas as pd

WALLET_FILE = "wallet.csv"
TX_FILE = "transactions.csv"
ADMIN_PIN = "1234"          # <-- change this

# -------------- Storage helpers ----------------
def init_storage():
    """Create CSVs if missing."""
    if not os.path.exists(WALLET_FILE):
        # one-row CSV: child_name, balance
        pd.DataFrame([{"child_name": "Student", "balance": 0.0}]).to_csv(WALLET_FILE, index=False)
    if not os.path.exists(TX_FILE):
        # ledger CSV
        cols = ["timestamp", "actor", "action", "amount", "balance_after", "note"]
        pd.DataFrame(columns=cols).to_csv(TX_FILE, index=False)

def load_wallet():
    return pd.read_csv(WALLET_FILE)

def save_wallet(df):
    df.to_csv(WALLET_FILE, index=False)

def append_tx(actor, action, amount, balance_after, note=""):
    df = pd.read_csv(TX_FILE)
    new_row = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "actor": actor,
        "action": action,      # "give" or "take" or "check"
        "amount": round(float(amount), 2),
        "balance_after": round(float(balance_after), 2),
        "note": note,
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(TX_FILE, index=False)

# -------------- Core actions ----------------
def get_balance():
    return float(load_wallet().iloc[0]["balance"])

def set_balance(new_balance):
    w = load_wallet()
    w.loc[0, "balance"] = round(float(new_balance), 2)
    save_wallet(w)

def set_child_name(new_name):
    w = load_wallet()
    w.loc[0, "child_name"] = str(new_name)
    save_wallet(w)

def admin_give(amount, note=""):
    amount = float(amount)
    if amount <= 0:
        print("Amount must be positive.")
        return
    bal = get_balance() + amount
    set_balance(bal)
    append_tx("admin", "give", amount, bal, note)
    print(f"✅ Added ₹{amount:.2f}. New balance: ₹{bal:.2f}")

def admin_take(amount, note=""):
    amount = float(amount)
    if amount <= 0:
        print("Amount must be positive.")
        return
    bal_now = get_balance()
    if amount > bal_now:
        print(f"Insufficient balance. Current: ₹{bal_now:.2f}")
        return
    bal = bal_now - amount
    set_balance(bal)
    append_tx("admin", "take", -amount, bal, note)
    print(f"✅ Deducted ₹{amount:.2f}. New balance: ₹{bal:.2f}")

def show_transactions(n=10):
    df = pd.read_csv(TX_FILE)
    if df.empty:
        print("(no transactions yet)")
        return
    print(df.tail(n).to_string(index=False))

# -------------- Menus ----------------
def admin_menu():
    while True:
        print("\n--- ADMIN (Parent) ---")
        print("1) Show current balance")
        print("2) Give money to child (credit)")
        print("3) Take money from child (debit)")
        print("4) View last 10 transactions")
        print("5) Change child name")
        print("6) Exit to main menu")
        choice = input("Choose: ").strip()

        if choice == "1":
            bal = get_balance()
            child = load_wallet().iloc[0]["child_name"]
            append_tx("admin", "check", 0, bal, "admin checked balance")
            print(f"Current balance for {child}: ₹{bal:.2f}")

        elif choice == "2":
            amt = input("Amount to ADD (₹): ").strip()
            note = input("Note (optional): ")
            try:
                admin_give(amt, note)
            except ValueError:
                print("Enter a valid number.")

        elif choice == "3":
            amt = input("Amount to DEDUCT (₹): ").strip()
            note = input("Note (optional): ")
            try:
                admin_take(amt, note)
            except ValueError:
                print("Enter a valid number.")

        elif choice == "4":
            show_transactions(10)

        elif choice == "5":
            new_name = input("Child's name: ").strip()
            set_child_name(new_name)
            print("✅ Name updated.")

        elif choice == "6":
            break
        else:
            print("Invalid choice.")

def student_menu():
    while True:
        print("\n--- STUDENT (Child) ---")
        print("1) Show my wallet balance")
        print("2) View last 5 transactions")
        print("3) Exit to main menu")
        choice = input("Choose: ").strip()

        if choice == "1":
            bal = get_balance()
            child = load_wallet().iloc[0]["child_name"]
            append_tx("student", "check", 0, bal, "student checked balance")
            print(f"{child}, your current balance is: ₹{bal:.2f}")

        elif choice == "2":
            show_transactions(5)

        elif choice == "3":
            break
        else:
            print("Invalid choice.")

# -------------- App entry ----------------
def main():
    init_storage()
    print("Simple Expense Tracker (Parent ↔ Child) — pandas + CSV")
    while True:
        print("\n== Main Menu ==")
        print("1) Admin (Parent)")
        print("2) Student (Child)")
        print("3) Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            pin = input("Enter admin PIN: ").strip()
            if pin == ADMIN_PIN:
                admin_menu()
            else:
                print("❌ Wrong PIN.")

        elif choice == "2":
            student_menu()

        elif choice == "3":
            print("Bye!")
            break

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
