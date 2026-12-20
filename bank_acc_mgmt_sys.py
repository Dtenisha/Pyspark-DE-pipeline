# Databricks notebook source
from typing import Union
class Bank:
    # setting class variables for min balance for savings and current account type
    min_savings_bal = 1000
    min_current_bal = 0

    # declaring constructors
    def __init__(self, account_number, holder_name, account_type, balance):
        self.account_number = account_number
        self.holder_name = holder_name
        self.account_type = account_type
        self.balance = balance
        self.transaction_history = {
            "successful_transactions": 0,
            "failed_transactions": 0
        }


    # performing deposit - if the deposit amount is less than or equal to zero, it will raise a ValueError, if its a valid amount, it will get added to the balance variable
    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Invalid deposit amount")
        self.balance += amount # self.balance = self.balance + amount
        return self.balance
    #
    def withdraw(self, amount):
        if Bank.min_savings_bal <= (self.balance - amount) and self.account_type == "savings":
            self.balance -= amount # self.balance = self.balance - amount
            self.transaction_history["successful_transactions"] += 1
            return self.balance
        elif Bank.min_current_bal <= (self.balance - amount)  and self.account_type == "current":
            self.transaction_history["successful_transactions"] += 1
            self.balance -= amount # self.balance = self.balance - amount
            return self.balance
        elif amount <= 0:
            raise ValueError("Invalid withdrawl amount")
        else:
            self.transaction_history["failed_transactions"] += 1
            raise Exception(f"Savings account minimum balannce cannot be less than {Bank.min_savings_bal} and current account cannot be less than {Bank.min_current_bal}")

 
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
