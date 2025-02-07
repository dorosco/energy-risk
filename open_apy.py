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
import sys

objetoAPI = pydataxm.ReadDB()

df = objetoAPI.get_collections()

df.head()


############################################3
# Bloque que procesa la serie de precios
#
date_ini = dt.date(2023,1,1)
date_fin = dt.date(2024,6,30)

df_prec_bol_tx1 = objetoAPI.request_data(
    "PrecBolsNaciTX1",
    "Sistema",
    date_ini,
    date_fin
    )


df_prec_bol = objetoAPI.request_data(
    "PPPrecBolsNaci",
    "Sistema",
    date_ini,
    date_fin
    )

df_prec_bol_tx1['Date'] = pd.to_datetime(df_prec_bol_tx1['Date'], format='%d/%m/%Y %H:%M:%S')
df_prec_bol_tx1 = df_prec_bol_tx1.sort_values(by="Date")
df_prec_bol_tx1.to_excel("Prec_Bol_TX1_p5.xlsx", index = False)

df_prec_bol['Date'] = pd.to_datetime(df_prec_bol['Date'], format='%d/%m/%Y %H:%M:%S')
df_prec_bol = df_prec_bol.sort_values(by="Date")
df_prec_bol.to_excel("Prec_Bol_p5.xlsx", index = False)


sys.exit("Rutina interrumpida intencionalmente")

# df_prec_tx1.head(5)


# df_kwh = objetoAPI.request_data(
#     "CompBolsNaciEner",
#     "Sistema",
#     date_ini,
#     date_fin
#     )

# df_list_rios = objetoAPI.request_data(
#     "ListadoRios",
#     "Sistema",
#     date_ini,
#     date_fin
#     )

# df_list_embalses = objetoAPI.request_data(
#     "ListadoEmbalses",
#     "Sistema",
#     date_ini,
#     date_fin
    # )




########################################################
# Sección que obtiene los datos del volumen de embalses
# del sistema completo
########################################################

# Parte 1
# date_ini = dt.date(2005,1,1)
# date_fin = dt.date(2010,12,31)

# Parte 2
# date_ini = dt.date(2011,1,1)
# date_fin = dt.date(2016,12,31)

# Parte 3
# date_ini = dt.date(2017,1,1)
# date_fin = dt.date(2022,12,31)

# Parte 4
# date_ini = dt.date(2023,1,1)
# date_fin = dt.date(2024,6,30)

#Parte 5
# date_ini = dt.date(2000,1,1)
# date_fin = dt.date(2003,12,31)

#Parte 6
# date_ini = dt.date(2004,1,1)
# date_fin = dt.date(2004,12,31)

# df_vol_embal_sist = objetoAPI.request_data(
#     "PorcVoluUtilDiar",
#     "Sistema",
#     date_ini,
#     date_fin
#     )

# df_vol_embal_sist['Date'] = pd.to_datetime(df_vol_embal_sist['Date'], format='%d/%m/%Y %H:%M:%S')

# df_vol_embal_sist = df_vol_embal_sist.sort_values(by="Date")

# df_vol_embal_sist.to_excel("Porc_Volu_Embalses_Sist_6.xlsx", index = False)

# sys.exit("Rutina interrumpida intencionalmente")



########################################################
# Sección que obtiene los datos del volumen de cada embalse
# 
########################################################

#Define the start and end dates
# Parte 1 desde 2005
# start_date = dt.date(2005, 1, 1)
# end_date = dt.date(2008, 12, 31)

# Parte 2 desde 2005
# start_date = dt.date(2009, 1, 1)
# end_date = dt.date(2009, 9, 12)

# Parte 3 desde 2005
# start_date = dt.date(2009, 10, 1)
# end_date = dt.date(2009, 11, 29)

# Parte 4 desde 2005
# start_date = dt.date(2009, 12, 10)
# end_date = dt.date(2009, 12, 31)

# Parte 1 desde 2010
# start_date = dt.date(2010, 1, 1)
# end_date = dt.date(2013, 12, 31)

# Parte 2 desde 2010
# start_date = dt.date(2014, 1, 1)
# end_date = dt.date(2017, 12, 31)

# Parte 3 desde 2010
# start_date = dt.date(2018, 1, 1)
# end_date = dt.date(2021, 12, 31)

# Parte 4 desde 2010
# start_date = dt.date(2022, 1, 1)
# end_date = dt.date(2024, 6, 30)

# Parte 11 desde 2000
# start_date = dt.date(2000, 1, 1)
# end_date = dt.date(2003, 12, 31)

# Parte 12 desde 2000
# start_date = dt.date(2004, 1, 1)
# end_date = dt.date(2004, 12, 31)

# n_paquetes = int(((end_date - start_date).days + 1)/ 15)
# n_remanente = int(((end_date - start_date).days +1) % 15)

# current_date = start_date

# for i in range(1, n_paquetes+1): # Para cada paquete de 15 días
#     print("Corriendo paquete #: ...")
#     print(i)
#     end_date_paq = current_date + dt.timedelta(days=14)
#     # Extrae dados para el paquete de días
#     df_vol_embal_paq = objetoAPI.request_data(
#     "PorcVoluUtilDiar",
#     "Embalse",
#     current_date,
#     end_date_paq
#     )
#     print("obteniendo desde fecha inicio: ...")
#     print(current_date)
#     print("hasta fecha final: ...")
#     print(end_date_paq)
    
#     df_vol_embal_paq['Date'] = pd.to_datetime(df_vol_embal_paq['Date'], format='%d/%m/%Y %H:%M:%S')

#     # Adiciona el paquete al data frame repositorio
#     if i == 1:
#         df_vol_embal = df_vol_embal_paq[0:0].copy()
    
#     df_vol_embal = pd.concat([df_vol_embal,df_vol_embal_paq], ignore_index = True)

#     current_date = end_date_paq + dt.timedelta(days=1)
#     print(end_date_paq)
#     print(current_date)

# # Adiciona el remanente de dias
# print("remanente inicio en:...")
# print(current_date)
# df_vol_embal_paq = objetoAPI.request_data(
#     "PorcVoluUtilDiar",
#     "Embalse",
#     current_date,
#     end_date
#     )

# df_vol_embal = pd.concat([df_vol_embal,df_vol_embal_paq], ignore_index = True)

# df_vol_embal = df_vol_embal.sort_values(by=["Name", "Date"])

# df_vol_embal.to_excel("Porc_Volu_Embalses_p_12.xlsx", index = False)

# print("current_date termino en: ...")
# print(current_date)
# print("remanente")
# print(n_remanente)
# print("teminado")
