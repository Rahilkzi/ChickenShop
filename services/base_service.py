class BaseService:
    def __init__(self, db):
        self.db = db

    
    def get_connection(self):
        return self.db.get_connection()

    def get_cursor(self, dictionary=False):
        return self.db.get_cursor(dictionary=dictionary)
