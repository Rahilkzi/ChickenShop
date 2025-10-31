import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # MySQL Database Configuration
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')  # Change this to your MySQL root password
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'chicken_shop')
    
    # Application Settings
    INVOICES_DIR = 'invoices'
    REPORTS_DIR = 'reports'
    
    @classmethod
    def get_mysql_config(cls):
        return {
            'host': cls.MYSQL_HOST,
            'port': cls.MYSQL_PORT,
            'user': cls.MYSQL_USER,
            'password': cls.MYSQL_PASSWORD,
            'database': cls.MYSQL_DATABASE
        }