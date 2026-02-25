from datetime import datetime
from fpdf import FPDF
import os
from decimal import Decimal
from .base_service import BaseService

class SalesService(BaseService):
    def __init__(self, db, invoices_dir="invoices"):
        super().__init__(db)
        self.invoices_dir = invoices_dir
        os.makedirs(self.invoices_dir, exist_ok=True)

    def add_sale(self, customer_id, items, total_amount, paid_amount, payment_method="Cash", sale_date=None):
        with self.get_cursor() as cursor:
            # Context manager handles commit automatically
            due_amount = total_amount - paid_amount
            date_value = sale_date if sale_date else datetime.now()
            cursor.execute(
                """INSERT INTO sales 
                (customer_id, date, total_amount, paid_amount, due_amount, payment_method) 
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (customer_id if customer_id != 0 else None, 
                date_value, total_amount, paid_amount, due_amount, payment_method)
            )
            sale_id = cursor.lastrowid
            
            for item in items:
                product_name = item['name'].encode('utf-8').decode('utf-8') if item['name'] else ''
                unit = item.get('unit', '').encode('utf-8').decode('utf-8') if item.get('unit') else ''
                
                cursor.execute(
                    """INSERT INTO sale_items 
                    (sale_id, product_name, quantity, price, unit) 
                    VALUES (%s, %s, %s, %s, %s)""",
                    (sale_id, product_name, item['quantity'], item['price'], unit)
                )
            
            return sale_id

    def delete_sale(self, sale_id):
        with self.get_cursor() as cursor:
            cursor.execute("DELETE FROM sales WHERE id = %s", (sale_id,))
            return True, None

    def get_sales(self, limit=10):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute('''
                SELECT s.*, c.name as customer_name 
                FROM sales s 
                LEFT JOIN customers c ON s.customer_id = c.id 
                ORDER BY s.date ASC 
                LIMIT %s
                ''', (limit,))
            return cursor.fetchall()

    def get_product_sales_report(self, start_date, end_date):
        with self.get_cursor(dictionary=True) as cursor:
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
            return cursor.fetchall()

    def get_daily_sales_stats(self, days=7):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute('''
                SELECT 
                    DATE(date) as sale_date,
                    SUM(total_amount) as total_sales
                FROM sales
                WHERE date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                GROUP BY DATE(date)
                ORDER BY sale_date ASC
            ''', (days,))
            return cursor.fetchall()

    def generate_invoice(self, sale_id, customer, items, total_amount, paid_amount, due_amount, payment_method):
        # Note: customer is passed in, not fetched, to avoid circular dependency or fetching again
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
        pdf.cell(0, 10, f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", 0, 1)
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
    
    def apply_payment_to_sales(self, customer_id, amount):
        remaining_amount = Decimal(amount)
        
        try:
            with self.get_cursor(dictionary=True) as cursor:
                 while remaining_amount > 0:
                    cursor.execute("""
                        SELECT id, due_amount
                        FROM sales
                        WHERE customer_id = %s AND due_amount > 0
                        ORDER BY date DESC, id DESC
                        LIMIT 1;
                    """, (customer_id,))
                    latest_due = cursor.fetchone()

                    if not latest_due:
                        break

                    sale_id = latest_due['id']
                    due_amount = float(latest_due['due_amount'])
                    deduct = min(remaining_amount, Decimal(due_amount))

                    cursor.execute("""
                        UPDATE sales
                        SET due_amount = GREATEST(due_amount - %s, 0)
                        WHERE id = %s;
                    """, (deduct, sale_id))

                    remaining_amount -= deduct
                    
            return True
        except Exception:
            return False
