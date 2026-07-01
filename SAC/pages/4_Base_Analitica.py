import streamlit as st
from shared import setup_page, load_data, sidebar_filters, section, export_button, BASE_FILE

setup_page("BASE ANALÍTICA", "Tabela completa com filtros para auditoria, exportação e rastreabilidade.")
if not BASE_FILE.exists():
    st.error("Base de dados não encontrada."); st.stop()

df = load_data(); base = sidebar_filters(df, "base_")
section("Base filtrada")
st.dataframe(base, use_container_width=True, hide_index=True)
export_button(base, "base_analitica_sac_fornos.csv")
