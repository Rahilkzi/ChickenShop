import os
from datetime import date, datetime
from decimal import Decimal
from PyQt5.QtWidgets import QTableWidgetItem
from PyQt5.QtCore import Qt

from database import MySQLDatabase
from services.customer_service import CustomerService
from services.inventory_service import InventoryService
from services.sales_service import SalesService
from services.finance_service import FinanceService
from services.employee_service import EmployeeService

class ChickenShopManagement:
    def __init__(self):
        self.db = MySQLDatabase()
        self.reports_dir = "reports"
        self.invoices_dir = "invoices"
        self.templates_dir = "templates"
        
        # Create directories if they don't exist
        for directory in [self.reports_dir, self.invoices_dir, self.templates_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Initialize Services
        self.customer_service = CustomerService(self.db)
        self.inventory_service = InventoryService(self.db)
        self.sales_service = SalesService(self.db)
        self.finance_service = FinanceService(self.db)
        self.employee_service = EmployeeService(self.db)

    # Product Management
    def add_product(self, name, price, unit, category):
        return self.inventory_service.add_product(name, price, unit, category)
    
    def update_product(self, product_id, name, price, unit, category):
        return self.inventory_service.update_product(product_id, name, price, unit, category)
    
    def delete_product(self, product_id):
        return self.inventory_service.delete_product(product_id)
    
    def get_products(self):
        return self.inventory_service.get_products()
    
    def get_product(self, product_id):
        return self.inventory_service.get_product(product_id)
    
    # Customer Management
    def add_customer(self, name, phone, address, customer_type="Regular"):
        return self.customer_service.add_customer(name, phone, address, customer_type)
    
    def get_customers(self):
        return self.customer_service.get_customers()
    
    def get_customer(self, customer_id):
        return self.customer_service.get_customer(customer_id)
    
    def update_customer_credit(self, customer_id, amount):
        return self.customer_service.update_customer_credit(customer_id, amount)

    def delete_customer(self, customer_id):
        return self.customer_service.delete_customer(customer_id)
    
    def add_credit_payment(self, customer_id, amount, payment_date):
        customer = self.get_customer(customer_id)
        if not customer:
            print("❌ Customer not found.")
            return False

        if customer['credit_balance'] < amount:
            print("❌ Not enough credit balance.")
            return False

        # Deduct from customer credit balance
        self.update_customer_credit(customer_id, -amount)

        # Log the credit payment as an expense
        feed_id = None
        mortality_id = None
        self.add_expense(
            feed_id,
            mortality_id,
            "Credit Payment",
            f"Credit payment from {customer['name']}",
            -amount,
            payment_date,
            customer_id=customer_id
        )

        # Apply using sales service
        self.sales_service.apply_payment_to_sales(customer_id, amount)

        print(f"✅ Credit payment of ₹{amount} applied successfully for {customer['name']}.")
        return True
    
    # Sales
    def add_sale(self, customer_id, items, total_amount, paid_amount, payment_method="Cash", sale_date=None):
        return self.sales_service.add_sale(customer_id, items, total_amount, paid_amount, payment_method, sale_date)

    def delete_sale(self, sale_id):
        return self.sales_service.delete_sale(sale_id)

    def get_sales(self, limit=10):
        return self.sales_service.get_sales(limit)
    
    def generate_invoice(self, sale_id, customer_id, items, total_amount, paid_amount, due_amount, payment_method):
        customer = self.get_customer(customer_id) if customer_id else None
        return self.sales_service.generate_invoice(sale_id, customer, items, total_amount, paid_amount, due_amount, payment_method)
    
    # Employee Management
    def add_employee(self, name, phone, address, position, salary):
        return self.employee_service.add_employee(name, phone, address, position, salary)

    def delete_employee(self, employee_id):
        return self.employee_service.delete_employee(employee_id)
    
    def get_employees(self):
        return self.employee_service.get_employees()
    
    # Feed Purchase Tracking
    def add_feed_purchase(self, supplier, quantity, price_per_unit, total_amount, purchase_date):
        purchase_id = self.inventory_service.add_feed_purchase(supplier, quantity, price_per_unit, total_amount, purchase_date)
        # Add corresponding expense
        self.finance_service.add_expense(purchase_id, None, "Feed Purchase", f"Feed purchase from {supplier}", total_amount, purchase_date)
        return purchase_id
    
    def delete_feed_purchase(self, purchase_id):
        return self.inventory_service.delete_feed_purchase(purchase_id)
    
    def get_feed_purchases(self):
        return self.inventory_service.get_feed_purchases()
    
    # Mortality Tracking
    def add_mortality_record(self, record_date, count, reason, loss_amount):
        mortality_id = self.inventory_service.add_mortality_record(record_date, count, reason, loss_amount)
        # Add expense if loss > 0
        if loss_amount > 0:
            self.finance_service.add_expense(None, mortality_id, "Mortality Loss", f"Mortality: {reason}", loss_amount, record_date)
        return mortality_id
    
    def delete_mortality_record(self, mortality_record_id):
        return self.inventory_service.delete_mortality_record(mortality_record_id)
    
    def get_mortality_records(self):
        return self.inventory_service.get_mortality_records()
    
    # Miscellaneous Expenses
    def add_expense(self, feed_id, mortality_id, expense_type, description, amount, expense_date, customer_id=None):
        return self.finance_service.add_expense(feed_id, mortality_id, expense_type, description, amount, expense_date, customer_id)

    def delete_expense(self, expense_id):
        return self.finance_service.delete_expense(expense_id)
    
    def get_expenses(self):
        return self.finance_service.get_expenses()
    
    # Reports
    def generate_daily_report(self, report_date):
        return self.finance_service.generate_daily_report(report_date)
    
    def generate_monthly_report(self, year, month):
        return self.finance_service.generate_monthly_report(year, month)
    
    def get_expense_breakdown(self, days=30):
        return self.finance_service.get_expense_breakdown(days)
    
    # Dashboard Summary
    def get_dashboard_summary(self):
        today = date.today().strftime("%Y-%m-%d")
        
        daily_report = self.generate_daily_report(today)
        customers = self.get_customers()
        total_customers = len(customers)
        employees = self.get_employees()
        total_employees = len(employees)
        total_credit_due = sum(customer['credit_balance'] for customer in customers)
        
        current_date = datetime.now()
        monthly_report = self.generate_monthly_report(current_date.year, current_date.month)
        
        summary = {
            'today_sales': daily_report['total_sales'],
            'today_expenses': daily_report['total_expenses'],
            'today_profit': daily_report['profit'],
            'total_customers': total_customers,
            'total_employees': total_employees,
            'total_credit_due': total_credit_due,
            'month_sales': monthly_report['total_sales'],
            'month_expenses': monthly_report['total_expenses'],
            'month_profit': monthly_report['profit']
        }
        return summary
    
    # Advanced query methods
    def get_customer_sales_summary(self, customer_id):
        return self.customer_service.get_customer_sales_summary(customer_id)
    
    def get_customer_ledger(self, customer_id):
        return self.finance_service.get_customer_ledger(customer_id)
    
    def get_product_sales_report(self, start_date, end_date):
        return self.sales_service.get_product_sales_report(start_date, end_date)
    
    def get_daily_sales_stats(self, days=7):
        return self.sales_service.get_daily_sales_stats(days)
    
    def centered_item(self, text):
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)
        return item
