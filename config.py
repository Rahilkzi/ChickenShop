import os
import sys
from dotenv import load_dotenv

# Resolve .env relative to the app root (handles PyInstaller frozen mode)
if getattr(sys, "frozen", False):
    _app_dir = os.path.dirname(sys.executable)
else:
    _app_dir = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(_app_dir, ".env"))

class Config:
    # MySQL Database Configuration
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')  # Change this to your MySQL root password
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'chicken_shop')
    MYSQL_HOME = os.getenv('MYSQL_HOME', None)  # Custom path to MySQL folder
    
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