import sde_estimation
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("ts_spotprice.csv", usecols=[1,2])

data['fecha'] = pd.to_datetime(data['fecha'])
data["Year"] = data["fecha"].dt.year

def extrae_block_years(year_ini, year_fin):
    filtered_block = data[
        data["Year"] >= year_ini
        ].copy()
    filtered_block = filtered_block[
        filtered_block["Year"] <= year_fin
        ].copy()
    return filtered_block

data_block = extrae_block_years(2000, 2023)

t0 = 0   # Start time
T = (len(data_block) - 1)/365   # End time (Years)
dt = 1/365   # Time step
timeline = np.linspace(t0, T, int((T-t0)/dt)+1)   # Time grid

data_fit_level = data_block["valor"].values
data_fit_log = np.log(data_fit_level)

estimator = sde_estimation.EPM_Lucia_Schwartz_Estimator(
    data_fit_level,
    timeline
)

estimated_params = estimator.fit()

forecast_days = 90

sim_t, simulated_paths = estimator.simulate_from_fitted_params(
    n_paths=10,
    forecast_days=forecast_days,
    initial_date=180
)

print("A continuación se muestran los parámetros ajustados para el modelo de logaritmo")
print(estimated_params)
# Plot the fitted parameters
# plt.figure(figsize=(12, 6))
# plt.plot(timeline, seasonal, label="Seasonal Component", color='orange')
# plt.plot(timeline, data_fit_log, label="Original Data", color='blue')
# plt.plot(timeline, seasonal + fitted_params['alpha_base'], label="Fitted Seasonal Component", color='red')
# plt.title("Fitted Seasonal Component")
# plt.xlabel("Time")
# plt.ylabel("Value")
# plt.legend()
# plt.show()

print(simulated_paths.shape)
gr = plt.plot(sim_t, simulated_paths[:, :2])
plt.title("Prices simulated from model based in Log space")
plt.xlabel("Time")
plt.ylabel("Value")
plt.show()

