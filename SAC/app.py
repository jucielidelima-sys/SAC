import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from shared import (
    setup_page, load_data, sidebar_filters, kpi, section, flow_step,
    fig_layout, top_bar, export_button, BASE_FILE, LOGO_FILE
)

PAGES = [
    "Dashboard Executivo",
    "Plano de Acao",
    "Analise de Relatos",
    "Relato x Defeito",
    "Consulta por Serie",
    "Base Analitica",
]

setup_page("CENTRAL SAC FORNOS | INDUSTRIA 4.0", "Cockpit executivo para monitoramento de retorno ao SAC, gargalos, reparos, relatos e defeitos.")

if not BASE_FILE.exists():
    st.error("Base de dados nao encontrada na pasta data/.")
    st.stop()

if "page" not in st.session_state:
    st.session_state.page = PAGES[0]

with st.sidebar:
    import base64
    logo_html = ""
    if LOGO_FILE.exists():
        logo_b64 = base64.b64encode(LOGO_FILE.read_bytes()).decode("utf-8")
        logo_html = f'<div class="side-logo-wrap"><img src="data:image/png;base64,{logo_b64}" /></div>'
    st.markdown(f'<div class="side-logo-box">{logo_html}<div class="side-system-name">GNO SAC Analytics</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="side-title">MENU OPERACIONAL</div>', unsafe_allow_html=True)
    for page in PAGES:
        if st.button(page, key=f"nav_{page}", use_container_width=True):
            st.session_state.page = page
            st.rerun()
    st.markdown("---")

df = load_data()

# Filtros globais aparecem abaixo do menu e logo.
base = sidebar_filters(df, "global_")


def abrir_detalhe_outros(coluna: str, label: str):
    """Cria um atalho de drill-down para a categoria OUTROS.
    Ao clicar, direciona para a Base Analitica já filtrada.
    """
    qtd = int((base[coluna] == "Outros").sum()) if coluna in base.columns else 0
    if qtd > 0:
        if st.button(f"Ver detalhes de OUTROS ({qtd}) - {label}", key=f"drill_outros_{coluna}_{label}", use_container_width=True):
            st.session_state.drill_coluna = coluna
            st.session_state.drill_valor = "Outros"
            st.session_state.drill_label = label
            st.session_state.page = "Base Analitica"
            st.rerun()


def aplicar_drilldown(base_df: pd.DataFrame) -> pd.DataFrame:
    """Aplica filtro vindo do clique em OUTROS e mostra opção para limpar."""
    col = st.session_state.get("drill_coluna")
    val = st.session_state.get("drill_valor")
    label = st.session_state.get("drill_label", "")
    if col and val and col in base_df.columns:
        filtrado = base_df[base_df[col] == val].copy()
        st.markdown(
            f'<div class="note"><b>Filtro aplicado:</b> {label} = {val} | Registros encontrados: {len(filtrado)}</div>',
            unsafe_allow_html=True
        )
        if st.button("Limpar filtro OUTROS", use_container_width=False):
            for k in ["drill_coluna", "drill_valor", "drill_label"]:
                st.session_state.pop(k, None)
            st.rerun()
        return filtrado
    return base_df


def page_dashboard(base: pd.DataFrame):
    total = len(base)
    gargalo = int(base.GARGALO_PECAS.sum())
    reparado = int(base.REPARADO_TESTADO.sum())
    sem_os = int(base.SEM_OS.sum())
    modelos = base.MODELO.replace("", np.nan).nunique()
    defeitos = base.DEFEITO.replace("", np.nan).nunique()
    indice = max(0, min(100, 100 - (gargalo/total*55 if total else 0) - (sem_os/total*25 if total else 0)))
    criticidade = (base.DEF_ELETRICO.sum() + base.DEF_PAINEL.sum()) / total * 100 if total else 0

    c = st.columns(6)
    with c[0]: kpi("Fornos SAC", f"{total}", "base filtrada")
    with c[1]: kpi("Saude operacional", f"{indice:.0f}%", "indice executivo")
    with c[2]: kpi("Gargalo pecas", f"{gargalo}", "estoque / ATWEB")
    with c[3]: kpi("Reparos e testes", f"{reparado}", "tratativa tecnica")
    with c[4]: kpi("Modelos", f"{modelos}", "mix impactado")
    with c[5]: kpi("Criticidade eletrica", f"{criticidade:.0f}%", "painel / liga / resistencia")

    section("Fluxo operacional SAC")
    left, right = st.columns([1.2, .8])
    with left:
        st.markdown('<div class="flow">', unsafe_allow_html=True)
        etapas = {
            "Entrada registrada": total,
            "Diagnostico tecnico": int((base.DIAGNOSTICO != "").sum()),
            "Relato de atendimento": int((base.RELATO != "").sum()),
            "Gargalo pecas / ATWEB": gargalo,
            "Reparo / teste realizado": reparado,
        }
        maxv = max(etapas.values()) if etapas else 0
        for n, v in etapas.items():
            flow_step(n, v, maxv)
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=indice, number={"suffix":"%"},
            title={"text":"Saude do SAC"},
            gauge={"axis":{"range":[0,100]}, "bar":{"color":"#f15a24"},
            "steps":[{"range":[0,55],"color":"rgba(255,255,255,.08)"},
                     {"range":[55,80],"color":"rgba(255,157,59,.18)"},
                     {"range":[80,100],"color":"rgba(39,174,96,.18)"}]}
        ))
        st.plotly_chart(fig_layout(gauge, 310), use_container_width=True)
        st.markdown(f'<span class="badge">{defeitos} defeitos</span><span class="badge">{sem_os} sem OS</span><span class="badge">{base.RELATO_GRUPO.nunique()} grupos de relato</span>', unsafe_allow_html=True)

    section("Onde atuar primeiro")
    a, b = st.columns(2)
    with a:
        top_bar(base, "DEFEITO_GRUPO", "Defeitos agrupados - foco tecnico", 8, 390)
        abrir_detalhe_outros("DEFEITO_GRUPO", "Defeitos agrupados")
    with b:
        top_bar(base, "RELATO_GRUPO", "Relatos de atendimento - acao executada", 8, 390)
        abrir_detalhe_outros("RELATO_GRUPO", "Relatos de atendimento")

    section("Tendencia e mix")
    t1, t2 = st.columns([1.05, .95])
    with t1:
        mes = base[base.MES != "SEM DATA"].groupby("MES", as_index=False).agg(Entradas=("COD","count"), Gargalo=("GARGALO_PECAS","sum"), Tratadas=("REPARADO_TESTADO","sum")).sort_values("MES")
        if not mes.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=mes.MES, y=mes.Entradas, mode="lines+markers", name="Entradas", line=dict(width=4)))
            fig.add_trace(go.Bar(x=mes.MES, y=mes.Gargalo, name="Gargalos", opacity=.8))
            fig.add_trace(go.Bar(x=mes.MES, y=mes.Tratadas, name="Tratadas", opacity=.45))
            fig.update_layout(title="Linha temporal SAC", barmode="group", yaxis_title="Qtd.", xaxis_title="Mes")
            st.plotly_chart(fig_layout(fig, 420), use_container_width=True)
        else:
            st.info("Sem datas para tendencia.")
    with t2:
        top_bar(base, "MODELO", "Modelos com maior entrada SAC", 10, 420)

    section("Acesso rapido")
    n1, n2, n3, n4 = st.columns(4)
    cards = [
        (n1, "Plano de Acao", "5W2H dos top defeitos com prazo, status e responsavel."),
        (n2, "Analise de Relatos", "Leitura da coluna I: Relato do Atendimento."),
        (n3, "Relato x Defeito", "Comparativo entre coluna I e coluna F."),
        (n4, "Consulta por Serie", "Pesquisa por serie, OS, codigo ou cliente."),
    ]
    for col, title, desc in cards:
        with col:
            st.markdown(f'<div class="nav-card"><div class="nav-title">{title}</div><div class="nav-desc">{desc}</div></div>', unsafe_allow_html=True)
            if st.button(f"Abrir {title}", key=f"open_{title}", use_container_width=True):
                st.session_state.page = title
                st.rerun()



PLANO_FILE = BASE_FILE.parent / "plano_acao_5w2h.csv"

PLANO_COLS = [
    "Defeito", "Ocorrencias", "Prioridade", "What_O_que", "Why_Porque",
    "Where_Onde", "Who_Responsavel", "When_Prazo", "How_Como",
    "How_Much_Custo", "Status", "Eficacia", "Observacoes", "Evidencia"
]


def normalizar_plano(plano: pd.DataFrame) -> pd.DataFrame:
    """Padroniza o arquivo do plano antes de abrir no Streamlit.
    Isso evita erro no st.data_editor quando o CSV fica com datas, números
    ou textos misturados depois de alguma edição.
    """
    if plano is None or plano.empty:
        return pd.DataFrame(columns=PLANO_COLS)

    plano = plano.copy()
    plano = plano.loc[:, ~plano.columns.duplicated()].copy()

    for col in PLANO_COLS:
        if col not in plano.columns:
            plano[col] = ""

    plano = plano[PLANO_COLS]

    # Mantém tudo como texto para o editor não quebrar por incompatibilidade de tipo.
    for col in plano.columns:
        plano[col] = plano[col].fillna("").astype(str)

    plano["Ocorrencias"] = plano["Ocorrencias"].replace({"nan": "", "NaT": ""})
    plano["When_Prazo"] = plano["When_Prazo"].replace({"NaT": "", "nan": "", "None": ""})

    # Normaliza opções que podem ter sido digitadas de forma diferente.
    plano["Prioridade"] = plano["Prioridade"].replace({"Média": "Media", "media": "Media", "alta": "Alta", "baixa": "Baixa"})
    plano.loc[~plano["Prioridade"].isin(["Alta", "Media", "Baixa"]), "Prioridade"] = "Media"

    plano["Status"] = plano["Status"].replace({"Não iniciado": "Nao iniciado", "Concluído": "Concluido"})
    plano.loc[~plano["Status"].isin(["Nao iniciado", "Em andamento", "Aguardando", "Concluido"]), "Status"] = "Nao iniciado"

    plano["Eficacia"] = plano["Eficacia"].replace({"Não avaliada": "Nao avaliada", "Não eficaz": "Nao eficaz"})
    plano.loc[~plano["Eficacia"].isin(["Nao avaliada", "Eficaz", "Parcial", "Nao eficaz"]), "Eficacia"] = "Nao avaliada"

    return plano


def _prioridade(qtd, total):
    pct = (qtd / total * 100) if total else 0
    if pct >= 20 or qtd >= 20:
        return "Alta"
    if pct >= 8 or qtd >= 8:
        return "Media"
    return "Baixa"


def carregar_plano(base: pd.DataFrame) -> pd.DataFrame:
    total = len(base)
    top = (base[base.DEFEITO_GRUPO.ne("")]
           .groupby("DEFEITO_GRUPO", as_index=False)
           .size()
           .sort_values("size", ascending=False)
           .head(10))
    sugestoes = pd.DataFrame({
        "Defeito": top["DEFEITO_GRUPO"] if not top.empty else [],
        "Ocorrencias": top["size"] if not top.empty else [],
    })
    if not sugestoes.empty:
        sugestoes["Prioridade"] = sugestoes["Ocorrencias"].apply(lambda v: _prioridade(v, total))
        sugestoes["What_O_que"] = ""
        sugestoes["Why_Porque"] = ""
        sugestoes["Where_Onde"] = "SAC / Engenharia / Qualidade"
        sugestoes["Who_Responsavel"] = ""
        sugestoes["When_Prazo"] = pd.NaT
        sugestoes["How_Como"] = ""
        sugestoes["How_Much_Custo"] = ""
        sugestoes["Status"] = "Nao iniciado"
        sugestoes["Eficacia"] = "Nao avaliada"
        sugestoes["Observacoes"] = ""
        sugestoes["Evidencia"] = ""

    if PLANO_FILE.exists():
        plano = pd.read_csv(PLANO_FILE)
        if "When_Prazo" in plano.columns:
            plano["When_Prazo"] = pd.to_datetime(plano["When_Prazo"], errors="coerce")
        # Atualiza ocorrencias/prioridade dos defeitos ja existentes e inclui novos top defeitos.
        if not sugestoes.empty:
            mapa_qtd = dict(zip(sugestoes["Defeito"], sugestoes["Ocorrencias"]))
            mapa_pri = dict(zip(sugestoes["Defeito"], sugestoes["Prioridade"]))
            if "Defeito" in plano.columns:
                plano["Ocorrencias"] = plano.apply(lambda r: mapa_qtd.get(r.get("Defeito"), r.get("Ocorrencias", 0)), axis=1)
                plano["Prioridade"] = plano.apply(lambda r: mapa_pri.get(r.get("Defeito"), r.get("Prioridade", "Media")), axis=1)
                novos = sugestoes[~sugestoes["Defeito"].isin(plano["Defeito"].astype(str))]
                plano = pd.concat([plano, novos], ignore_index=True)
        return normalizar_plano(plano)
    return normalizar_plano(sugestoes)


def salvar_plano(plano: pd.DataFrame):
    PLANO_FILE.parent.mkdir(exist_ok=True)
    out = normalizar_plano(plano)
    # Grava prazo em formato simples; texto inválido fica em branco.
    datas = pd.to_datetime(out["When_Prazo"], errors="coerce", dayfirst=True)
    out["When_Prazo"] = datas.dt.strftime("%Y-%m-%d").fillna("")
    out.to_csv(PLANO_FILE, index=False)


def page_plano_acao(base: pd.DataFrame):
    section("Plano de Acao 5W2H - Top Defeitos")
    plano = carregar_plano(base)
    hoje = pd.Timestamp.today().normalize()
    prazo = pd.to_datetime(plano.get("When_Prazo"), errors="coerce", dayfirst=True) if not plano.empty else pd.Series(dtype="datetime64[ns]")
    status = plano.get("Status", pd.Series(dtype=str)).fillna("").astype(str) if not plano.empty else pd.Series(dtype=str)
    abertas = int((~status.eq("Concluido")).sum()) if len(status) else 0
    andamento = int(status.eq("Em andamento").sum()) if len(status) else 0
    concluidas = int(status.eq("Concluido").sum()) if len(status) else 0
    atrasadas = int(((prazo < hoje) & (~status.eq("Concluido"))).sum()) if len(plano) else 0
    execucao = (concluidas / len(plano) * 100) if len(plano) else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: kpi("Acoes abertas", abertas, "pendentes")
    with c2: kpi("Em andamento", andamento, "em execucao")
    with c3: kpi("Concluidas", concluidas, "finalizadas")
    with c4: kpi("Atrasadas", atrasadas, "prazo vencido")
    with c5: kpi("Execucao", f"{execucao:.0f}%", "concluidas / total")

    st.markdown('<div class="note"><b>Use esta tela para registrar as ações corretivas dos defeitos mais recorrentes.</b> Os top defeitos vêm automaticamente do Pareto da base filtrada. Preencha responsável, prazo, ação, causa e acompanhamento, depois clique em salvar.</div>', unsafe_allow_html=True)

    if plano.empty:
        st.info("Nao ha defeitos suficientes na base filtrada para montar o plano de acao.")
        return

    # Ordenacao executiva
    ordem_status = {"Atrasado": 0, "Nao iniciado": 1, "Em andamento": 2, "Aguardando": 3, "Concluido": 4}
    plano = normalizar_plano(plano)
    plano["_ordem_prioridade"] = plano["Prioridade"].map({"Alta": 0, "Media": 1, "Baixa": 2}).fillna(3)
    plano["_ocorr_num"] = pd.to_numeric(plano["Ocorrencias"], errors="coerce").fillna(0)
    plano = plano.sort_values(["_ordem_prioridade", "_ocorr_num"], ascending=[True, False]).drop(columns=["_ordem_prioridade", "_ocorr_num"]).reset_index(drop=True)

    section("Tabela editavel do plano")
    editado = st.data_editor(
        plano,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        column_config={
            "Defeito": st.column_config.TextColumn("Defeito", disabled=True),
            "Ocorrencias": st.column_config.TextColumn("Ocorrencias", disabled=True),
            "Prioridade": st.column_config.SelectboxColumn("Prioridade", options=["Alta", "Media", "Baixa"]),
            "What_O_que": st.column_config.TextColumn("What | O que fazer", width="large"),
            "Why_Porque": st.column_config.TextColumn("Why | Por que", width="large"),
            "Where_Onde": st.column_config.TextColumn("Where | Onde"),
            "Who_Responsavel": st.column_config.TextColumn("Who | Responsavel"),
            "When_Prazo": st.column_config.TextColumn("When | Prazo (dd/mm/aaaa)"),
            "How_Como": st.column_config.TextColumn("How | Como fazer", width="large"),
            "How_Much_Custo": st.column_config.TextColumn("How much | Custo"),
            "Status": st.column_config.SelectboxColumn("Status", options=["Nao iniciado", "Em andamento", "Aguardando", "Concluido"]),
            "Eficacia": st.column_config.SelectboxColumn("Eficacia", options=["Nao avaliada", "Eficaz", "Parcial", "Nao eficaz"]),
            "Observacoes": st.column_config.TextColumn("Observacoes", width="large"),
            "Evidencia": st.column_config.TextColumn("Evidencia / link"),
        },
        key="editor_plano_acao"
    )

    b1, b2 = st.columns([.18, .82])
    with b1:
        if st.button("Salvar plano", use_container_width=True, type="primary"):
            salvar_plano(editado)
            st.success("Plano de acao salvo em data/plano_acao_5w2h.csv")
    with b2:
        st.download_button(
            "Baixar plano em CSV",
            editado.to_csv(index=False).encode("utf-8-sig"),
            "plano_acao_5w2h.csv",
            "text/csv",
            use_container_width=True
        )

    section("Cronograma das acoes")
    gantt = editado.copy()
    gantt["When_Prazo"] = pd.to_datetime(gantt["When_Prazo"], errors="coerce")
    gantt = gantt[gantt["When_Prazo"].notna()]
    if not gantt.empty:
        gantt["Inicio"] = hoje
        gantt["Fim"] = gantt["When_Prazo"]
        gantt.loc[gantt["Fim"] < gantt["Inicio"], "Inicio"] = gantt["Fim"] - pd.Timedelta(days=1)
        fig = px.timeline(gantt, x_start="Inicio", x_end="Fim", y="Defeito", color="Status", title="Gantt do plano de acao", hover_data=["Who_Responsavel", "Prioridade", "What_O_que"])
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_layout(fig, 430), use_container_width=True)
    else:
        st.info("Preencha os prazos para visualizar o cronograma.")

    section("Top defeitos que alimentam o plano")
    top_bar(base, "DEFEITO_GRUPO", "Pareto operacional dos defeitos", 10, 420)
    abrir_detalhe_outros("DEFEITO_GRUPO", "Defeitos agrupados")


def page_relato(base: pd.DataFrame):
    section("Analise da coluna I - Relato do Atendimento")
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi("Registros", len(base), "base filtrada")
    with c2: kpi("Com relato", int((base.RELATO != "").sum()), "coluna I preenchida")
    with c3: kpi("Sem relato", int((base.RELATO == "").sum()), "sem informacao")
    with c4: kpi("Grupos", base.RELATO_GRUPO.nunique(), "classificacao automatica")

    a, b = st.columns([1.15, .85])
    with a:
        top_bar(base, "RELATO_GRUPO", "Principais grupos de relato", 12, 470)
        abrir_detalhe_outros("RELATO_GRUPO", "Relatos de atendimento")
    with b:
        d = base[base.RELATO_GRUPO != ""].groupby("RELATO_GRUPO", as_index=False).size().sort_values("size", ascending=False).head(8)
        if not d.empty:
            fig = px.pie(d, names="RELATO_GRUPO", values="size", hole=.62, title="Participacao por grupo")
            st.plotly_chart(fig_layout(fig, 470), use_container_width=True)

    section("Relatos mais frequentes")
    d = base[base.RELATO != ""].groupby("RELATO", as_index=False).size().sort_values("size", ascending=False).head(20)
    st.dataframe(d.rename(columns={"RELATO":"Relato do atendimento", "size":"Qtd."}), use_container_width=True, hide_index=True)


def page_relato_defeito(base: pd.DataFrame):
    section("Comparativo Relato do Atendimento x Defeito apresentado na OS")

    # Visão solicitada: duas colunas, comparando exatamente o defeito informado na OS
    # com o relato do atendimento. Mantém o texto original da base para facilitar auditoria.
    comparativo = base.copy()
    comparativo["Defeito apresentado na OS"] = comparativo["DEFEITO"].replace("", "Sem defeito informado")
    comparativo["Relato do atendimento"] = comparativo["RELATO"].replace("", "Sem relato")
    comparativo_duas_colunas = comparativo[["Defeito apresentado na OS", "Relato do atendimento"]].copy()

    matriz = base.groupby(["DEFEITO_GRUPO", "RELATO_GRUPO"], as_index=False).size().sort_values("size", ascending=False)
    c1, c2, c3 = st.columns(3)
    with c1: kpi("Registros comparados", len(comparativo_duas_colunas), "defeito x relato")
    with c2: kpi("Defeitos", base.DEFEITO_GRUPO.nunique(), "grupos")
    with c3: kpi("Relatos", base.RELATO_GRUPO.nunique(), "grupos")

    section("Duas colunas - Defeito x Relato")
    st.markdown('<div class="note"><b>Comparativo direto:</b> coluna F da base (Defeito apresentado na OS) versus coluna I (Relato do Atendimento).</div>', unsafe_allow_html=True)
    st.dataframe(comparativo_duas_colunas, use_container_width=True, hide_index=True, height=420)
    st.download_button(
        "Baixar comparativo Defeito x Relato",
        comparativo_duas_colunas.to_csv(index=False).encode("utf-8-sig"),
        "comparativo_defeito_x_relato.csv",
        "text/csv",
        use_container_width=True
    )

    section("Analise agrupada")
    left, right = st.columns([1.1, .9])
    with left:
        top = matriz.head(15).copy()
        if not top.empty:
            top["COMBINACAO"] = top["DEFEITO_GRUPO"] + " -> " + top["RELATO_GRUPO"]
            fig = px.bar(top, x="size", y="COMBINACAO", orientation="h", text="size", title="Top combinacoes entre defeito e relato", labels={"size":"Qtd.", "COMBINACAO":""})
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig_layout(fig, 560), use_container_width=True)
    with right:
        piv = pd.pivot_table(base, index="DEFEITO_GRUPO", columns="RELATO_GRUPO", values="COD", aggfunc="count", fill_value=0)
        if not piv.empty:
            fig = px.imshow(piv, text_auto=True, aspect="auto", title="Mapa de calor: Defeito x Relato")
            st.plotly_chart(fig_layout(fig, 560), use_container_width=True)

    section("Base cruzada agrupada")
    st.dataframe(matriz.rename(columns={"DEFEITO_GRUPO":"Defeito apresentado na OS", "RELATO_GRUPO":"Relato do atendimento", "size":"Qtd."}), use_container_width=True, hide_index=True)


def page_consulta(base: pd.DataFrame):
    section("Consulta por Serie, OS, Codigo ou Cliente")
    termo = st.text_input("Digite parte da serie, OS, codigo ou cliente")
    consulta = base.copy()
    if termo:
        t = termo.upper().strip()
        consulta = consulta[
            consulta.SERIE.str.contains(t, na=False) |
            consulta.OS.str.contains(t, na=False) |
            consulta.COD.astype(str).str.contains(t, na=False) |
            consulta.CLIENTE.str.contains(t, na=False)
        ]
    kpi("Registros encontrados", len(consulta), "resultado da pesquisa")
    cols = ["COD", "CLIENTE", "PRODUTO", "MODELO", "SERIE", "OS", "DATA_FAB", "DEFEITO", "RELATO", "DIAGNOSTICO", "DEPOSITO", "STATUS"]
    st.dataframe(consulta[cols], use_container_width=True, hide_index=True)
    export_button(consulta, "consulta_sac_fornos.csv")


def page_base(base: pd.DataFrame):
    section("Base analitica")
    st.caption("Base completa filtrada, com classificacoes automaticas para analise executiva.")
    base_visual = aplicar_drilldown(base)
    cols_preferenciais = ["COD", "CLIENTE", "PRODUTO", "MODELO", "SERIE", "OS", "DATA_FAB", "DEFEITO", "DEFEITO_GRUPO", "RELATO", "RELATO_GRUPO", "DIAGNOSTICO", "DEPOSITO", "STATUS"]
    cols = [c for c in cols_preferenciais if c in base_visual.columns]
    demais = [c for c in base_visual.columns if c not in cols]
    st.dataframe(base_visual[cols + demais], use_container_width=True, hide_index=True)
    export_button(base_visual, "base_sac_fornos_filtrada.csv")


page = st.session_state.page
if page == "Dashboard Executivo":
    page_dashboard(base)
elif page == "Plano de Acao":
    page_plano_acao(base)
elif page == "Analise de Relatos":
    page_relato(base)
elif page == "Relato x Defeito":
    page_relato_defeito(base)
elif page == "Consulta por Serie":
    page_consulta(base)
elif page == "Base Analitica":
    page_base(base)
