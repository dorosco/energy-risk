from taipy.gui import Gui, Icon, navigate
import taipy.gui.builder as tgb
import pandas as pd

from database import Database 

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

# se crea o dataframe con datos extraido de la base de datos de precios
m_start_date = "2000-01-01"
m_end_date = "2024-06-30"
m_result = db.get_prices_by_lapse("COL", "BolsaNac", m_start_date, m_end_date)
ts_data = m_result['valor'].tolist()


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

    # Extrae la serie de precios spot de la Base de Datos
    m_start_date = "2000-01-01"
    #m_start_date = pd.to_datetime(m_start_date)
    m_end_date = "2024-06-30"
    #m_end_date = pd.to_datetime(m_end_date)
    m_result = db.get_prices_by_lapse("COL", "BolsaNac", m_start_date, m_end_date)
    print(m_result)



with tgb.Page() as page_1:
    with tgb.part(class_name="container"):
        tgb.text("# Ventas por **Estado**", mode="md")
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


Gui(pages=pages).run(title="Sales", dark_mode=False, debug=True)
