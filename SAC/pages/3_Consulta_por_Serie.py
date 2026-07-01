import streamlit as st
from shared import setup_page, load_data, section, BASE_FILE, LOGO_FILE

setup_page("CONSULTA TÉCNICA POR SÉRIE", "Pesquisa rápida por série, OS, código, produto ou cliente.")
if not BASE_FILE.exists():
    st.error("Base de dados não encontrada."); st.stop()

df = load_data()
with st.sidebar:
    if LOGO_FILE.exists(): st.image(str(LOGO_FILE), use_container_width=True)
    st.markdown("### 🔍 Busca")
    termo = st.text_input("Digite série, OS, produto, código ou cliente")

base = df.copy()
if termo:
    t = termo.upper().strip()
    mask = False
    for col in ["SERIE","OS","COD","PRODUTO","CLIENTE","DEFEITO","RELATO"]:
        mask = mask | base[col].astype(str).str.contains(t, case=False, na=False)
    base = base[mask]

section("Resultado da consulta")
st.dataframe(base[["COD","PRODUTO","SERIE","OS","DATA_FAB","DEFEITO","DEFEITO_GRUPO","DIAGNOSTICO","RELATO","RELATO_GRUPO","STATUS","CLIENTE"]], use_container_width=True, hide_index=True)
st.caption(f"{len(base)} registro(s) localizado(s).")
