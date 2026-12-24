import os
import json
from abc import ABC, abstractmethod
from pathlib import Path

Database = "Expense.json"
Data = {"Expense": []}

if Path(Database).exists():
    with open(Database, "r") as cdfile:
        Data = json.load(cdfile)

def save():
    with open(Database, "w") as svf:
        json.dump(Data, svf, indent=4)

class Expense(ABC):

    @abstractmethod
    def addExp(self):
        pass

    @abstractmethod
    def updateExp(self):
            pass

    @staticmethod
    def validateID(ExpId):
        if '@' in ExpId:
            return True
        else:
            return False
        


class AddExpense(Expense):

    try:
        def addExp(self):
            ExpId = input("Enter Id: ")
            ExpName = input("Enter name: ")
            ExpCategory = input("Enter Category: ")
            ExpAmount = float(input("Enter Amount: "))
            ExpDate = input("Enter Date: ")

            if not Expense.validateID(ExpId):
                print("Invalid Credentials")
                return

            for i in Data["Expense"]:
                if i["id"] == ExpId:
                    print("id already exist, choose different")
                    return

            Data["Expense"].append({
                "id": ExpId,
                "ExpenseName": ExpName,
                "ExpenseCategory": ExpCategory,
                "ExpenseAmount": ExpAmount,
                "ExpenseDate": ExpDate
            })

            save()
            print("Expense added Successfully.")
    except Exception as adderr:
        print(f"{adderr}, try again")

    def updateExp(self):
        return "Expense" 


class UpdateExpense(Expense):

    try:
        def updateExp(self):
            expid = input("Enter expense Id: ")

            for i in Data["Expense"]:
                if i["id"] == expid:
                    expname = input("Enter new name: ")
                    expcategory = input("Enter new Category: ")
                    expamount = float(input("Enter new Amount: "))
                    expdate = input("Enter new Date: ")
                    i["ExpenseName"] = expname
                    i["ExpenseCategory"] = expcategory
                    i["ExpenseAmount"] = expamount
                    i["ExpenseDate"] = expdate
                    print("Expense updated succssfully.")
            save()
    except Exception as updterr:
        print(f"{updterr}, try again.")

    def addExp(self):
        return "Expense"


    
class viewExp():

    try:
        def show_exp(self):
            expenseid = input("Enter expense Id: ")

            for i in Data["Expense"]:
                if i["id"] == expenseid:
                    print(f"Name: {i['ExpenseName']}")
                    print(f"Category: {i['ExpenseCategory']}")
                    print(f"Amount: {i['ExpenseAmount']}")
                    print(f"Date: {i['ExpenseDate']}")
    except Exception as viewrr:
        print("Wrong credentials. Try again")


class delExp():

    try:
        def del_exp(self):
            expenseid = input("Enter expense Id: ")
            
            for i in Data["Expense"]:
                if i["id"] == expenseid:
                    Data['Expense'].remove(i)
                    save()
                    print("All expenses are deleted successfully.")
                    return
            print("Expense not found.")
    except Exception as delerr:
        print(f"{delerr}, try again.")


class sumExp():

    try:
        def ExpSum(self):

            if not Data['Expense']:
                print("No expenses recorded yet.")
                return

            total = 0 #accumulator
            category_totals ={} 

            for i in Data["Expense"]:

                amount = float(i['ExpenseAmount'])
                category = i['ExpenseCategory'].strip().title()

                total += amount
            
                if category  not in category_totals:
                    category_totals[category] = 0

                category_totals[category] += amount

            print(f"\n =============== Expense Summury ===============")

            print(f"\nTotal Expenses: {total:,.2f}")

            print(f"Total Transaction: {len(Data['Expense'])}")
            
            print(f"\n ---------- Category-ise Expense ---------------")

            for i, amount in category_totals.items():
                print(f"{i}: ₹{amount:,.2f}")

            print("\n==============================")
            
    except Exception as sumerr:
        print(f"{sumerr}, try again.")


    
AddExp = AddExpense()
UpdateExp = UpdateExpense()
ViewExp = viewExp()
DeleteExp = delExp()
ExpSummary = sumExp()
    
print("Press 1 to Add a new Expense.")
print("Press 2 to Update an Expense.")
print("Press 3 to View all Expense.")
print("Press 4 to Delete Expense.")
print("Press 5 to Show Expense Summury.")

User_choice = int(input("Choose an option: "))

if User_choice == 1:
    AddExp.addExp()
elif User_choice == 2:
    UpdateExp.updateExp()
elif User_choice == 3:
    ViewExp.show_exp()
elif User_choice == 4:
    DeleteExp.del_exp()
elif User_choice == 5:
    ExpSummary.ExpSum()
