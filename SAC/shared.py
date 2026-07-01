from pathlib import Path
import base64
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

APP_TITLE = "SAC FORNOS | Indústria 4.0"
BASE_DIR = Path(__file__).parent
BASE_FILE = BASE_DIR / "data" / "FORNOS_ASSIST_TECN_RDO_GERAL_ATUALIZADA.xlsx"
LOGO_FILE = BASE_DIR / "assets" / "logo_gno.png"

CSS = """
<style>
:root{--orange:#f15a24;--orange2:#ff9d3b;--bg:#05080d;--panel:#0d141c;--panel2:#121c26;--text:#f5f7fa;--muted:#9ba7b4;--line:rgba(241,90,36,.34)}
.stApp{background:radial-gradient(circle at 18% 0%,rgba(241,90,36,.18),transparent 28%),linear-gradient(135deg,#05080d 0%,#101820 55%,#05080d 100%);color:var(--text)}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#070b11,#111923);border-right:1px solid var(--line)}
section[data-testid="stSidebar"] > div:first-child{padding-top:.45rem;}
.block-container{padding-top:1.2rem;padding-bottom:2rem;max-width:1540px}
.hero{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:18px 22px;margin-bottom:14px;border:1px solid var(--line);border-radius:24px;background:linear-gradient(120deg,rgba(241,90,36,.16),rgba(18,28,38,.94));box-shadow:0 0 38px rgba(241,90,36,.10)}
.hero h1{font-size:2.0rem;margin:0;font-weight:900;letter-spacing:.04em}.hero p{margin:.25rem 0 0;color:var(--muted)}
.hero img{height:68px;background:#fff;border-radius:16px;padding:8px 12px;box-shadow:0 0 24px rgba(241,90,36,.22)}
.kpi{border:1px solid rgba(241,90,36,.28);border-radius:20px;background:linear-gradient(145deg,rgba(18,28,38,.98),rgba(5,8,13,.98));padding:17px 16px;min-height:118px;box-shadow:inset 0 0 18px rgba(255,255,255,.02),0 0 22px rgba(0,0,0,.18)}
.kpi .label{font-size:.76rem;color:#aab5c0;text-transform:uppercase;letter-spacing:.08em}.kpi .value{font-size:2.0rem;font-weight:900;color:#fff;margin-top:8px}.kpi .sub{font-size:.82rem;color:var(--orange2);margin-top:5px}
.section{font-size:1.0rem;font-weight:900;margin:18px 0 10px;border-left:5px solid var(--orange);padding-left:12px;letter-spacing:.04em;color:#fff;text-transform:uppercase}
.flow{border:1px solid rgba(241,90,36,.24);border-radius:22px;background:linear-gradient(145deg,rgba(13,20,28,.95),rgba(5,8,13,.96));padding:18px;margin-bottom:12px}.step{display:flex;align-items:center;gap:12px;margin:11px 0}.dot{width:13px;height:13px;border-radius:50%;background:var(--orange);box-shadow:0 0 16px var(--orange)}.stepname{min-width:170px;color:#dce3ea;font-weight:700}.barwrap{flex:1;height:18px;background:#172331;border-radius:999px;overflow:hidden}.bar{height:18px;background:linear-gradient(90deg,var(--orange),var(--orange2));border-radius:999px;box-shadow:0 0 16px rgba(241,90,36,.35)}.stepval{width:72px;text-align:right;font-weight:900;color:#fff}
.badge{display:inline-block;padding:6px 10px;border-radius:999px;background:rgba(241,90,36,.12);border:1px solid var(--line);color:#ffbe91;font-weight:700;font-size:.78rem;margin:4px 6px 4px 0}
.note{border:1px solid rgba(241,90,36,.18);border-radius:18px;background:rgba(13,20,28,.72);padding:14px 16px;color:#dce3ea}.note b{color:#ffbe91}
[data-testid="stMetricValue"]{color:#fff}[data-testid="stDataFrame"]{border:1px solid rgba(241,90,36,.22);border-radius:14px}.stDownloadButton>button{background:linear-gradient(90deg,var(--orange),var(--orange2));color:white;border:0;font-weight:800}

/* Navegação lateral mais limpa e destacada */
[data-testid="stSidebarNav"]{display:none !important;}
[data-testid="stSidebarNav"] a{
    border:1px solid rgba(241,90,36,.28);
    border-radius:14px;
    margin:7px 8px;
    padding:10px 12px;
    background:rgba(18,28,38,.72);
    color:#f5f7fa !important;
    font-weight:800;
    letter-spacing:.01em;
}
[data-testid="stSidebarNav"] a:hover{
    background:linear-gradient(90deg,rgba(241,90,36,.92),rgba(255,157,59,.82));
    border-color:rgba(255,157,59,.9);
}
.nav-card{
    display:block;
    text-decoration:none;
    color:#fff !important;
    border:1px solid rgba(241,90,36,.35);
    border-radius:22px;
    padding:20px 18px;
    min-height:138px;
    background:linear-gradient(145deg,rgba(18,28,38,.96),rgba(5,8,13,.98));
    box-shadow:0 0 28px rgba(0,0,0,.22), inset 0 0 18px rgba(255,255,255,.02);
}
.nav-card:hover{
    border-color:#ff9d3b;
    background:linear-gradient(145deg,rgba(241,90,36,.25),rgba(18,28,38,.98));
}
.nav-icon{font-size:2rem;margin-bottom:8px;color:#ff9d3b}.nav-title{font-size:1.05rem;font-weight:900;letter-spacing:.03em}.nav-desc{font-size:.84rem;color:#aab5c0;margin-top:8px;line-height:1.35}
div[data-testid="stPageLink"] a{
    border:1px solid rgba(241,90,36,.38);
    border-radius:16px;
    padding:13px 14px;
    background:linear-gradient(90deg,rgba(241,90,36,.22),rgba(18,28,38,.9));
    color:white !important;
    font-weight:900;
}
div[data-testid="stPageLink"] a:hover{background:linear-gradient(90deg,#f15a24,#ff9d3b);}

hr{border-color:rgba(241,90,36,.25)}
.side-logo-box{padding:0 0 14px 0;margin:0 0 10px 0;border-bottom:1px solid rgba(241,90,36,.28);position:sticky;top:0;background:linear-gradient(180deg,#070b11 0%,#070b11 82%,rgba(7,11,17,.92) 100%);z-index:999;}
.side-logo-wrap{background:#fff;border-radius:18px;padding:10px 12px;margin:0 0 10px 0;box-shadow:0 0 22px rgba(241,90,36,.20);}
.side-logo-wrap img{display:block;width:100%;height:auto;}
.side-system-name{font-size:.82rem;font-weight:900;letter-spacing:.14em;color:#ffbe91;text-align:center;text-transform:uppercase;margin-top:6px;}
.side-title{font-size:.78rem;color:#ffbe91;font-weight:900;letter-spacing:.12em;margin:12px 4px 8px;text-transform:uppercase}
section[data-testid="stSidebar"] .stButton>button{
    width:100%;
    justify-content:flex-start;
    text-align:left;
    border:1px solid rgba(241,90,36,.42);
    border-radius:16px;
    background:linear-gradient(90deg,rgba(18,28,38,.95),rgba(8,13,20,.96));
    color:#f5f7fa;
    font-weight:900;
    padding:12px 14px;
    margin:3px 0;
}
section[data-testid="stSidebar"] .stButton>button:hover{
    border-color:#ff9d3b;
    background:linear-gradient(90deg,rgba(241,90,36,.88),rgba(255,157,59,.78));
    color:white;
}

</style>
"""

ALIASES = {
    "cód":"COD","cod":"COD","codigo":"COD","código":"COD",
    "produto":"PRODUTO","serie":"SERIE","série":"SERIE",
    "nº ordem de serv.":"OS","n° ordem de serv.":"OS","ordem de serviço":"OS","ordem de servico":"OS",
    "data fab.":"DATA_FAB","data fab":"DATA_FAB","data fabricação":"DATA_FAB",
    "defeito apresentado na os":"DEFEITO","defeito":"DEFEITO",
    "depósito":"DEPOSITO","deposito":"DEPOSITO",
    "diagnóstico":"DIAGNOSTICO","diagnostico":"DIAGNOSTICO",
    "relato do atendimento":"RELATO","relato de atendimento":"RELATO","relato":"RELATO",
    "status":"STATUS","cliente":"CLIENTE"
}

RELATO_RULES = [
    ("Troca de componente", r"TROC|SUBSTIT|ALTERAD"),
    ("Sem defeito constatado", r"SEM DEFEITO|NÃO APRESENT|NAO APRESENT|FUNCIONANDO"),
    ("Dano físico / amassado", r"AMASS|DANIFIC|RISCAD|QUEBRAD|AVARIAD|TRINCAD"),
    ("Porta / vidro / frontal", r"PORTA|VIDRO|FRONTAL|PUXADOR"),
    ("Painel / placa / botão", r"PAINEL|PLACA|BOT[ÃA]O|DISPLAY|TERMOSTATO"),
    ("Resistência / aquecimento", r"RESIST|AQUEC|TEMPERAT"),
    ("Cabo / elétrica", r"CABO|FIO|EL[EÉ]TR|N[ÃA]O LIGA|NAO LIGA"),
    ("Limpeza / ajuste", r"LIMP|AJUST|APERT|REGUL"),
]
DEFEITO_RULES = [
    ("Não liga / elétrica", r"N[ÃA]O LIGA|NAO LIGA|EL[EÉ]TR|CABO|FIO"),
    ("Amassado / dano físico", r"AMASS|DANIFIC|RISCAD|QUEBRAD|TRINCAD|AVARIAD"),
    ("Painel / placa", r"PAINEL|PLACA|BOT[ÃA]O|DISPLAY"),
    ("Aquecimento / resistência", r"AQUEC|RESIST|TEMPERAT"),
    ("Porta / vidro / frontal", r"PORTA|VIDRO|FRONTAL|PUXADOR"),
    ("Sem defeito", r"SEM DEFEITO"),
]

def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode() if path.exists() else ""

def clean(x):
    if pd.isna(x): return ""
    return re.sub(r"\s+", " ", str(x).strip().upper())

def key(x):
    return re.sub(r"\s+", " ", str(x).strip().lower())

def classify(txt, rules, empty="Sem informação", other="Outros"):
    txt = clean(txt)
    if txt == "": return empty
    for label, pattern in rules:
        if re.search(pattern, txt, flags=re.I):
            return label
    return other

@st.cache_data(show_spinner=False)
def load_data(path: Path = BASE_FILE) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name=0, header=None)
    header = 0
    for i in range(min(15, len(raw))):
        hits = sum(1 for v in raw.iloc[i].dropna().map(key).tolist() if v in ALIASES)
        if hits >= 4:
            header = i; break
    df = raw.iloc[header+1:].copy()
    df.columns = [ALIASES.get(key(c), str(c).strip().upper().replace(" ", "_")) for c in raw.iloc[header].tolist()]
    df = df.dropna(how="all")
    for col in ["COD","PRODUTO","SERIE","OS","DATA_FAB","DEFEITO","DEPOSITO","DIAGNOSTICO","RELATO","STATUS","CLIENTE"]:
        if col not in df.columns: df[col] = np.nan
    df["DATA_FAB"] = pd.to_datetime(df["DATA_FAB"], errors="coerce")
    for col in ["COD","PRODUTO","SERIE","OS","DEFEITO","DEPOSITO","DIAGNOSTICO","RELATO","STATUS","CLIENTE"]:
        df[col] = df[col].apply(clean)
    df["MES"] = df["DATA_FAB"].dt.to_period("M").astype(str).replace("NaT", "SEM DATA")
    df["MODELO"] = (df["PRODUTO"].str.replace("FORNO ELETRICO", "", regex=False)
                              .str.replace("FOGATTI", "", regex=False)
                              .str.replace("NARDELLI", "", regex=False).str.strip())
    text = (df["STATUS"] + " " + df["DIAGNOSTICO"] + " " + df["RELATO"] + " " + df["DEFEITO"])
    df["GARGALO_PECAS"] = text.str.contains("SEM ESTOQUE|ATWEB|PEÇA|PECA|AGUARD", na=False)
    df["REPARADO_TESTADO"] = text.str.contains("CONSERTADO|REPARADO|TESTADO|OK|SEM DEFEITO|TROCADO", na=False)
    df["SEM_OS"] = df["OS"].eq("")
    df["DEF_PAINEL"] = df["DEFEITO"].str.contains("PAINEL|PLACA|BOT", na=False)
    df["DEF_ELETRICO"] = df["DEFEITO"].str.contains("NÃO LIGA|NAO LIGA|AQUECE|RESIST|EL[EÉ]TR", na=False)
    df["RELATO_GRUPO"] = df["RELATO"].apply(lambda x: classify(x, RELATO_RULES, empty="Sem relato"))
    df["DEFEITO_GRUPO"] = df["DEFEITO"].apply(lambda x: classify(x, DEFEITO_RULES, empty="Sem defeito informado"))
    df["CHAVE_ANALISE"] = df["DEFEITO_GRUPO"] + " → " + df["RELATO_GRUPO"]
    return df.reset_index(drop=True)

def setup_page(title: str, subtitle: str = ""):
    st.set_page_config(page_title=title, layout="wide", page_icon="🏭")
    st.markdown(CSS, unsafe_allow_html=True)
    logo = _b64(LOGO_FILE)
    logo_html = f'<img src="data:image/png;base64,{logo}">' if logo else ""
    st.markdown(f'<div class="hero"><div><h1>{title}</h1><p>{subtitle}</p></div>{logo_html}</div>', unsafe_allow_html=True)

def sidebar_filters(df: pd.DataFrame, key_prefix="") -> pd.DataFrame:
    with st.sidebar:
        st.markdown("### Filtros da operacao")
        cliente = st.multiselect("Cliente", sorted([x for x in df.CLIENTE.unique() if x]), key=key_prefix+"cliente")
        modelo = st.multiselect("Modelo", sorted([x for x in df.MODELO.unique() if x]), key=key_prefix+"modelo")
        deposito = st.multiselect("Depósito", sorted([x for x in df.DEPOSITO.unique() if x]), key=key_prefix+"deposito")
        relgrp = st.multiselect("Grupo de relato", sorted([x for x in df.RELATO_GRUPO.unique() if x]), key=key_prefix+"relgrp")
        defgrp = st.multiselect("Grupo de defeito", sorted([x for x in df.DEFEITO_GRUPO.unique() if x]), key=key_prefix+"defgrp")
        if df.DATA_FAB.notna().any():
            dmin, dmax = df.DATA_FAB.min().date(), df.DATA_FAB.max().date()
            periodo = st.date_input("Período fabricação", value=(dmin, dmax), key=key_prefix+"periodo")
        else: periodo = None
    base = df.copy()
    if cliente: base = base[base.CLIENTE.isin(cliente)]
    if modelo: base = base[base.MODELO.isin(modelo)]
    if deposito: base = base[base.DEPOSITO.isin(deposito)]
    if relgrp: base = base[base.RELATO_GRUPO.isin(relgrp)]
    if defgrp: base = base[base.DEFEITO_GRUPO.isin(defgrp)]
    if periodo and isinstance(periodo, tuple) and len(periodo)==2:
        ini, fim = pd.to_datetime(periodo[0]), pd.to_datetime(periodo[1])
        base = base[base.DATA_FAB.isna() | ((base.DATA_FAB >= ini) & (base.DATA_FAB <= fim))]
    return base

def fig_layout(fig, h=360):
    fig.update_layout(template="plotly_dark", height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#f5f7fa"), margin=dict(l=10,r=10,t=56,b=24),
                      colorway=["#f15a24","#ff9d3b","#7d8b99","#2f80ed","#27ae60","#f2c94c"],
                      legend=dict(orientation="h", y=1.08, x=1, xanchor="right"))
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,.06)")
    return fig

def kpi(label, value, sub=""):
    st.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div><div class="sub">{sub}</div></div>', unsafe_allow_html=True)

def section(title):
    st.markdown(f'<div class="section">{title}</div>', unsafe_allow_html=True)

def quick_nav():
    section("Navegação rápida do sistema")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.page_link("pages/1_Analise_de_Relatos.py", label="Análise de Relatos", icon="🧾")
        st.markdown('<div class="note">Leitura da coluna I: Relato do Atendimento.</div>', unsafe_allow_html=True)
    with c2:
        st.page_link("pages/2_Relato_x_Defeito.py", label="Relato x Defeito", icon="⚡")
        st.markdown('<div class="note">Comparativo coluna I x coluna F.</div>', unsafe_allow_html=True)
    with c3:
        st.page_link("pages/3_Consulta_por_Serie.py", label="Consulta por Série", icon="🔎")
        st.markdown('<div class="note">Pesquisa por série, OS, código ou cliente.</div>', unsafe_allow_html=True)
    with c4:
        st.page_link("pages/4_Base_Analitica.py", label="Base Analítica", icon="📊")
        st.markdown('<div class="note">Tabela completa com filtros e exportação.</div>', unsafe_allow_html=True)

def flow_step(name, value, max_value):
    pct = 0 if max_value == 0 else max(4, int(value / max_value * 100))
    st.markdown(f'<div class="step"><div class="dot"></div><div class="stepname">{name}</div><div class="barwrap"><div class="bar" style="width:{pct}%"></div></div><div class="stepval">{value}</div></div>', unsafe_allow_html=True)

def top_bar(df, col, title, n=10, h=420):
    d = df[df[col] != ""].groupby(col, as_index=False).size().sort_values("size", ascending=False).head(n)
    if d.empty:
        st.info("Sem dados suficientes para exibir."); return
    fig = px.bar(d, x="size", y=col, orientation="h", text="size", title=title, labels={"size":"Qtd.", col:""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_layout(fig, h), use_container_width=True)

def export_button(df, name="base_filtrada.csv"):
    csv = df.to_csv(index=False, sep=";").encode("utf-8-sig")
    st.download_button("⬇️ Exportar base filtrada", csv, name, "text/csv")
