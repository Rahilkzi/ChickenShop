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
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    feed_id INT NULL,
                    mortality_id INT NULL,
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
