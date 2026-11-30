import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Observatório de Acesso à Saúde Mental",
    layout="wide"
)

table = pd.read_csv("./data/saude_mental_dados.csv")

st.caption("PET-Saúde: Clima - GAT 2.2")
st.title("Observatório de Acesso à Saúde Mental")
st.caption("Análise do acesso à saúde mental antes, durante e após as enchentes de 2024 em Porto Alegre.")

selected_categories = st.multiselect(
    "Categoria",
    ["Infantil", "Adulta"],
    default=["Infantil", "Adulta"]
)

# selected_period = st.radio(
#     "Período",
#     ["Antes", "Durante", "Depois"],
#     horizontal = True
# )

selected_years = st.multiselect(
    "ano",
    [2023, 2024, 2025],
    default=[2023, 2024, 2025]
)

table_filter = (table["ano"].isin(selected_years)) & (table["categoria"].isin(selected_categories))
filtred_table = table[table_filter]
summary = filtred_table.groupby(["periodo", "categoria"], as_index=False)["fila"].agg(
    média="mean",
    mediana="median",
)

summary["periodo"] = pd.Categorical(
    summary["periodo"],
    categories=["Antes", "Durante", "Depois"],
    ordered=True,
)
summary = summary.sort_values("periodo")

mean_tab, median_tab = st.tabs(["Média", "Mediana"])

with mean_tab:
    st.bar_chart(
        summary,
        x="periodo",
        y="média",
        color="categoria",
        stack=False,
        y_label="Média da fila mensal",
    )

with median_tab:
    st.bar_chart(
        summary,
        x="periodo",
        y="mediana",
        color="categoria",
        stack=False,
        y_label="Mediana da fila mensal",
    )
