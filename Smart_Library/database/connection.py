import psycopg2
import config

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.connect()
        return cls._instance
    
    def connect(self):
        try:
            self.conn = psycopg2.connect(**config.DB_CONFIG)
            self.cur = self.conn.cursor()
            print("Database connected successfully")
        except Exception as e:
            print(f"Connection error: {e}")
    
    def execute(self, query, params=None):
        try:
            self.cur.execute(query, params or ())
            if query.strip().upper().startswith('SELECT'):
                return self.cur.fetchall()
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Query error: {e}")
            return False
    
    def close(self):
        self.cur.close()
        self.conn.close()

