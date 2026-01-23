import mysql.connector
from mysql.connector import Error
import logging
from config import Config
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MySQLDatabase:
    def __init__(self):
        self.config = Config.get_mysql_config()
        self.init_database()
        self.init_tables()
    
    def get_connection(self):
        """Create and return a database connection"""
        try:
            connection = mysql.connector.connect(**self.config)
            return connection
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
            raise
    
    def init_database(self):
        """Initialize database if it doesn't exist"""
        try:
            # Connect without specifying database
            temp_config = self.config.copy()
            temp_config.pop('database', None)
            
            connection = mysql.connector.connect(**temp_config)
            cursor = connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config['database']}")
            cursor.execute(f"USE {self.config['database']}")
            
            cursor.close()
            connection.close()
            logger.info("Database initialized successfully")
            
        except Error as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def init_tables(self):
        """Initialize all required tables"""
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            
            # Create tables
            tables = [
                """
                CREATE TABLE IF NOT EXISTS customers (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    phone VARCHAR(20),
                    address TEXT,
                    type VARCHAR(50) DEFAULT 'Regular',
                    credit_balance DECIMAL(10,2) DEFAULT 0,
                    join_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    phone VARCHAR(20),
                    address TEXT,
                    position VARCHAR(100),
                    salary DECIMAL(10,2),
                    join_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS products (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    unit VARCHAR(50),
                    category VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS sales (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    customer_id INT,
                    date DATETIME,
                    total_amount DECIMAL(10,2),
                    paid_amount DECIMAL(10,2),
                    due_amount DECIMAL(10,2),
                    payment_method VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    sale_id INT NOT NULL,
                    product_name VARCHAR(255),
                    quantity DECIMAL(10,2),
                    price DECIMAL(10,2),
                    unit VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (sale_id) REFERENCES sales(id) ON DELETE CASCADE
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INT AUTO_INCREMENT PRIMARY KEY,4
                    feed_id INT,
                    date DATE,
                    type VARCHAR(100),
                    description TEXT,
                    amount DECIMAL(10,2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS feed_purchases (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    date DATE,
                    supplier VARCHAR(255),
                    quantity DECIMAL(10,2),
                    price_per_unit DECIMAL(10,2),
                    total_amount DECIMAL(10,2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS mortality_records (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    date DATE,
                    count INT,
                    reason TEXT,
                    loss_amount DECIMAL(10,2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            ]
            
            for table_sql in tables:
                cursor.execute(table_sql)
            
            # Insert default products if table is empty
            cursor.execute("SELECT COUNT(*) FROM products")
            if cursor.fetchone()[0] == 0:
                default_products = [
                    ("Whole Chicken", 200.0, "kg", "Chicken"),
                    ("Chicken Legs", 250.0, "kg", "Chicken"),
                    ("Chicken Breast", 300.0, "kg", "Chicken"),
                    ("Chicken Wings", 180.0, "kg", "Chicken"),
                    ("Eggs", 7.0, "piece", "Eggs")
                ]
                cursor.executemany(
                    "INSERT INTO products (name, price, unit, category) VALUES (%s, %s, %s, %s)",
                    default_products
                )
            
            connection.commit()
            cursor.close()
            connection.close()
            logger.info("All tables initialized successfully")
            
        except Error as e:
            logger.error(f"Error initializing tables: {e}")
            raise
    
    # Customer methods
    def get_customers(self):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY name")
        customers = cursor.fetchall()
        cursor.close()
        connection.close()
        return customers
    
    def add_customer(self, name, phone, address, customer_type="Regular"):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO customers (name, phone, address, type, join_date) VALUES (%s, %s, %s, %s, %s)",
            (name, phone, address, customer_type, datetime.now().strftime("%Y-%m-%d"))
        )
        connection.commit()
        customer_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return customer_id
    
    def update_customer_credit(self, customer_id, amount):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE customers SET credit_balance = credit_balance + %s WHERE id = %s",
            (amount, customer_id)
        )
        connection.commit()
        cursor.close()
        connection.close()
    
    # Product methods
    def get_products(self):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM products WHERE is_active = TRUE ORDER BY name")
        products = cursor.fetchall()
        cursor.close()
        connection.close()
        return products
    
    def add_product(self, name, price, unit, category):
        connection = self.get_connection()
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
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE products SET name = %s, price = %s, unit = %s, category = %s WHERE id = %s",
            (name, price, unit, category, product_id)
        )
        connection.commit()
        cursor.close()
        connection.close()
    
    def delete_product(self, product_id):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute("UPDATE products SET is_active = FALSE WHERE id = %s", (product_id,))
        connection.commit()
        cursor.close()
        connection.close()
    
    # Sales methods
    def get_sales(self, limit=10):
        connection = self.get_connection()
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
    
    def add_sale(self, customer_id, items, total_amount, paid_amount, payment_method):
        connection = self.get_connection()
        cursor = connection.cursor()
        
        try:
            # Add sale
            due_amount = total_amount - paid_amount
            cursor.execute(
                "INSERT INTO sales (customer_id, date, total_amount, paid_amount, due_amount, payment_method) VALUES (%s, %s, %s, %s, %s, %s)",
                (customer_id if customer_id != 0 else None, datetime.now(), total_amount, paid_amount, due_amount, payment_method)
            )
            sale_id = cursor.lastrowid
            
            # Add sale items
            for item in items:
                cursor.execute(
                    "INSERT INTO sale_items (sale_id, product_name, quantity, price, unit) VALUES (%s, %s, %s, %s, %s)",
                    (sale_id, item['name'], item['quantity'], item['price'], item.get('unit', ''))
                )
            
            # Update customer credit if any due amount
            if due_amount > 0 and customer_id != 0:
                self.update_customer_credit(customer_id, due_amount)
            
            connection.commit()
            return sale_id
            
        except Error as e:
            connection.rollback()
            logger.error(f"Error adding sale: {e}")
            raise
        finally:
            cursor.close()
            connection.close()
    
    # Expense methods
    def get_expenses(self):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        expenses = cursor.fetchall()
        cursor.close()
        connection.close()
        return expenses
    
    def add_expense(self, expense_type, description, amount, date):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO expenses (date, type, description, amount) VALUES (%s, %s, %s, %s)",
            (date, expense_type, description, amount)
        )
        connection.commit()
        expense_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return expense_id
    
    # Feed purchase methods
    def get_feed_purchases(self):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM feed_purchases ORDER BY date DESC")
        purchases = cursor.fetchall()
        cursor.close()
        connection.close()
        return purchases
    
    def add_feed_purchase(self, supplier, quantity, price_per_unit, total_amount, date):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO feed_purchases (date, supplier, quantity, price_per_unit, total_amount) VALUES (%s, %s, %s, %s, %s)",
            (date, supplier, quantity, price_per_unit, total_amount)
        )
        connection.commit()
        purchase_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return purchase_id
    
    # Mortality record methods
    def get_mortality_records(self):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM mortality_records ORDER BY date DESC")
        records = cursor.fetchall()
        cursor.close()
        connection.close()
        return records
    
    def add_mortality_record(self, date, count, reason, loss_amount):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO mortality_records (date, count, reason, loss_amount) VALUES (%s, %s, %s, %s)",
            (date, count, reason, loss_amount)
        )
        connection.commit()
        record_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return record_id
    
    # Employee methods
    def get_employees(self):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM employees ORDER BY name")
        employees = cursor.fetchall()
        cursor.close()
        connection.close()
        return employees
    
    def add_employee(self, name, phone, address, position, salary):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO employees (name, phone, address, position, salary, join_date) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, phone, address, position, salary, datetime.now().strftime("%Y-%m-%d"))
        )
        connection.commit()
        employee_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return employee_id
    
    # Report methods
    def get_daily_sales(self, date):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM sales WHERE DATE(date) = %s",
            (date,)
        )
        sales = cursor.fetchall()
        cursor.close()
        connection.close()
        return sales
    
    def get_daily_expenses(self, date):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM expenses WHERE date = %s",
            (date,)
        )
        expenses = cursor.fetchall()
        cursor.close()
        connection.close()
        return expenses
    
    def get_monthly_sales(self, year, month):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM sales WHERE YEAR(date) = %s AND MONTH(date) = %s",
            (year, month)
        )
        sales = cursor.fetchall()
        cursor.close()
        connection.close()
        return sales
    
    def get_monthly_expenses(self, year, month):
        connection = self.get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM expenses WHERE YEAR(date) = %s AND MONTH(date) = %s",
            (year, month)
        )
        expenses = cursor.fetchall()
        cursor.close()
        connection.close()
        return expenses
    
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