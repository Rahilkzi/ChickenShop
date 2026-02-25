from datetime import date
from .base_service import BaseService

class CustomerService(BaseService):
    def add_customer(self, name, phone, address, customer_type="Regular"):
        with self.get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO customers (name, phone, address, type, join_date) VALUES (%s, %s, %s, %s, %s)",
                (name, phone, address, customer_type, date.today().strftime("%Y-%m-%d"))
            )
            return cursor.lastrowid
    
    def get_customers(self):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM customers ORDER BY name")
            return cursor.fetchall()
    
    def get_customer(self, customer_id):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
            return cursor.fetchone()
    
    def update_customer_credit(self, customer_id, amount):
        if not customer_id or amount is None:
            raise ValueError("Invalid customer_id or amount")

        try:
            with self.get_cursor() as cursor:
                # database.py context manager handles commit/rollback
                cursor.execute("SELECT credit_balance FROM customers WHERE id = %s FOR UPDATE", (customer_id,))
                result = cursor.fetchone()
                
                if not result:
                    return False, 0
                
                cursor.execute("""
                    UPDATE customers 
                    SET credit_balance = credit_balance + %s 
                    WHERE id = %s""", (amount, customer_id))
                
                cursor.execute("SELECT credit_balance FROM customers WHERE id = %s", (customer_id,))
                new_balance = cursor.fetchone()[0]
                return True, new_balance

        except Exception as e:
            print(f"Error updating customer credit: {str(e)}")
            return False, 0

    def delete_customer(self, customer_id):
        with self.get_cursor() as cursor:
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
            return True, None
    
    def get_customer_sales_summary(self, customer_id):
        with self.get_cursor(dictionary=True) as cursor:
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
            return cursor.fetchone()
