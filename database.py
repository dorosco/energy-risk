
# database.py
import os
import psycopg2
from psycopg2.extras import RealDictCursor
#from dotenv import load_dotenv

#load_dotenv()

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname='Derivex', #dbname=os.getenv('DB_NAME')
            user='postgres', #user=os.getenv('DB_USER')
            password='Pampilla98$', #password=os.getenv('DB_PASSWORD')
            host='localhost', #host=os.getenv('DB_HOST')
            port='5432' #port=os.getenv('DB_PORT')
        )
        self.create_tables()

    def create_tables(self):
        with self.conn.cursor() as cur:
            # Users table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Notes table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.conn.commit()

    # def get_user_by_username(self, username):
    #     with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
    #         cur.execute("SELECT * FROM users WHERE username = %s", (username,))
    #         return cur.fetchone()

    def create_user(self, username):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO users (username) VALUES (%s) RETURNING id",
                (username)
            )
            self.conn.commit()
            return cur.fetchone()

    # def get_notes_by_user(self, user_id):
    #     with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
    #         cur.execute(
    #             "SELECT * FROM notes WHERE user_id = %s ORDER BY created_at DESC",
    #             (user_id,)
    #         )
    #         return cur.fetchall()

    def create_note(self, text):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO notes (text) VALUES (%s) RETURNING *",
                (text,)
            )
            self.conn.commit()
            return cur.fetchone()
