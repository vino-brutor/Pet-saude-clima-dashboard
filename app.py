import pandas as pd
import streamlit as st

table = pd.read_csv("./data/saude_mental_dados.csv")

st.set_page_config(
    page_title="Observatório de Acesso à Saúde Mental",
    layout="wide"
)

st.caption("PET-Saúde: Clima - GAT 2.2")
st.title("Observatório de Acesso à Saúde Mental")
st.caption("Análise do acesso à saúde mental antes, durante e após as enchentes de 2024 em Porto Alegre.")