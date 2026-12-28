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

# --- NUEVA FUNCIÓN: Obtener la última fecha en BD ---
def obtener_ultima_fecha_bd():
    try:
        # Busca la fecha más reciente que ya tengas registrada
        cur.execute("SELECT MAX(fecha) FROM pspothist WHERE tipo = 'BolsaNac'")
        resultado = cur.fetchone()[0]
        if resultado:
            # Si hay datos, empezamos 1 día después de la última fecha guardada
            return resultado + dt.timedelta(days=1)
        else:
            # Si la tabla está vacía, usa una fecha por defecto
            return dt.date(2026, 7, 1)
    except psycopg2.Error as e:
        print(f"Error consultando última fecha: {e}")
        return dt.date(2026, 7, 1)

# Function to insert data into the pspothist table
def insert_data(df):
    for index, row in df.iterrows():
        fecha = row['Date']
        precio = row['Value']
        try:
            cur.execute("INSERT INTO pspothist (pais, tipo, valor, unidad, fecha) VALUES (%s, %s, %s, %s, %s) ON CONFLICT (fecha) DO NOTHING", ("COL", "BolsaNac", precio, "Pesos/kWh", fecha))
        except psycopg2.Error as e:
            print(f"Error inserting data: {e}")
            conn.rollback()
    conn.commit()

# Getting data from API XM
objetoAPI = pydataxm.ReadDB()

# --- CÁLCULO DINÁMICO DE FECHAS ---
# 1. Fecha inicial basada en lo que ya tienes en Postgres
date_ini = obtener_ultima_fecha_bd()

# 2. Fecha final dinámica (Hoy - 1 día para asegurar que el dato ya esté liquidado por XM)
# Si ejecutas muy temprano en la mañana y notas vacíos, puedes cambiarlo a - 2
date_fin = dt.date.today() - dt.timedelta(days=1)

print(f"Solicitando datos a XM desde {date_ini} hasta {date_fin}...")

# Control por si la base de datos ya está completamente al día
if date_ini > date_fin:
    print("La base de datos ya se encuentra actualizada hasta la última fecha disponible.")
    cur.close()
    conn.close()
    sys.exit("Proceso terminado: No se requieren nuevos datos.")

# Petición a la API de XM
df_prec_bol = objetoAPI.request_data(
    "PPPrecBolsNaci",  # Precio ponderado por sistema 
    "Sistema",
    date_ini,
    date_fin
)

# Validar si la API retornó datos en el rango solicitado
if df_prec_bol.empty:
    print("XM no retornó datos para el rango solicitado. Es posible que la información aún no esté publicada.")
else:
    df_prec_bol['Date'] = pd.to_datetime(df_prec_bol['Date'], format='%d/%m/%Y %H:%M:%S')
    df_prec_bol = df_prec_bol.sort_values(by="Date")

    # Insert data into the database
    insert_data(df_prec_bol)
    print(f"Se insertaron correctamente {len(df_prec_bol)} registros.")

# Close the cursor and connection
cur.close()
conn.close()

sys.exit("Rutina finalizada correctamente")

