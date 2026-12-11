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
    "PPPrecBolsNaci", #Precio ponderado por sistema 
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
