"""Dashboard Streamlit da Nexus Cloud.

Executar a partir da raiz do projeto:
    uv run --locked python -m streamlit run dashboards/app.py --server.address 127.0.0.1

Lê os CSVs de reports/datasets, gerados pelas consultas de sql/analysis; não precisa do banco.
"""

from pathlib import Path
import sys

import streamlit as st

# O Streamlit coloca no sys.path a pasta do script, não a raiz do projeto. Sem isto, `from dashboards import ...`
# só funcionaria com `python -m streamlit`; assim o app também sobe no Streamlit Community Cloud.
ROOT = str(Path(__file__).resolve().parents[1])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dashboards import data, metrics  # noqa: E402
from dashboards.filters import sidebar_period  # noqa: E402
from dashboards.formatting import reais  # noqa: E402
from dashboards.views import contracts, customers, operations, overview, revenue, risk  # noqa: E402

st.set_page_config(page_title="Nexus Cloud · Analytics", page_icon="☁️", layout="wide")

st.title("☁️ Nexus Cloud — Business & Financial Analytics")
st.caption("Provedora fictícia de infraestrutura em nuvem B2B · dados sintéticos")

try:
    data_base = data.load_data_base()
    monthly = metrics.monthly_revenue(data.load("revenue_analytics", "monthly_cash_receipts"))
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()

partial = metrics.partial_month(data_base)
st.sidebar.header("Filtros")
period = sidebar_period(list(monthly["data"]), partial)
st.sidebar.divider()
st.sidebar.caption(
    f"Data-base da carga: **{data_base:%d/%m/%Y}**  \n"
    f"Receita recebida no histórico: **{reais(monthly['receita'].sum(), 2)}**  \n"
    "Fonte: `reports/datasets/` (CSVs das consultas em `sql/analysis`)."
)

tab_overview, tab_revenue, tab_contracts, tab_customers, tab_risk, tab_operations = st.tabs(
    ["Visão geral", "Receita", "Contratações e portfólio", "Clientes", "Risco financeiro", "Operação e margem"]
)
with tab_overview:
    overview.render(period)
with tab_revenue:
    revenue.render(period, partial)
with tab_contracts:
    contracts.render(period)
with tab_customers:
    customers.render()
with tab_risk:
    risk.render()
with tab_operations:
    operations.render()
