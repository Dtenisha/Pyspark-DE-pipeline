# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
from typing import Union
class Bank:
    # setting class variables for min balance for savings and current account type
    min_savings_bal = 1000
    min_current_bal = 0
    account_numbers = set()

    # declaring constructors
    def __init__(self, account_number, holder_name, account_type, balance):

        if account_number in Bank.account_numbers:
            raise ValueError(f"Account {account_number} already exists")

        self.account_number = account_number
        self.holder_name = holder_name
        self.account_type = account_type
        self.balance = balance
        self.history = []
        self.transaction_history = {
            "successful_transactions": 0,
            "failed_transactions": 0
        }


    # performing deposit - if the deposit amount is less than or equal to zero, it will raise a ValueError, if its a valid amount, it will get added to the balance variable
    def deposit(self, amount):
        if amount <= 0:
            self.transaction_history["failed_transactions"] += 1
            raise ValueError("Invalid deposit amount")
        self.transaction_history["successful_transactions"] += 1
        self.balance += amount # self.balance = self.balance + amount
        self.history.append({
                "name": self.holder_name,
                "account_type": self.account_type,
                "transaction_type": "deposit",
                "deposit_amount": amount

            })
        return self.balance
    #
    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Invalid withdrawl amount")
        elif Bank.min_savings_bal <= (self.balance - amount) and self.account_type == "savings":
            self.balance -= amount # self.balance = self.balance - amount
            self.transaction_history["successful_transactions"] += 1
            return self.balance
        elif Bank.min_current_bal <= (self.balance - amount)  and self.account_type == "current":
            self.transaction_history["successful_transactions"] += 1
            self.balance -= amount # self.balance = self.balance - amount
            return self.balance
        else:
            self.transaction_history["failed_transactions"] += 1
            raise Exception(f"Savings account minimum balannce cannot be less than {Bank.min_savings_bal} and current account cannot be less than {Bank.min_current_bal}")
        self.history.append({
                "name": self.holder_name,
                "account_type": self.account_type,
                "transaction_type": "withdraw",
                "amount": "withdraw amount"
            })

 
class Account(Bank):
    def __init__(self, account_number, holder_name, account_type, balance):
        super().__init__(account_number, holder_name, account_type, balance)

    # the reason why Bank class work without quotes is Bank class were already created, whereas Acoount is not yet created, so its mandatory to give it in quotes; Annotations run at definition time and not at execution time.

    def transfer(self, source_account: Union[Bank, "Account"], target_account: Union[Bank, "Account"], amount):
        source_account.withdraw(amount)
        print(f"Successfull Withdrawl from {source_account.holder_name}, RS.{amount}")
        target_account.deposit(amount)
        print(f"Successfull Deposit to {target_account.holder_name}, RS.{amount}")

# COMMAND ----------

passed = 0
failed = 0


def run_test(name, test):
    global passed, failed

    try:
        test()
        print(f"PASS: {name}")
        passed += 1
    except Exception as e:
        print(f"FAIL: {name} | {type(e).__name__}: {e}")
        failed += 1


def expect_exception(operation, *args):
    try:
        operation(*args)
    except ValueError:
        return
    except Exception as e:
        # Allow your existing insufficient balance exception
        if type(e) is Exception:
            return
        raise

    raise AssertionError("Expected an exception, but none was raised")


# ----------------------------------------
# 1. Account creation
# ----------------------------------------

def test_account_creation():
    acc = Account("1001", "Arun", "savings", 5000)

    assert acc.account_number == "1001"
    assert acc.holder_name == "Arun"
    assert acc.account_type == "savings"
    assert acc.balance == 5000


# ----------------------------------------
# 2. Deposit
# ----------------------------------------

def test_deposit():
    acc = Account("1002", "Priya", "savings", 5000)

    acc.deposit(2000)

    assert acc.balance == 7000


# ----------------------------------------
# 3. Withdrawal
# ----------------------------------------

def test_withdrawal():
    acc = Account("1003", "Divya", "savings", 5000)

    acc.withdraw(2000)

    assert acc.balance == 3000


# ----------------------------------------
# 4. Negative deposit
# ----------------------------------------

def test_negative_deposit():
    acc = Account("1004", "Kumar", "savings", 5000)

    expect_exception(acc.deposit, -500)

    assert acc.balance == 5000


# ----------------------------------------
# 5. Zero deposit
# ----------------------------------------

def test_zero_deposit():
    acc = Account("1005", "John", "savings", 5000)

    expect_exception(acc.deposit, 0)

    assert acc.balance == 5000


# ----------------------------------------
# 6. Negative withdrawal
# ----------------------------------------

def test_negative_withdrawal():
    acc = Account("1006", "Mary", "savings", 5000)

    expect_exception(acc.withdraw, -500)

    assert acc.balance == 5000


# ----------------------------------------
# 7. Zero withdrawal
# ----------------------------------------

def test_zero_withdrawal():
    acc = Account("1007", "David", "savings", 5000)

    expect_exception(acc.withdraw, 0)

    assert acc.balance == 5000


# ----------------------------------------
# 8. Savings minimum balance
# ----------------------------------------

def test_savings_minimum_balance():
    acc = Account("1008", "Sam", "savings", 5000)

    acc.withdraw(4000)
    assert acc.balance == 1000

    expect_exception(acc.withdraw, 1)

    assert acc.balance == 1000


# ----------------------------------------
# 9. Current account minimum balance
# ----------------------------------------

def test_current_minimum_balance():
    acc = Account("1009", "Ram", "current", 5000)

    acc.withdraw(5000)
    assert acc.balance == 0

    expect_exception(acc.withdraw, 1)

    assert acc.balance == 0


# ----------------------------------------
# 10. Duplicate account number
# ----------------------------------------

def test_duplicate_account():
    Account("1010", "Alice", "savings", 5000)

    count_before = len(Bank.account_numbers)

    expect_exception(
        Account, "1010", "Bob", "current", 2000
    )

    assert len(Bank.account_numbers) == count_before


# ----------------------------------------
# 11. Invalid savings initial balance
# ----------------------------------------

def test_invalid_savings_balance():
    expect_exception(
        Account, "1011", "Peter", "savings", 500
    )

    assert "1011" not in Bank.account_numbers


# ----------------------------------------
# 12. Invalid current initial balance
# ----------------------------------------

def test_invalid_current_balance():
    expect_exception(
        Account, "1012", "Sara", "current", -1000
    )

    assert "1012" not in Bank.account_numbers


# ----------------------------------------
# 13. Invalid account type
# ----------------------------------------

def test_invalid_account_type():
    expect_exception(
        Account, "1013", "Ravi", "salary", 5000
    )

    assert "1013" not in Bank.account_numbers


# ----------------------------------------
# 14. Transaction history
# ----------------------------------------

def test_transaction_history():
    acc = Account("1014", "Meena", "savings", 5000)

    acc.deposit(2000)
    acc.withdraw(1000)
    acc.deposit(500)

    assert acc.balance == 6500
    assert len(acc.history) == 3

    assert acc.history[0]["transaction_type"] == "deposit"
    assert acc.history[1]["transaction_type"] == "withdraw"
    assert acc.history[2]["transaction_type"] == "deposit"

    assert acc.history[0]["deposit_amount"] == 2000
    assert acc.history[1]["amount"] == 1000
    assert acc.history[2]["deposit_amount"] == 500


# ----------------------------------------
# 15. Successful transaction counter
# ----------------------------------------

def test_successful_counter():
    acc = Account("1015", "Suresh", "savings", 5000)

    acc.deposit(1000)
    acc.withdraw(2000)

    assert acc.transaction_history[
        "successful_transactions"
    ] == 2


# ----------------------------------------
# 16. Failed transaction counter
# ----------------------------------------

def test_failed_counter():
    acc = Account("1016", "Ramesh", "savings", 5000)

    expect_exception(acc.deposit, -500)
    expect_exception(acc.withdraw, 5000)
    expect_exception(acc.withdraw, -100)

    assert acc.transaction_history[
        "failed_transactions"
    ] == 3

    assert acc.balance == 5000


# ----------------------------------------
# 17. Successful transfer
# ----------------------------------------

def test_successful_transfer():
    sender = Account("1017", "Arun", "savings", 5000)
    receiver = Account("1018", "Priya", "current", 2000)

    sender.transfer(sender, receiver, 1000)

    assert sender.balance == 4000
    assert receiver.balance == 3000

    # Verify total money remains unchanged
    assert sender.balance + receiver.balance == 7000


# ----------------------------------------
# 18. Failed transfer
# ----------------------------------------

def test_failed_transfer():
    sender = Account("1019", "John", "savings", 5000)
    receiver = Account("1020", "Mary", "current", 2000)

    expect_exception(
        sender.transfer, sender, receiver, 4500
    )

    assert sender.balance == 5000
    assert receiver.balance == 2000


# ----------------------------------------
# 19. Negative transfer
# ----------------------------------------

def test_negative_transfer():
    sender = Account("1021", "David", "savings", 5000)
    receiver = Account("1022", "Sam", "current", 2000)

    expect_exception(
        sender.transfer, sender, receiver, -500
    )

    assert sender.balance == 5000
    assert receiver.balance == 2000


# ----------------------------------------
# 20. Transfer history
# ----------------------------------------

def test_transfer_history():
    sender = Account("1023", "Ram", "savings", 5000)
    receiver = Account("1024", "Kumar", "current", 2000)

    sender.transfer(sender, receiver, 1000)

    assert len(sender.history) == 1
    assert len(receiver.history) == 1


# ----------------------------------------
# 21. Independent account objects
# ----------------------------------------

def test_object_independence():
    acc1 = Account("1025", "Alice", "savings", 5000)
    acc2 = Account("1026", "Bob", "savings", 5000)

    acc1.deposit(1000)

    assert acc1.balance == 6000
    assert acc2.balance == 5000

    assert len(acc1.history) == 1
    assert len(acc2.history) == 0

    assert acc1.history is not acc2.history


# ----------------------------------------
# 22. Account count
# ----------------------------------------

def test_account_count():
    initial_count = len(Bank.account_numbers)

    Account("1027", "Steve", "savings", 5000)
    Account("1028", "Chris", "current", 2000)

    assert len(Bank.account_numbers) == initial_count + 2


# ----------------------------------------
# EXECUTE ALL TESTS
# ----------------------------------------

tests = [
    ("Account creation", test_account_creation),
    ("Deposit", test_deposit),
    ("Withdrawal", test_withdrawal),
    ("Negative deposit", test_negative_deposit),
    ("Zero deposit", test_zero_deposit),
    ("Negative withdrawal", test_negative_withdrawal),
    ("Zero withdrawal", test_zero_withdrawal),
    ("Savings minimum balance", test_savings_minimum_balance),
    ("Current minimum balance", test_current_minimum_balance),
    ("Duplicate account", test_duplicate_account),
    ("Invalid savings balance", test_invalid_savings_balance),
    ("Invalid current balance", test_invalid_current_balance),
    ("Invalid account type", test_invalid_account_type),
    ("Transaction history", test_transaction_history),
    ("Successful transaction counter", test_successful_counter),
    ("Failed transaction counter", test_failed_counter),
    ("Successful transfer", test_successful_transfer),
    ("Failed transfer", test_failed_transfer),
    ("Negative transfer", test_negative_transfer),
    ("Transfer history", test_transfer_history),
    ("Object independence", test_object_independence),
    ("Account count", test_account_count)
]

print("=" * 60)
print("BANK ACCOUNT MANAGEMENT - TEST RESULTS")
print("=" * 60)

for name, test_function in tests:
    run_test(name, test_function)

print("=" * 60)
print(f"Total Tests : {passed + failed}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")
print(f"Success Rate: {passed / len(tests) * 100:.2f}%")
print("=" * 60)

# COMMAND ----------

# 1. Create accounts
acc1 = Account("1001", "Arun", "savings", 5000)
acc2 = Account("1002", "Priya", "current", 2000)

# 2. Successful withdrawal & transfer
print("--- Successful Operations ---")
acc1.withdraw(1500)  # Arun: 5000 -> 3500 (successful_transactions = 1)
acc1.transfer(acc1, acc2, 1000)  # Arun: 3500 -> 2500 (successful_transactions = 2), Priya: 2000 -> 3000

print("Arun balance:", acc1.balance)
print("Priya balance:", acc2.balance)
print("Arun history:", acc1.transaction_history)

# 3. Failed withdrawal & failed transfer
print("\n--- Failed Operations ---")
try:
    acc1.withdraw(2000)  # Leaves 500 (< 1000 min_savings_bal) -> Fails!
except Exception as e:
    print("Withdrawal failed:", e)

try:
    acc1.transfer(acc1, acc2, 2000)  # Also fails!
except Exception as e:
    print("Transfer failed:", e)

print("Arun history after failures:", acc1.transaction_history)
print("Arun History", acc1.history)

# COMMAND ----------


