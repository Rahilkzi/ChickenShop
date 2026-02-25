from .base_service import BaseService
from datetime import datetime, timedelta

class FinanceService(BaseService):
    def add_expense(self, feed_id, mortality_id, expense_type, description, amount, expense_date, customer_id=None):
        with self.get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO expenses (feed_id, mortality_id, customer_id, date, type, description, amount) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (feed_id, mortality_id, customer_id, expense_date, expense_type, description, amount)
            )
            return cursor.lastrowid

    def delete_expense(self, expense_id):
        with self.get_cursor() as cursor:
            cursor.execute(
                "SELECT feed_id, mortality_id FROM expenses WHERE id = %s",
                (expense_id,)
            )
            row = cursor.fetchone()
            if row is None:
                return False, "Expense not found."

            feed_id, mortality_id = row
            if feed_id is not None:
                return False, "Feed-related expenses cannot be deleted."
            if mortality_id is not None:
                return False, "Mortality-related expenses cannot be deleted."

            cursor.execute(
                "DELETE FROM expenses WHERE id = %s",
                (expense_id,)
            )
            return True, None
    
    def get_expenses(self):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
            return cursor.fetchall()

    def get_customer_ledger(self, customer_id):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT name FROM customers WHERE id = %s", (customer_id,))
            customer_res = cursor.fetchone()
            
            cursor.execute('''
                SELECT 
                    id, date, 'Sale' as type, total_amount, paid_amount, due_amount, payment_method
                FROM sales 
                WHERE customer_id = %s
            ''', (customer_id,))
            sales = cursor.fetchall()
            
            cursor.execute('''
                SELECT 
                    id, date, 'Credit Payment' as type, ABS(amount) as amount, description
                FROM expenses 
                WHERE customer_id = %s
            ''', (customer_id,))
            payments = cursor.fetchall()
            
        ledger = []
        
        for sale in sales:
            ledger.append({
                'date': sale['date'], 
                'type': f"Sale #{sale['id']}",
                'debit': float(sale['total_amount']),
                'credit': 0.0,
                'ref_id': sale['id'],
                'details': f"Total: {sale['total_amount']}"
            })
            
            if float(sale['paid_amount']) > 0:
                ledger.append({
                    'date': sale['date'],
                    'type': f"Payment (Sale #{sale['id']})",
                    'debit': 0.0,
                    'credit': float(sale['paid_amount']),
                    'ref_id': sale['id'],
                    'details': f"Method: {sale['payment_method']}"
                })
        
        for payment in payments:
            ledger.append({
                'date': datetime.combine(payment['date'], datetime.min.time()),
                'type': 'Credit Payment',
                'debit': 0.0,
                'credit': float(payment['amount']),
                'ref_id': payment['id'],
                'details': payment['description']
            })
            
        ledger.sort(key=lambda x: x['date'])
        
        balance = 0.0
        for entry in ledger:
            balance += entry['debit'] - entry['credit']
            entry['balance'] = balance
            
        return ledger
    
    def generate_daily_report(self, report_date):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM sales WHERE DATE(date) = %s", (report_date,))
            daily_sales = cursor.fetchall()
            
            cursor.execute("SELECT * FROM expenses WHERE date = %s", (report_date,))
            daily_expenses = cursor.fetchall()
        
        total_sales = sum(sale['total_amount'] for sale in daily_sales)
        total_cash = sum(sale['paid_amount'] for sale in daily_sales if sale['payment_method'] == 'Cash')
        total_credit = sum(sale['due_amount'] for sale in daily_sales)
        total_expenses = sum(expense['amount'] for expense in daily_expenses)
        profit = total_sales - total_expenses
        
        return {
            'date': report_date,
            'total_sales': total_sales,
            'total_cash': total_cash,
            'total_credit': total_credit,
            'total_expenses': total_expenses,
            'profit': profit,
            'sales_count': len(daily_sales),
            'expenses_count': len(daily_expenses)
        }
    
    def generate_monthly_report(self, year, month):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM sales WHERE YEAR(date) = %s AND MONTH(date) = %s", (year, month))
            monthly_sales = cursor.fetchall()
            
            cursor.execute("SELECT * FROM expenses WHERE YEAR(date) = %s AND MONTH(date) = %s", (year, month))
            monthly_expenses = cursor.fetchall()
        
        total_sales = sum(sale['total_amount'] for sale in monthly_sales)
        total_cash = sum(sale['paid_amount'] for sale in monthly_sales if sale['payment_method'] == 'Cash')
        total_credit = sum(sale['due_amount'] for sale in monthly_sales)
        total_expenses = sum(expense['amount'] for expense in monthly_expenses)
        profit = total_sales - total_expenses
        
        return {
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

    def get_expense_breakdown(self, days=30):
        """
        Get expenses grouped by type for the last N days.
        """
        # Calculate date range
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        query = """
            SELECT type, SUM(amount) as total
            FROM expenses
            WHERE date >= %s AND amount > 0
            GROUP BY type
            ORDER BY total DESC
        """
        
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute(query, (start_date,))
            return cursor.fetchall()
