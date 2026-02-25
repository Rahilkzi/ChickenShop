from .base_service import BaseService

class InventoryService(BaseService):
    # Product Management
    def add_product(self, name, price, unit, category):
        with self.get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO products (name, price, unit, category) VALUES (%s, %s, %s, %s)",
                (name, price, unit, category)
            )
            return cursor.lastrowid
    
    def update_product(self, product_id, name, price, unit, category):
        with self.get_cursor() as cursor:
            cursor.execute(
                "UPDATE products SET name = %s, price = %s, unit = %s, category = %s WHERE id = %s",
                (name, price, unit, category, product_id)
            )
            return True
    
    def delete_product(self, product_id):
        with self.get_cursor() as cursor:
            cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
            return True
    
    def get_products(self):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM products ORDER BY name")
            return cursor.fetchall()
    
    def get_product(self, product_id):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
            return cursor.fetchone()

    # Feed Purchase Tracking
    def add_feed_purchase(self, supplier, quantity, price_per_unit, total_amount, purchase_date):
        with self.get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO feed_purchases ( date, supplier, quantity, price_per_unit, total_amount) VALUES (%s, %s, %s, %s, %s)",
                (purchase_date, supplier, quantity, price_per_unit, total_amount)
            )
            return cursor.lastrowid
    
    def delete_feed_purchase(self, purchase_id):
        with self.get_cursor() as cursor:
            cursor.execute("DELETE FROM feed_purchases WHERE id = %s", (purchase_id,))
            cursor.execute("DELETE FROM expenses WHERE feed_id = %s", (purchase_id,))
            return True, None
    
    def get_feed_purchases(self):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM feed_purchases ORDER BY date DESC")
            return cursor.fetchall()
    
    # Mortality Tracking
    def add_mortality_record(self, record_date, count, reason, loss_amount):
        with self.get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO mortality_records (date, count, reason, loss_amount) VALUES (%s, %s, %s, %s)",
                (record_date, count, reason, loss_amount)
            )
            return cursor.lastrowid
    
    def delete_mortality_record(self, mortality_record_id):
        with self.get_cursor() as cursor:
            cursor.execute("DELETE FROM mortality_records WHERE id = %s", (mortality_record_id,))
            cursor.execute("DELETE FROM expenses WHERE mortality_id = %s", (mortality_record_id,))
            return True, None
    
    def get_mortality_records(self):
        with self.get_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM mortality_records ORDER BY date DESC")
            return cursor.fetchall()
