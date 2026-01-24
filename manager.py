import os
from datetime import datetime, date
from fpdf import FPDF
from database import MySQLDatabase

from decimal import Decimal

from PyQt5.QtWidgets import ( 
                             QTableWidgetItem
                             )
from PyQt5.QtCore import Qt



class ChickenShopManagement:
    def __init__(self):
        self.db = MySQLDatabase()
        self.reports_dir = "reports"
        self.invoices_dir = "invoices"
        self.templates_dir = "templates"
        self.db_host = "127.0.0.1"
        self.db_user = "root"
        self.db_password = ""      # or None
        self.db_name = "chicken_shop"
        
        # Create directories if they don't exist
        for directory in [self.reports_dir, self.invoices_dir, self.templates_dir]:
            os.makedirs(directory, exist_ok=True)
    
    # Product Management
    def add_product(self, name, price, unit, category):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, unit, category) VALUES (%s, %s, %s, %s)",
            (name, price, unit, category)
        )
        connection.commit()
        product_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return product_id
    
    def update_product(self, product_id, name, price, unit, category):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE products SET name = %s, price = %s, unit = %s, category = %s WHERE id = %s",
            (name, price, unit, category, product_id)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return True
    
    def delete_product(self, product_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
        connection.commit()
        cursor.close()
        connection.close()
        return True
    
    def get_products(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM products ORDER BY name")
        products = cursor.fetchall()
        cursor.close()
        connection.close()
        return products
    
    def get_product(self, product_id):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
        product = cursor.fetchone()
        cursor.close()
        connection.close()
        return product
    
    # Customer Management
    def add_customer(self, name, phone, address, customer_type="Regular"):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO customers (name, phone, address, type, join_date) VALUES (%s, %s, %s, %s, %s)",
            (name, phone, address, customer_type, date.today().strftime("%Y-%m-%d"))
        )
        connection.commit()
        customer_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return customer_id
    
    def get_customers(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY name")
        customers = cursor.fetchall()
        cursor.close()
        connection.close()
        return customers
    
    def get_customer(self, customer_id):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
        customer = cursor.fetchone()
        cursor.close()
        connection.close()
        return customer
    
    
    def update_customer_credit(self, customer_id, amount):
        """Update customer credit balance with proper transaction handling"""
        if not customer_id or amount is None:
            raise ValueError("Invalid customer_id or amount")

        conn = self.db.get_connection()
        cur = conn.cursor()
        
        try:
            # Start transaction by disabling autocommit
            conn.autocommit = False
            
            # Set shorter timeout
            cur.execute("SET innodb_lock_wait_timeout=10")
            
            # Lock and get current balance
            cur.execute("""
                SELECT credit_balance 
                FROM customers 
                WHERE id = %s 
                FOR UPDATE""", (customer_id,))
            
            customer = cur.fetchone()
            if not customer:
                conn.rollback()
                return False, 0
                
            # Update credit balance
            cur.execute("""
                UPDATE customers 
                SET credit_balance = credit_balance + %s 
                WHERE id = %s""", (amount, customer_id))
            
            
            # Get new balance
            cur.execute("SELECT credit_balance FROM customers WHERE id = %s", (customer_id,))
            new_balance = cur.fetchone()[0]
            
            conn.commit()
            return True, new_balance

        except Exception as e:
            conn.rollback()
            print(f"Error updating customer credit: {str(e)}")
            return False, 0
            
        finally:
            conn.autocommit = True
            cur.close()
            conn.close()

    def delete_customer(self, customer_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()

        # Safety check: customer has sales?
        cursor.execute(
            "SELECT COUNT(*) FROM sales WHERE customer_id = %s",
            (customer_id,)
        )
        if cursor.fetchone()[0] > 0:
            return False, "Customer has sales records and cannot be deleted."

        cursor.execute(
            "DELETE FROM customers WHERE id = %s",
            (customer_id,)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return True, None

    
    
    def add_credit_payment(self, customer_id, amount, payment_date):
        connection = self.db.get_connection()
        cur = connection.cursor(dictionary=True)

        customer = self.get_customer(customer_id)
        if not customer:
            print("❌ Customer not found.")
            cur.close()
            connection.close()
            return False

        if customer['credit_balance'] < amount:
            print("❌ Not enough credit balance.")
            cur.close()
            connection.close()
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
            payment_date
        )

        # Apply the payment to the customer's due sales
        remaining_amount = Decimal(amount)

        while remaining_amount > 0:
            cur.execute("""
                SELECT id, due_amount
                FROM sales
                WHERE customer_id = %s AND due_amount > 0
                ORDER BY date DESC, id DESC
                LIMIT 1;
            """, (customer_id,))
            latest_due = cur.fetchone()

            if not latest_due:
                print(f"✅ All dues cleared for {customer['name']}.")
                break

            sale_id = latest_due['id']
            due_amount = float(latest_due['due_amount'])
            deduct = min(remaining_amount, Decimal(due_amount))

            cur.execute("""
                UPDATE sales
                SET due_amount = GREATEST(due_amount - %s, 0)
                WHERE id = %s;
            """, (deduct, sale_id))

            print(f"💰 Applied ₹{deduct} to sale ID {sale_id} (previous due ₹{due_amount})")

            remaining_amount -= deduct

        connection.commit()
        cur.close()
        connection.close()

        print(f"✅ Credit payment of ₹{amount} applied successfully for {customer['name']}.")
        return True

    
    def add_sale(self, customer_id, items, total_amount, paid_amount, payment_method="Cash"):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        try:
            # Start transaction by disabling autocommit
            connection.autocommit = False
            
            # Add sale
            due_amount = total_amount - paid_amount
            cursor.execute(
                """INSERT INTO sales 
                (customer_id, date, total_amount, paid_amount, due_amount, payment_method) 
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (customer_id if customer_id != 0 else None, 
                datetime.now(), total_amount, paid_amount, due_amount, payment_method)
            )
            sale_id = cursor.lastrowid
            
            # Add sale items
            for item in items:
                product_name = item['name'].encode('utf-8').decode('utf-8') if item['name'] else ''
                unit = item.get('unit', '').encode('utf-8').decode('utf-8') if item.get('unit') else ''
                
                cursor.execute(
                    """INSERT INTO sale_items 
                    (sale_id, product_name, quantity, price, unit) 
                    VALUES (%s, %s, %s, %s, %s)""",
                    (sale_id, product_name, item['quantity'], item['price'], unit)
                )
            
            # Commit the sale
            connection.commit()
            return sale_id
                
        except Exception as e:
            connection.rollback()
            print(f"Error adding sale: {str(e)}")
            raise
        finally:
            connection.autocommit = True
            cursor.close()
            connection.close()
            
    def delete_sale(self, sale_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM sales WHERE id = %s",
            (sale_id,)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return True, None


    def get_sales(self, limit=10):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute('''
            SELECT s.*, c.name as customer_name 
            FROM sales s 
            LEFT JOIN customers c ON s.customer_id = c.id 
            ORDER BY s.date DESC 
            LIMIT %s
            ''', (limit,))
        sales = cursor.fetchall()
        cursor.close()
        connection.close()
        return sales
    
    # Invoice Generation
    def generate_invoice(self, sale_id, customer_id, items, total_amount, paid_amount, due_amount, payment_method):
        customer = self.get_customer(customer_id) if customer_id else None
        
        pdf = FPDF()
        pdf.add_page()
        
        # Add title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "CHICKEN SHOP INVOICE", 0, 1, 'C')
        pdf.ln(10)
        
        # Add shop details
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, "Shop Name: Fresh Chicken Shop", 0, 1)
        pdf.cell(0, 10, "Address: 123 Main Street, City", 0, 1)
        pdf.cell(0, 10, "Phone: +1234567890", 0, 1)
        pdf.ln(5)
        
        # Add invoice details
        pdf.cell(0, 10, f"Invoice #: {sale_id}", 0, 1)
        pdf.cell(0, 10, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1)
        pdf.ln(5)
        
        # Add customer details
        if customer:
            pdf.cell(0, 10, f"Customer: {customer['name']}", 0, 1)
            pdf.cell(0, 10, f"Phone: {customer['phone']}", 0, 1)
            pdf.cell(0, 10, f"Address: {customer['address']}", 0, 1)
        pdf.ln(5)
        
        # Add items table
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(100, 10, "Item", 1, 0, 'C')
        pdf.cell(45, 10, "Quantity", 1, 0, 'C')
        pdf.cell(45, 10, "Price", 1, 1, 'C')
        
        pdf.set_font("Arial", '', 12)
        for item in items:
            pdf.cell(100, 10, item['name'], 1, 0)
            pdf.cell(45, 10, f"{item['quantity']} {item.get('unit', '')}", 1, 0, 'C')
            pdf.cell(45, 10, "₹{:.2f}".format(item['price']), 1, 1, 'R')
        
        pdf.ln(5)
        
        # Add totals
        pdf.cell(145, 10, "Total Amount:", 0, 0, 'R')
        pdf.cell(45, 10, "₹{:.2f}".format(total_amount), 0, 1, 'R')
        
        pdf.cell(145, 10, "Paid Amount:", 0, 0, 'R')
        pdf.cell(45, 10, "₹{:.2f}".format(paid_amount), 0, 1, 'R')
        
        pdf.cell(145, 10, "Due Amount:", 0, 0, 'R')
        pdf.cell(45, 10, "₹{:.2f}".format(due_amount), 0, 1, 'R')
        
        pdf.cell(145, 10, "Payment Method:", 0, 0, 'R')
        pdf.cell(45, 10, payment_method, 0, 1, 'R')
        
        # Save the invoice
        invoice_path = os.path.join(self.invoices_dir, f"invoice_{sale_id}.pdf")
        pdf.output(invoice_path)
        
        return invoice_path
    
    # Employee Management
    def add_employee(self, name, phone, address, position, salary):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO employees (name, phone, address, position, salary, join_date) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, phone, address, position, salary, date.today().strftime("%Y-%m-%d"))
        )
        connection.commit()
        employee_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return employee_id

    def delete_employee(self, employee_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM employees WHERE id = %s",
            (employee_id,)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return True, None
    
    def get_employees(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM employees ORDER BY name")
        employees = cursor.fetchall()
        cursor.close()
        connection.close()
        return employees
    
    # Feed Purchase Tracking
    def add_feed_purchase(self, supplier, quantity, price_per_unit, total_amount, purchase_date):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO feed_purchases ( date, supplier, quantity, price_per_unit, total_amount) VALUES (%s, %s, %s, %s, %s)",
            (purchase_date, supplier, quantity, price_per_unit, total_amount)
        )
        connection.commit()
        purchase_id = cursor.lastrowid
        mortality_id = None
        cursor.close()
        connection.close()
        
        # Add to expenses
        self.add_expense(purchase_id, mortality_id, "Feed Purchase", f"Feed purchase from {supplier}", total_amount, purchase_date)
        
        return purchase_id
    
    def delete_feed_purchase(self, purchase_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
            # Safety check: purchase has expenses?
        cursor.execute(
            "DELETE FROM feed_purchases WHERE id = %s",
            (purchase_id,)
        )
        
        cursor.execute(
            "DELETE FROM expenses WHERE feed_id = %s",
            (purchase_id,)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return True, None
    
    def get_feed_purchases(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM feed_purchases ORDER BY date DESC")
        purchases = cursor.fetchall()
        cursor.close()
        connection.close()
        return purchases
    
    # Mortality Tracking
    def add_mortality_record(self, record_date, count, reason, loss_amount):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO mortality_records (date, count, reason, loss_amount) VALUES (%s, %s, %s, %s)",
            (record_date, count, reason, loss_amount)
        )
        connection.commit()
        mortality_record_id = cursor.lastrowid
        feed_id = None
        cursor.close()
        connection.close()
        
        # Add to expenses if loss amount is specified
        if loss_amount > 0:
            self.add_expense(feed_id, mortality_record_id,"Mortality Loss", f"Mortality: {reason}", loss_amount, record_date)
            
        return mortality_record_id
    
    def delete_mortality_record(self, mortality_record_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM mortality_records WHERE id = %s",
            (mortality_record_id,)
        )
        cursor.execute(
            "DELETE FROM expenses WHERE mortality_id = %s",
            (mortality_record_id,)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return True, None
    
    def get_mortality_records(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM mortality_records ORDER BY date DESC")
        records = cursor.fetchall()
        cursor.close()
        connection.close()
        return records
    
    # Miscellaneous Expenses
    def add_expense(self, feed_id, mortality_id, expense_type, description, amount, expense_date):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO expenses (feed_id, mortality_id, date, type, description, amount) VALUES (%s, %s, %s, %s, %s, %s)",
            (feed_id, mortality_id, expense_date, expense_type, description, amount)
        )
        connection.commit()
        expense_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return expense_id


    def delete_expense(self, expense_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()

        # Fetch linkage columns
        cursor.execute(
            "SELECT feed_id, mortality_id FROM expenses WHERE id = %s",
            (expense_id,)
        )
        row = cursor.fetchone()

        # Safety check: expense must exist
        if row is None:
            cursor.close()
            connection.close()
            return False, "Expense not found."

        feed_id, mortality_id = row

        # Safety check: block system-linked expenses
        if feed_id is not None:
            return False, "Feed-related expenses cannot be deleted."

        if mortality_id is not None:
            return False, "Mortality-related expenses cannot be deleted."

        # Safe to delete
        cursor.execute(
            "DELETE FROM expenses WHERE id = %s",
            (expense_id,)
        )

        connection.commit()
        cursor.close()
        connection.close()

        return True, None

    
    def get_expenses(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        expenses = cursor.fetchall()
        cursor.close()
        connection.close()
        return expenses
    
    # Reports
    def generate_daily_report(self, report_date):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get daily sales
        cursor.execute("SELECT * FROM sales WHERE DATE(date) = %s", (report_date,))
        daily_sales = cursor.fetchall()
        
        # Get daily expenses
        cursor.execute("SELECT * FROM expenses WHERE date = %s", (report_date,))
        daily_expenses = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        total_sales = sum(sale['total_amount'] for sale in daily_sales)
        total_cash = sum(sale['paid_amount'] for sale in daily_sales if sale['payment_method'] == 'Cash')
        total_credit = sum(sale['due_amount'] for sale in daily_sales)
        total_expenses = sum(expense['amount'] for expense in daily_expenses)
        profit = total_sales - total_expenses
        
        report = {
            'date': report_date,
            'total_sales': total_sales,
            'total_cash': total_cash,
            'total_credit': total_credit,
            'total_expenses': total_expenses,
            'profit': profit,
            'sales_count': len(daily_sales),
            'expenses_count': len(daily_expenses)
        }
        
        return report
    
    def generate_monthly_report(self, year, month):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get monthly sales
        cursor.execute("SELECT * FROM sales WHERE YEAR(date) = %s AND MONTH(date) = %s", (year, month))
        monthly_sales = cursor.fetchall()
        
        # Get monthly expenses
        cursor.execute("SELECT * FROM expenses WHERE YEAR(date) = %s AND MONTH(date) = %s", (year, month))
        monthly_expenses = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        total_sales = sum(sale['total_amount'] for sale in monthly_sales)
        total_cash = sum(sale['paid_amount'] for sale in monthly_sales if sale['payment_method'] == 'Cash')
        total_credit = sum(sale['due_amount'] for sale in monthly_sales)
        total_expenses = sum(expense['amount'] for expense in monthly_expenses)
        profit = total_sales - total_expenses
        
        report = {
            'year': year,
            'month': month,
            'total_sales': total_sales,
            'total_cash': total_cash,
            'total_credit': total_credit,
            'total_expenses': total_expenses,
            'profit': profit,
            'sales_count': len(monthly_sales),
            'expenses_count': len(monthly_expenses)
        }
        
        return report
    
    # Dashboard Summary
    def get_dashboard_summary(self):
        today = date.today().strftime("%Y-%m-%d")
        
        # Today's sales
        daily_report = self.generate_daily_report(today)
        
        # Total customers
        customers = self.get_customers()
        total_customers = len(customers)
        
        # Total employees
        employees = self.get_employees()
        total_employees = len(employees)
        
        # Total credit due
        total_credit_due = sum(customer['credit_balance'] for customer in customers)
        
        # This month's report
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
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute('''
            SELECT 
                c.name,
                COUNT(s.id) as total_orders,
                SUM(s.total_amount) as total_spent,
                SUM(s.due_amount) as total_due,
                MAX(s.date) as last_order_date
            FROM customers c
            LEFT JOIN sales s ON c.id = s.customer_id
            WHERE c.id = %s
            GROUP BY c.id
        ''', (customer_id,))
        summary = cursor.fetchone()
        cursor.close()
        connection.close()
        return summary
    
    def get_product_sales_report(self, start_date, end_date):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute('''
            SELECT 
                si.product_name,
                SUM(si.quantity) as total_quantity,
                SUM(si.quantity * si.price) as total_revenue,
                AVG(si.price) as avg_price
            FROM sale_items si
            JOIN sales s ON si.sale_id = s.id
            WHERE s.date BETWEEN %s AND %s
            GROUP BY si.product_name
            ORDER BY total_revenue DESC
        ''', (start_date, end_date))
        report = cursor.fetchall()
        cursor.close()
        connection.close()
        return report
    
    def centered_item(self, text):
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)
        return item
