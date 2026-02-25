from .base_service import BaseService
from datetime import date

class EmployeeService(BaseService):
    def add_employee(self, name, phone, address, position, salary):
        with self.get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO employees (name, phone, address, position, salary, join_date) VALUES (%s, %s, %s, %s, %s, %s)",
                (name, phone, address, position, salary, date.today().strftime("%Y-%m-%d"))
            )
            return cursor.lastrowid

    def delete_employee(self, employee_id):
        with self.get_cursor() as cursor:
            cursor.execute(
                "DELETE FROM employees WHERE id = %s",
                (employee_id,)
            )
            return True, None
    
    def get_employees(self):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM employees ORDER BY name")
            return cursor.fetchall()
