from taipy.gui import Gui, Icon, navigate
import taipy.gui.builder as tgb
import pandas as pd
import numpy as np

from database import Database # Clase Database y sus metodos

import fit_hydro_cycle as fit_hyd # metodos para aplicar el curve_fit

import sde_estimation as sde # metodos para aplicar el curve_fit y la simulación

from chart import generate_map

data = pd.read_csv("data.csv")
chart_data = (
    data.groupby("State")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

# Instancia de coneccion a base de datos de precios
db = Database()

# se crea el dataframe con datos extraido de la base de datos de precios
m_start_date = "2000-01-01"
m_start_date = pd.to_datetime(m_start_date)
m_end_date = "2023-12-31"
m_end_date = pd.to_datetime(m_end_date)
m_result = db.get_prices_by_lapse("COL", "BolsaNac", m_start_date, m_end_date)
ts_data = m_result['valor'].astype(float).tolist() # lista de datos a visualizar

#print("ts_data:", ts_data)  # Debug print

##### Parte para aplicar SDE_PY #######
timestamp = m_result["fecha"].to_list()
t0 = 0   # Start time
T = (len(timestamp) - 1)/365   # End time (Years)
dt = 1/365   # Time step
timeline = np.linspace(t0, T, int((T-t0)/dt)+1)   # Time grid

estimator = sde.EPM_Lucia_Schwartz_Estimator(
    ts_data,
    timeline
)
estimated_params = estimator.fit()

#print("estimated_params:", estimated_params)  # Debug print

deterministic_component = estimated_params["alpha_base"] + estimated_params["seasonal"]

forecast_days = 90

sim_t, simulated_paths = estimator.simulate_from_fitted_params(
    n_paths=10,
    forecast_days=forecast_days,
    initial_date=180
)
print("A continuación se muestran los parámetros ajustados para el modelo de logaritmo")
print(estimated_params)
print("Shape de los datos simulados")
print(simulated_paths.shape)
print("Length del timeline de la simulación")
print(len(sim_t))
pru_dav = simulated_paths[:, :1].tolist()
print("len(pru_dav)")
print(len(pru_dav))
print(pru_dav[0])
print(pru_dav[1])
print(pru_dav[0][0])
print(pru_dav[1][0])

pru_dav_new = [item[0] for item in pru_dav]
print("primeros elementos de pru_dav_new")
print(pru_dav_new[0])
print(pru_dav_new[1])


data_from_sde = {
    "Year_Tao": sim_t,
    "Simulated_path": pru_dav_new
 }

#data_from_sde = simulated_paths[:, :1].tolist()

ts_data_log = np.log(ts_data)

data_1st_view = {
    "Year": timeline,
    "Log_Price": ts_data_log,
    "Deterministic_Component": deterministic_component
}

##### Fin de parte para aplicar SDE_PY #######

# Realiza el curve_fit con la serie de las fechas seleccionadas
# x = np.array(m_result["fecha"].apply(pd.Timestamp.timestamp).to_list())
x = np.array(m_result["fecha"].to_list())
x_norm = fit_hyd.normalize_1d(x)*len(x) # Eje x normalizado para el curve_fit
y = np.array(ts_data)


popt, pcov = fit_hyd.fit_dual_peak_hydrology(x_norm, y)

A, B1, B2, phi1, phi2 = popt
first_peak_day = phi1
second_peak_day = phi2

popt_s, pcov_s = fit_hyd.fit_simple_peak_hydrology(x_norm, y)

A_s, B_s, phi_s = popt_s

simple_peak_day = phi_s

# Prepara datos para visualizar ciclo hidrologico
x_hyd = np.linspace(1, 365, num=365)
#x_hyd = x_norm
hyd_model_values = np.array(fit_hyd.dual_peak_hydrology_model(x_hyd, *popt))
hyd_model_values = hyd_model_values.tolist()

hyd_model_1st_sin = np.array(fit_hyd.first_sin_model(x_hyd, *popt))
hyd_model_1st_sin = hyd_model_1st_sin.tolist()

hyd_model_2nd_sin = np.array(fit_hyd.second_sin_model(x_hyd, *popt))
hyd_model_2nd_sin = hyd_model_2nd_sin.tolist()

hyd_model_simple = np.array(fit_hyd.simple_peak_hydrology_model(x_hyd, *popt_s))

data_models = {
    "Total": hyd_model_values,
    "First": hyd_model_1st_sin,
    "Second": hyd_model_2nd_sin,
    "Total_s": hyd_model_simple
}

map_data = data.groupby("State")["Sales"].sum().reset_index()

start_date = "2015-01-01"
start_date = pd.to_datetime(start_date)
end_date = "2018-12-31"
end_date = pd.to_datetime(end_date)

categories = list(data["Category"].unique())
selected_category = "Furniture"

selected_subcategory = "Bookcases"
subcategories = list(
    data[data["Category"] == selected_category]["Sub-Category"].unique()
)

layout = {"yaxis": {"title": "Revenue (USD)"}, "title": "Sales by State"}

map_fig = generate_map(data)


def change_category(state):
    state.subcategories = list(
        data[data["Category"] == state.selected_category]["Sub-Category"].unique()
    )
    state.selected_subcategory = state.subcategories[0]


def apply_changes(state):
    state.data = data[
        (
            pd.to_datetime(data["Order Date"], format="%d/%m/%Y")
            >= pd.to_datetime(state.start_date)
        )
        & (
            pd.to_datetime(data["Order Date"], format="%d/%m/%Y")
            <= pd.to_datetime(state.end_date)
        )
    ]
    state.data = state.data[state.data["Category"] == state.selected_category]
    state.data = state.data[state.data["Sub-Category"] == state.selected_subcategory]
    state.chart_data = (
        state.data.groupby("State")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    state.layout = {
        "yaxis": {"title": "Revenue (USD)"},
        "title": f"Sales by State for {state.selected_category} - {state.selected_subcategory}",
    }
    state.map_fig = generate_map(state.data)

    # Extrae la serie de precios filtrada segun las fechas seleccionadas
    state.m_result = m_result[
        (
            pd.to_datetime(m_result["fecha"], format="%d/%m/%Y")
            >= pd.to_datetime(state.m_start_date)
        )
        & (
            pd.to_datetime(m_result["fecha"], format="%d/%m/%Y")
            <= pd.to_datetime(state.m_end_date)

        )

    ]
    state.ts_data = state.m_result['valor'].astype(float).tolist()
    print(state.m_result)
    print("\n\n")
    #state.ts_fecha = state.m_result["fecha"].tolist()

    # Realiza el curve_fit con la serie de las fechas seleccionadas
    state.x = np.array(state.m_result["fecha"].to_list())
    state.x_norm = fit_hyd.normalize_1d(state.x)*len(state.x)
    state.y = np.array(state.ts_data)

    state.popt, state.pcov = fit_hyd.fit_dual_peak_hydrology(state.x_norm, state.y)

    state.A, state.B1, state.B2, state.phi1, state.phi2 = state.popt
    state.first_peak_day = state.phi1
    state.second_peak_day = state.phi2

    state.popt_s, state.pcov_s = fit_hyd.fit_simple_peak_hydrology(state.x_norm, state.y)

    state.A_s, state.B_s, state.phi_s = state.popt_s
    state.simple_peak_day = state.phi_s
    
    # Prepara datos para visualizar ciclo hidrologico
    state.x_hyd = np.linspace(1, 365, num=365)
    #x_hyd = x_norm
    state.hyd_model_values = np.array(fit_hyd.dual_peak_hydrology_model(state.x_hyd, *state.popt))
    state.hyd_model_values = state.hyd_model_values.tolist()

    state.hyd_model_1st_sin = np.array(fit_hyd.first_sin_model(state.x_hyd, *state.popt))
    state.hyd_model_1st_sin = state.hyd_model_1st_sin.tolist()

    state.hyd_model_2nd_sin = np.array(fit_hyd.second_sin_model(state.x_hyd, *state.popt))
    state.hyd_model_2nd_sin = state.hyd_model_2nd_sin.tolist()

    state.hyd_model_simple = np.array(fit_hyd.simple_peak_hydrology_model(state.x_hyd, *state.popt_s))
    state.hyd_model_simple = state.hyd_model_simple.tolist()

    state.data_models = {
        "Total": state.hyd_model_values,
        "First": state.hyd_model_1st_sin,
        "Second": state.hyd_model_2nd_sin,
        "Total_s": state.hyd_model_simple
    }




with tgb.Page() as page_1:
    with tgb.part(class_name="container"):
        tgb.text("# Estimación **Precios a Futuro de Energía Eléctrica**", mode="md")
        with tgb.part(class_name="card"):
            with tgb.layout(columns="1 2 1"):
                with tgb.part():
                    tgb.text("Filter **From**", mode="md")
                    tgb.date("{start_date}")
                    tgb.text("To")
                    tgb.date("{end_date}")
                with tgb.part():
                    tgb.text("Filter Product **Category**", mode="md")
                    tgb.selector(
                        value="{selected_category}",
                        lov=categories,
                        on_change=change_category,
                        dropdown=True,
                    )
                    tgb.text("Filter Product **Subcategory**", mode="md")
                    tgb.selector(
                        value="{selected_subcategory}",
                        lov="{subcategories}",
                        dropdown=True,
                    )
                with tgb.part(class_name="text-center"):
                    tgb.text("Filtro **Precios**", mode="md")
                    tgb.date("{m_start_date}")
                    tgb.text("To")
                    tgb.date("{m_end_date}")
                    tgb.button(
                        "Apply",
                        class_name="plain apply_button",
                        on_action=apply_changes,
                    )
        tgb.html("br")
        tgb.chart(data="{ts_data}",)
        # with tgb.layout(columns="3 2"):
        #     tgb.chart(
        #         data="{ts_data}",
        #         #x="State",
        #         #y="Sales",
        #         #type="bar",
        #         #layout="{layout}",
        #     )
        #     tgb.chart(figure="{map_fig}")
        tgb.html("br")
        tgb.text("phi_1: {first_peak_day}")
        tgb.text("phi_2: {second_peak_day}")
        tgb.text("phi_simple: {simple_peak_day}")
        tgb.html("br")
        tgb.chart(
            data="{data_models}",
            mode="lines",
            y__1="Total",
            y__2="First",
            y__3="Second",
            y__4="Total_s",
            line__1="dash",
            color__2="blue",
            color__3="red",
            color__4="yellow")
        tgb.html("br")
        tgb.chart(
            data="{data_1st_view}",
            mode="lines",
            x = "Year",
            y__1="Log_Price",
            y__2="Deterministic_Component",
            line__1="dash",
            color__2="blue")
        tgb.html("br")
        tgb.chart(
            data="{data_from_sde}",
            mode="lines",
            x = "Year_Tao",
            y__1 = "Simulated_path")
        tgb.html("br")
        tgb.table(data="{data}")


def menu_option_selected(state, action, info):
    page = info["args"][0]
    navigate(state, to=page)


with tgb.Page() as root_page:
    tgb.menu(
        label="Menu",
        lov=[
            ("page1", Icon("images/map.png", "Sales")),
            ("page2", Icon("images/person.png", "Account")),
        ],
        on_action=menu_option_selected,
    )

with tgb.Page() as page_2:
    tgb.text("# Account **Management**", mode="md")
    tgb.button("Logout", class_name="plain login-button", width="50px")

pages = {"/": root_page, "page1": page_1, "page2": page_2}


Gui(pages=pages).run(title="Sales", dark_mode=False, debug=True, port="auto")
