#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Jul 13 15:45:58 2024

@author: davidorosco1
"""

# Getting data from API XM
from pydataxm import *
import datetime as dt
import pandas as pd
import psycopg2
import sys

# Database connection parameters
DB_HOST = 'localhost'
DB_NAME = 'your_database_name'
DB_USER = 'your_database_user'
DB_PASSWORD = 'your_database_password'

# Connect to the PostgreSQL database
conn = psycopg2.connect(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST
)

# Create a cursor object
cur = conn.cursor()

# Function to insert data into the pspothist table
def insert_data(df):
    for index, row in df.iterrows():
        fecha = row['Date']
        precio = row['PPPrecBolsNaci']
        try:
            cur.execute("INSERT INTO pspothist (fecha, precio) VALUES (%s, %s) ON CONFLICT (fecha) DO NOTHING", (fecha, precio))
        except psycopg2.Error as e:
            print(f"Error inserting data: {e}")
            conn.rollback()
    conn.commit()

# Getting data from API XM
objetoAPI = pydataxm.ReadDB()

df = objetoAPI.get_collections()

df.head()

# Bloque que procesa la serie de precios
date_ini = dt.date(2023, 1, 1)
date_fin = dt.date(2024, 6, 30)

df_prec_bol = objetoAPI.request_data(
    "PPPrecBolsNaci",  # Precio ponderado por sistema 
    "Sistema",
    date_ini,
    date_fin
)

df_prec_bol['Date'] = pd.to_datetime(df_prec_bol['Date'], format='%d/%m/%Y %H:%M:%S')
df_prec_bol = df_prec_bol.sort_values(by="Date")

# Insert data into the database
insert_data(df_prec_bol)

# Close the cursor and connection
cur.close()
conn.close()

sys.exit("Rutina interrumpida intencionalmente")
