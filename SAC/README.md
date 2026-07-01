# GNO SAC Analytics - Indústria 4.0

Dashboard em Python/Streamlit para monitoramento dos fornos que retornaram ao SAC.

## Destaques da versão 2.0

- Cockpit executivo em conceito Indústria 4.0.
- Menu lateral customizado com logo GNO no topo.
- Leitura automática da base Excel em `data/`.
- Sem botão de upload.
- Análise da coluna I: Relato do Atendimento.
- Comparativo Relato do Atendimento x Defeito apresentado na OS.
- Consulta por série, OS, código ou cliente.
- Base analítica exportável.
- Nova aba **Plano de Ação 5W2H** para os top defeitos.
- Plano persistente salvo em `data/plano_acao_5w2h.csv`.
- Tabela editável, indicadores de execução e cronograma tipo Gantt.

## Como executar

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Estrutura

```text
dashboard_fornos_sac/
├── app.py
├── shared.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
├── assets/
│   └── logo_gno.png
└── data/
    ├── FORNOS_ASSIST_TECN_RDO_GERAL_ATUALIZADA.xlsx
    └── plano_acao_5w2h.csv (criado após salvar ações)
```

## Ajuste v2.1
- Incluído botão de drill-down para a categoria **OUTROS** nos gráficos de defeitos e relatos.
- Ao clicar em **Ver detalhes de OUTROS**, o sistema abre a **Base Analítica** já filtrada, mostrando exatamente quais registros compõem essa conta.
- Exportação da base filtrada mantida.
