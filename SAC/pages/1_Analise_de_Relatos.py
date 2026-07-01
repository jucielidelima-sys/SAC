import re
from collections import Counter
import pandas as pd
import plotly.express as px
import streamlit as st
from shared import setup_page, load_data, sidebar_filters, kpi, section, fig_layout, top_bar, export_button, BASE_FILE

setup_page("ANÁLISE DOS RELATOS • COLUNA I", "Leitura executiva do campo RELATO DO ATENDIMENTO para identificar padrões de ação técnica.")
if not BASE_FILE.exists():
    st.error("Base de dados não encontrada."); st.stop()

df = load_data(); base = sidebar_filters(df, "rel_")

relatos_preenchidos = int((base.RELATO != "").sum())
sem_relato = int((base.RELATO == "").sum())
grupos = base.RELATO_GRUPO.nunique()
trocas = int(base.RELATO_GRUPO.eq("Troca de componente").sum())

c = st.columns(4)
with c[0]: kpi("Relatos preenchidos", relatos_preenchidos, "coluna I")
with c[1]: kpi("Sem relato", sem_relato, "pendência de rastreio")
with c[2]: kpi("Grupos de ação", grupos, "classificação automática")
with c[3]: kpi("Trocas de componente", trocas, "evidência de reparo")

section("Gráfico solicitado: Relato de atendimento")
a,b = st.columns([1.05,.95])
with a:
    top_bar(base, "RELATO_GRUPO", "Relato do atendimento agrupado", 10, 430)
with b:
    top_bar(base, "RELATO", "Top relatos registrados na coluna I", 10, 430)

section("Termos mais citados nos relatos")
stop = set("DE DO DA DAS DOS E A O AS OS EM COM PARA POR QUE NA NO NAS NOS UM UMA SEM FOI FORAM AO À".split())
words = []
for txt in base.RELATO.dropna().astype(str):
    for w in re.findall(r"[A-ZÁÉÍÓÚÃÕÇ]{4,}", txt.upper()):
        if w not in stop: words.append(w)
terms = pd.DataFrame(Counter(words).most_common(15), columns=["TERMO", "QTD"])
if not terms.empty:
    fig = px.bar(terms, x="QTD", y="TERMO", orientation="h", text="QTD", title="Palavras-chave mais frequentes nos relatos")
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_layout(fig, 460), use_container_width=True)
else:
    st.info("Sem termos suficientes para análise.")

section("Base de apoio")
st.dataframe(base[["COD","PRODUTO","SERIE","OS","DEFEITO","DIAGNOSTICO","RELATO","RELATO_GRUPO","STATUS","CLIENTE"]], use_container_width=True, hide_index=True)
export_button(base, "relatos_atendimento_filtrado.csv")
