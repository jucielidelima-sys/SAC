import pandas as pd
import plotly.express as px
import streamlit as st
from shared import setup_page, load_data, sidebar_filters, kpi, section, fig_layout, export_button, BASE_FILE

setup_page("RELATO DO ATENDIMENTO × DEFEITO DA OS", "Comparativo entre coluna I (RELATO DO ATENDIMENTO) e coluna F (DEFEITO APRESENTADO NA OS).")
if not BASE_FILE.exists():
    st.error("Base de dados não encontrada."); st.stop()

df = load_data(); base = sidebar_filters(df, "rxdf_")
valid = base[(base.RELATO != "") & (base.DEFEITO != "")].copy()
pares = valid.groupby(["DEFEITO_GRUPO", "RELATO_GRUPO"], as_index=False).size().sort_values("size", ascending=False)

c = st.columns(4)
with c[0]: kpi("Pares analisados", len(valid), "relato + defeito")
with c[1]: kpi("Defeitos únicos", valid.DEFEITO.nunique(), "coluna F")
with c[2]: kpi("Relatos únicos", valid.RELATO.nunique(), "coluna I")
with c[3]: kpi("Combinações", len(pares), "defeito × relato")

section("Gráfico solicitado: Relato do atendimento x Defeito apresentado na OS")
if not pares.empty:
    top_def = valid.DEFEITO_GRUPO.value_counts().head(8).index
    top_rel = valid.RELATO_GRUPO.value_counts().head(8).index
    filt = valid[valid.DEFEITO_GRUPO.isin(top_def) & valid.RELATO_GRUPO.isin(top_rel)]
    matriz = pd.crosstab(filt.DEFEITO_GRUPO, filt.RELATO_GRUPO)
    fig = px.imshow(matriz, text_auto=True, aspect="auto", color_continuous_scale="Oranges", title="Mapa de calor: Defeito OS x Relato de atendimento")
    st.plotly_chart(fig_layout(fig, 520), use_container_width=True)
else:
    st.info("Sem pares válidos para comparação.")

section("Combinações mais recorrentes")
if not pares.empty:
    top = pares.head(15).copy()
    top["COMBINACAO"] = top["DEFEITO_GRUPO"] + " → " + top["RELATO_GRUPO"]
    fig = px.bar(top, x="size", y="COMBINACAO", orientation="h", text="size", title="Top combinações: causa informada x ação registrada", labels={"size":"Qtd.","COMBINACAO":""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_layout(fig, 540), use_container_width=True)

section("Comparação detalhada - texto original")
det = valid.groupby(["DEFEITO", "RELATO"], as_index=False).size().sort_values("size", ascending=False).head(30)
st.dataframe(det.rename(columns={"size":"QTD"}), use_container_width=True, hide_index=True)

section("Base de apoio")
st.dataframe(valid[["COD","PRODUTO","SERIE","OS","DEFEITO","DEFEITO_GRUPO","RELATO","RELATO_GRUPO","DIAGNOSTICO","STATUS","CLIENTE"]], use_container_width=True, hide_index=True)
export_button(valid, "relato_x_defeito_filtrado.csv")
