import csv
import os
from datetime import datetime
from dataclasses import dataclass
from typing import List, Optional
import argparse
from enum import Enum
import calendar

class ExpenseCategory(Enum):
    FOOD = "Food"
    TRANSPORTATION = "Transportation"
    ENTERTAINMENT = "Entertainment"
    UTILITIES = "Utilities"
    SHOPPING = "Shopping"
    HEALTHCARE = "Healthcare"
    EDUCATION = "Education"
    HOUSING = "Housing"
    OTHER = "Other"

@dataclass
class Expense:
    id: int
    date: str
    description: str
    category: ExpenseCategory
    amount: float
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'description': self.description,
            'category': self.category.value,
            'amount': self.amount
        }
    
    @staticmethod
    def from_dict(data: dict):
        return Expense(
            id=int(data['id']),
            date=data['date'],
            description=data['description'],
            category=ExpenseCategory(data['category']),
            amount=float(data['amount'])
        )

class ExpenseTracker:
    def __init__(self, filename: str = "expenses.csv"):
        self.filename = filename
        self.expenses: List[Expense] = []
        self.next_id = 1
        self._load_expenses()
    
    def _load_expenses(self):
        """Load expenses from CSV file"""
        if os.path.exists(self.filename):
            with open(self.filename, 'r', newline='') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    expense = Expense.from_dict(row)
                    self.expenses.append(expense)
                    if expense.id >= self.next_id:
                        self.next_id = expense.id + 1
    
    def _save_expenses(self):
        """Save expenses to CSV file"""
        with open(self.filename, 'w', newline='') as file:
            fieldnames = ['id', 'date', 'description', 'category', 'amount']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for expense in self.expenses:
                writer.writerow(expense.to_dict())
    
    def add_expense(self, date: str, description: str, category: str, amount: float) -> Expense:
        """Add a new expense"""
        try:
            category_enum = ExpenseCategory(category)
        except ValueError:
            print(f"Invalid category. Available categories: {[c.value for c in ExpenseCategory]}")
            return None
        
        expense = Expense(
            id=self.next_id,
            date=date,
            description=description,
            category=category_enum,
            amount=amount
        )
        
        self.expenses.append(expense)
        self.next_id += 1
        self._save_expenses()
        return expense
    
    def edit_expense(self, expense_id: int, **kwargs) -> bool:
        """Edit an existing expense"""
        for expense in self.expenses:
            if expense.id == expense_id:
                for key, value in kwargs.items():
                    if key == 'category' and value:
                        try:
                            expense.category = ExpenseCategory(value)
                        except ValueError:
                            print(f"Invalid category. Available categories: {[c.value for c in ExpenseCategory]}")
                            return False
                    elif key == 'amount' and value:
                        expense.amount = float(value)
                    elif key == 'date' and value:
                        expense.date = value
                    elif key == 'description' and value:
                        expense.description = value
                self._save_expenses()
                return True
        return False
    
    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID"""
        for i, expense in enumerate(self.expenses):
            if expense.id == expense_id:
                del self.expenses[i]
                self._save_expenses()
                return True
        return False
    
    def list_expenses(self, category: Optional[str] = None, month: Optional[str] = None) -> List[Expense]:
        """List expenses with optional filtering"""
        filtered = self.expenses.copy()
        
        if category:
            try:
                category_enum = ExpenseCategory(category)
                filtered = [e for e in filtered if e.category == category_enum]
            except ValueError:
                print(f"Invalid category. Available categories: {[c.value for c in ExpenseCategory]}")
                return []
        
        if month:
            try:
                month_num = list(calendar.month_name).index(month.title())
                filtered = [e for e in filtered if datetime.strptime(e.date, '%Y-%m-%d').month == month_num]
            except (ValueError, AttributeError):
                print("Invalid month name")
                return []
        
        return filtered
    
    def get_summary(self, month: Optional[str] = None) -> dict:
        """Get expense summary by category"""
        expenses = self.list_expenses(month=month)
        
        summary = {
            'total': 0,
            'by_category': {category.value: 0 for category in ExpenseCategory}
        }
        
        for expense in expenses:
            summary['total'] += expense.amount
            summary['by_category'][expense.category.value] += expense.amount
        
        return summary
    
    def get_monthly_summary(self, year: Optional[int] = None) -> dict:
        """Get monthly expense summary"""
        if year is None:
            year = datetime.now().year
        
        monthly_data = {}
        
        for month_num in range(1, 13):
            month_name = calendar.month_name[month_num]
            monthly_expenses = [
                e for e in self.expenses 
                if datetime.strptime(e.date, '%Y-%m-%d').year == year and 
                datetime.strptime(e.date, '%Y-%m-%d').month == month_num
            ]
            
            total = sum(e.amount for e in monthly_expenses)
            monthly_data[month_name] = total
        
        return monthly_data

def display_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("PERSONAL EXPENSE TRACKER")
    print("="*50)
    print("1. Add New Expense")
    print("2. View All Expenses")
    print("3. Edit Expense")
    print("4. Delete Expense")
    print("5. View Expense Summary")
    print("6. View Monthly Overview")
    print("7. Filter Expenses")
    print("8. Exit")
    print("-"*50)

def print_expense_table(expenses: List[Expense]):
    """Print expenses in a formatted table"""
    if not expenses:
        print("No expenses found.")
        return
    
    print("\n" + "-"*80)
    print(f"{'ID':<4} {'Date':<12} {'Category':<15} {'Description':<25} {'Amount':>10}")
    print("-"*80)
    
    for expense in expenses:
        print(f"{expense.id:<4} {expense.date:<12} {expense.category.value:<15} "
              f"{expense.description[:23]:<25} ${expense.amount:>9.2f}")
    print("-"*80)
    total = sum(e.amount for e in expenses)
    print(f"Total: ${total:.2f}")

def main():
    parser = argparse.ArgumentParser(description="Personal Expense Tracker CLI")
    parser.add_argument('--file', '-f', default='expenses.csv', 
                       help='CSV file to store expenses (default: expenses.csv)')
    args = parser.parse_args()
    
    tracker = ExpenseTracker(args.file)
    
    while True:
        display_menu()
        choice = input("\nEnter your choice (1-8): ").strip()
        
        if choice == '1':
            print("\n--- Add New Expense ---")
            date = input("Enter date (YYYY-MM-DD) [today]: ").strip()
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
            
            description = input("Enter description: ").strip()
            if not description:
                print("Description cannot be empty!")
                continue
            
            print("\nAvailable categories:")
            for i, category in enumerate(ExpenseCategory, 1):
                print(f"{i}. {category.value}")
            
            try:
                cat_choice = int(input("Select category number: "))
                category = list(ExpenseCategory)[cat_choice - 1].value
            except (ValueError, IndexError):
                print("Invalid selection. Using 'Other' category.")
                category = ExpenseCategory.OTHER.value
            
            try:
                amount = float(input("Enter amount: $"))
                if amount <= 0:
                    print("Amount must be positive!")
                    continue
            except ValueError:
                print("Invalid amount!")
                continue
            
            expense = tracker.add_expense(date, description, category, amount)
            if expense:
                print(f"\n✓ Expense added successfully (ID: {expense.id})")
        
        elif choice == '2':
            print("\n--- All Expenses ---")
            expenses = tracker.list_expenses()
            print_expense_table(expenses)
        
        elif choice == '3':
            print("\n--- Edit Expense ---")
            try:
                expense_id = int(input("Enter expense ID to edit: "))
            except ValueError:
                print("Invalid ID!")
                continue
            
            # Find the expense
            expense_to_edit = None
            for expense in tracker.expenses:
                if expense.id == expense_id:
                    expense_to_edit = expense
                    break
            
            if not expense_to_edit:
                print(f"Expense with ID {expense_id} not found!")
                continue
            
            print(f"\nEditing Expense ID {expense_id}:")
            print(f"1. Date: {expense_to_edit.date}")
            print(f"2. Description: {expense_to_edit.description}")
            print(f"3. Category: {expense_to_edit.category.value}")
            print(f"4. Amount: ${expense_to_edit.amount:.2f}")
            
            field = input("\nEnter field number to edit (1-4), or 'cancel': ").strip()
            
            if field.lower() == 'cancel':
                continue
            
            if field == '1':
                new_date = input(f"New date [{expense_to_edit.date}]: ").strip()
                if new_date:
                    tracker.edit_expense(expense_id, date=new_date)
            
            elif field == '2':
                new_desc = input(f"New description [{expense_to_edit.description}]: ").strip()
                if new_desc:
                    tracker.edit_expense(expense_id, description=new_desc)
            
            elif field == '3':
                print("\nAvailable categories:")
                for i, category in enumerate(ExpenseCategory, 1):
                    print(f"{i}. {category.value}")
                
                try:
                    cat_choice = int(input("Select new category number: "))
                    new_category = list(ExpenseCategory)[cat_choice - 1].value
                    tracker.edit_expense(expense_id, category=new_category)
                except (ValueError, IndexError):
                    print("Invalid selection. Category not changed.")
            
            elif field == '4':
                try:
                    new_amount = float(input(f"New amount [${expense_to_edit.amount:.2f}]: $"))
                    if new_amount > 0:
                        tracker.edit_expense(expense_id, amount=new_amount)
                except ValueError:
                    print("Invalid amount!")
            
            else:
                print("Invalid field number!")
                continue
            
            print("✓ Expense updated successfully!")
        
        elif choice == '4':
            print("\n--- Delete Expense ---")
            try:
                expense_id = int(input("Enter expense ID to delete: "))
            except ValueError:
                print("Invalid ID!")
                continue
            
            if tracker.delete_expense(expense_id):
                print(f"✓ Expense ID {expense_id} deleted successfully!")
            else:
                print(f"Expense with ID {expense_id} not found!")
        
        elif choice == '5':
            print("\n--- Expense Summary ---")
            month = input("Enter month name for summary (or leave blank for all time): ").strip()
            summary = tracker.get_summary(month=month if month else None)
            
            print(f"\n{'='*40}")
            if month:
                print(f"SUMMARY FOR {month.upper()}")
            else:
                print("ALL-TIME SUMMARY")
            print(f"{'='*40}")
            print(f"\nTotal Expenses: ${summary['total']:.2f}")
            print("\nBreakdown by Category:")
            print("-"*40)
            
            for category, amount in summary['by_category'].items():
                if amount > 0:
                    percentage = (amount / summary['total'] * 100) if summary['total'] > 0 else 0
                    print(f"{category:<15} ${amount:>8.2f} ({percentage:.1f}%)")
            print("-"*40)
        
        elif choice == '6':
            print("\n--- Monthly Overview ---")
            try:
                year = int(input("Enter year (or leave blank for current year): ").strip() or datetime.now().year)
            except ValueError:
                print("Invalid year!")
                continue
            
            monthly_summary = tracker.get_monthly_summary(year)
            
            print(f"\n{'='*50}")
            print(f"MONTHLY OVERVIEW FOR {year}")
            print(f"{'='*50}")
            print(f"\n{'Month':<15} {'Amount':>10} {'Chart':<25}")
            print("-"*50)
            
            max_amount = max(monthly_summary.values()) if monthly_summary.values() else 1
            
            for month, amount in monthly_summary.items():
                bar_length = int((amount / max_amount) * 20) if max_amount > 0 else 0
                chart = "█" * bar_length
                print(f"{month:<15} ${amount:>9.2f} {chart:<25}")
            
            print("-"*50)
            yearly_total = sum(monthly_summary.values())
            print(f"Yearly Total: ${yearly_total:.2f}")
        
        elif choice == '7':
            print("\n--- Filter Expenses ---")
            print("Filter by:")
            print("1. Category")
            print("2. Month")
            print("3. Category and Month")
            
            filter_choice = input("\nEnter filter choice (1-3): ").strip()
            
            if filter_choice == '1':
                print("\nAvailable categories:")
                for i, category in enumerate(ExpenseCategory, 1):
                    print(f"{i}. {category.value}")
                
                try:
                    cat_choice = int(input("Select category number: "))
                    category = list(ExpenseCategory)[cat_choice - 1].value
                    expenses = tracker.list_expenses(category=category)
                except (ValueError, IndexError):
                    print("Invalid selection!")
                    continue
            
            elif filter_choice == '2':
                month = input("Enter month name: ").strip()
                expenses = tracker.list_expenses(month=month)
            
            elif filter_choice == '3':
                print("\nAvailable categories:")
                for i, category in enumerate(ExpenseCategory, 1):
                    print(f"{i}. {category.value}")
                
                try:
                    cat_choice = int(input("Select category number: "))
                    category = list(ExpenseCategory)[cat_choice - 1].value
                    month = input("Enter month name: ").strip()
                    expenses = tracker.list_expenses(category=category, month=month)
                except (ValueError, IndexError):
                    print("Invalid selection!")
                    continue
            
            else:
                print("Invalid choice!")
                continue
            
            print(f"\n--- Filtered Expenses ({len(expenses)} found) ---")
            print_expense_table(expenses)
        
        elif choice == '8':
            print("\nThank you for using Personal Expense Tracker!")
            print("Goodbye!")
            break
        
        else:
            print("\nInvalid choice! Please enter a number between 1 and 8.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()