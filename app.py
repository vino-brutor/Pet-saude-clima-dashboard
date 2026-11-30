import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Observatório de Acesso à Saúde Mental",
    layout="wide"
)

table = pd.read_csv("./data/saude_mental_dados.csv")
other_modality_table = pd.read_csv("./data/fila_outras_especialidades.csv")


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

st.subheader("Fila de espera por especialidade")

available_months = other_modality_table["data"].dropna().sort_values(ascending=False).unique()
selected_month = st.selectbox(
    "Mês de referência",
    available_months,
    format_func=lambda date: pd.Timestamp(date).strftime("%m/%Y"),
    key="specialty_reference_month",
)

if selected_month is None:
    st.info("Sem dados de fila por especialidade.")
else:
    specialty_queues = other_modality_table.loc[
        other_modality_table["data"].eq(selected_month), ["especialidade", "fila", "status_fila"]
    ].copy()
    specialty_queues["fila"] = specialty_queues["fila"].where(
        specialty_queues["status_fila"].eq("informado")
    )
    specialty_queues = specialty_queues.sort_values(
        ["fila", "especialidade"], ascending=[False, True], na_position="last"
    )
    specialty_queues["posição"] = specialty_queues["fila"].fillna(0)
    specialty_queues["rótulo"] = specialty_queues["fila"].map(
        lambda value: f"{value:,.0f}".replace(",", ".") if pd.notna(value) else "Sem dado"
    )

    chart = alt.Chart(specialty_queues).encode(
        y=alt.Y(
            "especialidade:N",
            sort=specialty_queues["especialidade"].tolist(),
            title=None,
            axis=alt.Axis(labelLimit=300),
        ),
        x=alt.X(
            "posição:Q",
            title="Pessoas na fila de espera",
            scale=alt.Scale(domainMin=0, domainMax=max(1, specialty_queues["posição"].max()) * 1.2),
            axis=alt.Axis(tickMinStep=1),
        ),
        tooltip=[
            alt.Tooltip("especialidade:N", title="Especialidade"),
            alt.Tooltip("rótulo:N", title="Fila de espera"),
        ],
    )
    bars = chart.transform_filter(alt.FieldValidPredicate(field="fila", valid=True)).mark_bar()
    labels = chart.mark_text(align="left", baseline="middle", dx=5).encode(text="rótulo:N")
    st.altair_chart(
        (bars + labels).properties(height=alt.Step(34)),
        alt="Pessoas na fila de espera por especialidade no mês selecionado.",
    )
