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
import os


# Connect to the PostgreSQL database
conn = psycopg2.connect(
            dbname=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT')
)

# Create a cursor object
cur = conn.cursor()

# Function to insert data into the pspothist table
def insert_data(df):
    for index, row in df.iterrows():
        fecha = row['Date']
        precio = row['Value']
        try:
            cur.execute("INSERT INTO pspothist (pais, tipo, valor, unidad, fecha) VALUES (%s, %s, %s, %s, %s) ON CONFLICT (fecha) DO NOTHING", ("COL", "BolsaNac", precio, "Pesos/kWh",fecha))
        except psycopg2.Error as e:
            print(f"Error inserting data: {e}")
            conn.rollback()
    conn.commit()

# Getting data from API XM
objetoAPI = pydataxm.ReadDB()

df = objetoAPI.get_collections()

df.head()

# Bloque que procesa la serie de precios
date_ini = dt.date(2026, 7, 1)
date_fin = dt.date(2026, 11, 30)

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
