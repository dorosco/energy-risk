
# database.py
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
#from dotenv import load_dotenv

#load_dotenv()

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname='derivex', #dbname=os.getenv('DB_NAME')
            user='david_dev', #user=os.getenv('DB_USER')
            password='derivex2027$', #password=os.getenv('DB_PASSWORD')
            host='localhost', #host=os.getenv('DB_HOST')
            port='5432' #port=os.getenv('DB_PORT')
        )
        #self.create_tables()

    # def create_tables(self):
    #     with self.conn.cursor() as cur:
    #         # Users table
    #         cur.execute("""
    #             CREATE TABLE IF NOT EXISTS users (
    #                 id SERIAL PRIMARY KEY,
    #                 username VARCHAR(50) UNIQUE NOT NULL,
    #                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    #             )
    #         """)
            
    #         # Notes table
    #         cur.execute("""
    #             CREATE TABLE IF NOT EXISTS notes (
    #                 id SERIAL PRIMARY KEY,
    #                 text TEXT NOT NULL,
    #                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    #             )
    #         """)
    #         self.conn.commit()

    # def get_user_by_username(self, username):
    #     with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
    #         cur.execute("SELECT * FROM users WHERE username = %s", (username,))
    #         return cur.fetchone()

    # def create_user(self, username):
    #     with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
    #         cur.execute(
    #             "INSERT INTO users (username) VALUES (%s) RETURNING id",
    #             (username)
    #         )
    #         self.conn.commit()
    #         return cur.fetchone()

    # def get_notes_by_user(self, user_id):
    #     with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
    #         cur.execute(
    #             "SELECT * FROM notes WHERE user_id = %s ORDER BY created_at DESC",
    #             (user_id,)
    #         )
    #         return cur.fetchall()

    # Extrae los datos del precio spot para una intervalo de tiempo
    # recibe: el pais, el tipo, fecha inicial, fecha final
    def get_prices_by_lapse(self, m_country, m_type, m_date_ini, m_date_fin):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT valor, fecha FROM PSpotHist WHERE (pais = %s AND tipo = %s AND (fecha >= %s AND fecha <= %s)) ORDER BY fecha ASC",
                (m_country, m_type, m_date_ini, m_date_fin)
            )
            m_result = cur.fetchall() # En formato RowCurDic (diccionario)
            # Cambio de formato del resultado para dataframe
            m_result = pd.DataFrame([i.copy() for i in m_result])
            return m_result
        
    # def create_note(self, text):
    #     with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
    #         cur.execute(
    #             "INSERT INTO notes (text) VALUES (%s) RETURNING *",
    #             (text,)
    #         )
    #         self.conn.commit()
    #         return cur.fetchone()
