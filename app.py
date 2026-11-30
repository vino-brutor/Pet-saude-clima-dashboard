from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Observatório de Acesso à Saúde Mental",
    page_icon="🏥",
    layout="wide",
)

table = pd.read_csv("./data/saude_mental_dados.csv")
other_modality_table = pd.read_csv("./data/fila_outras_especialidades.csv")


st.html(Path(__file__).with_name("dashboard.css"))
st.html(
    """
    <header class="observatory-header">
        <p class="observatory-project">PET-Saúde: Clima · GAT 2.2</p>
        <h1>Observatório de Acesso à Saúde Mental</h1>
        <p class="observatory-intro">
            Análise do acesso à saúde mental antes, durante e após as enchentes de 2024 em Porto Alegre.
        </p>
    </header>
    """
)

with st.container(key="queue_filters", border=True):
    st.subheader("Filtros da série de saúde mental")
    category_column, year_column = st.columns(2)
    selected_categories = category_column.multiselect(
        "Categoria", ["Infantil", "Adulta"], default=["Infantil", "Adulta"]
    )
    selected_years = year_column.multiselect(
        "Ano", [2023, 2024, 2025], default=[2023, 2024, 2025]
    )

table_filter = (table["ano"].isin(selected_years)) & (table["categoria"].isin(selected_categories))
filtred_table = table[table_filter]
summary = filtred_table.groupby(["periodo", "categoria"], as_index=False)["fila"].agg(
    média="mean",
    mediana="median",
).round(2)

summary["periodo"] = pd.Categorical(
    summary["periodo"],
    categories=["Antes", "Durante", "Depois"],
    ordered=True,
)
summary = summary.sort_values("periodo")

category_scale = alt.Scale(domain=["Adulta", "Infantil"], range=["#087F74", "#6860B8"])

with st.container(key="queue_comparison", border=True):
    st.subheader("Fila por fase das enchentes")
    if summary["média"].notna().any():
        mean_tab, median_tab = st.tabs(["Média", "Mediana"])
        for tab, column, label in (
            (mean_tab, "média", "Média da fila mensal"),
            (median_tab, "mediana", "Mediana da fila mensal"),
        ):
            chart = (
                alt.Chart(summary)
                .mark_bar(cornerRadiusEnd=4)
                .encode(
                    x=alt.X("periodo:N", title=None, sort=["Antes", "Durante", "Depois"]),
                    xOffset=alt.XOffset("categoria:N", sort=["Adulta", "Infantil"]),
                    y=alt.Y(f"{column}:Q", title=label),
                    color=alt.Color("categoria:N", title="Categoria", scale=category_scale),
                    tooltip=[
                        alt.Tooltip("periodo:N", title="Fase"),
                        alt.Tooltip("categoria:N", title="Categoria"),
                        alt.Tooltip(f"{column}:Q", title=label, format=",.2f"),
                    ],
                )
                .properties(height=270)
            )
            tab.altair_chart(chart, alt=f"{label} por fase das enchentes e categoria.")
    else:
        st.info("Sem valores de fila para os filtros selecionados.")

queue_monthly = filtred_table.copy()
queue_monthly["data"] = pd.to_datetime(queue_monthly["data"])
queue_monthly = queue_monthly.sort_values("data")

with st.container(key="monthly_queue", border=True):
    st.subheader("Fila ao longo dos meses")
    if queue_monthly["fila"].notna().any():
        chart = (
            alt.Chart(queue_monthly)
            .mark_line(strokeWidth=2.5, point=True, invalid="break-paths-show-domains")
            .encode(
                x=alt.X("data:T", title="Mês", axis=alt.Axis(format="%m/%Y", labelOverlap="greedy")),
                y=alt.Y("fila:Q", title="Pessoas na fila"),
                color=alt.Color("categoria:N", title="Categoria", scale=category_scale),
                strokeDash=alt.StrokeDash(
                    "categoria:N",
                    scale=alt.Scale(domain=["Adulta", "Infantil"], range=[[1, 0], [5, 3]]),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("data:T", title="Mês", format="%m/%Y"),
                    alt.Tooltip("categoria:N", title="Categoria"),
                    alt.Tooltip("fila:Q", title="Pessoas na fila"),
                ],
            )
            .properties(height=290)
        )
        st.altair_chart(chart, alt="Evolução mensal da fila por categoria.")
    else:
        st.info("Sem valores de fila para os filtros selecionados.")

with st.container(key="specialty_queue", border=True):
    st.subheader("Fila de espera por especialidade")

    available_months = other_modality_table["data"].dropna().sort_values(ascending=False).unique().tolist()
    all_dates_option = "Todas as datas"
    selected_period = st.selectbox(
        "Período de referência",
        [all_dates_option, *available_months] if available_months else [],
        index=1 if available_months else None,
        format_func=lambda date: date if date == all_dates_option else pd.Timestamp(date).strftime("%m/%Y"),
        key="specialty_reference_month",
    )

    if selected_period is None:
        st.info("Sem dados de fila por especialidade.")
    else:
        show_all_dates = selected_period == all_dates_option
        selected_dates = available_months if show_all_dates else [selected_period]
        specialty_queues = other_modality_table.loc[
            other_modality_table["data"].isin(selected_dates), ["especialidade", "fila", "status_fila"]
        ].copy()
        specialty_queues["fila"] = specialty_queues["fila"].where(
            specialty_queues["status_fila"].eq("informado")
        )

        queue_label = "Pessoas na fila de espera"
        chart_description = "Pessoas na fila de espera por especialidade no mês selecionado."
        if show_all_dates:
            specialty_queues = specialty_queues.groupby("especialidade", as_index=False)["fila"].sum(min_count=1)
            queue_label = "Soma das filas nas datas disponíveis"
            chart_description = "Soma das filas registradas por especialidade em todas as datas disponíveis."
            st.caption(
                "A soma usa os valores informados para cada especialidade. "
                "Uma mesma pessoa pode aparecer na fila em mais de uma data."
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
                axis=alt.Axis(labelLimit=220),
            ),
            x=alt.X(
                "posição:Q",
                title=queue_label,
                scale=alt.Scale(domainMin=0, domainMax=max(1, specialty_queues["posição"].max()) * 1.2),
                axis=alt.Axis(tickMinStep=1),
            ),
            tooltip=[
                alt.Tooltip("especialidade:N", title="Especialidade"),
                alt.Tooltip("rótulo:N", title=queue_label),
            ],
        )
        bars = chart.transform_filter(
            alt.FieldValidPredicate(field="fila", valid=True)
        ).mark_bar(color="#087F74", cornerRadiusEnd=4, size=18)
        labels = chart.mark_text(align="left", baseline="middle", dx=7, fontWeight=600).encode(
            text="rótulo:N"
        )
        st.altair_chart(
            (bars + labels).properties(height=alt.Step(34)),
            alt=chart_description,
        )
