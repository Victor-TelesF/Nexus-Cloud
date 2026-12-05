"""Visão geral: indicadores principais e as grandes linhas da operação."""

import streamlit as st

from .. import data, metrics, plots
from ..filters import Period
from ..formatting import formatar_br, percentual, reais, reais_compacto, reais_md


def render(period: Period) -> None:
    revenue = metrics.monthly_revenue(data.load("revenue_analytics", "monthly_cash_receipts"))
    by_category = data.load("revenue_analytics", "cash_receipts_by_service_category")
    portfolio = data.load("commercial_performance", "active_contract_portfolio")
    economics = data.load("operational_economics", "monthly_contracted_revenue_and_estimated_cost").iloc[0]
    overdue_rate = data.load("financial_risk", "overdue_share_by_billed_amount").iloc[0]
    mean_delay = data.load("financial_risk", "mean_late_payment_days").iloc[0, 0]
    cancelled = data.load("commercial_performance", "cancelled_contract_share").iloc[0]
    top5 = data.load("revenue_analytics", "top_five_customer_revenue_concentration").iloc[0]

    total_received = revenue["receita"].sum()
    margin_pct = economics["margem"] / economics["preco"] * 100

    row1 = st.columns(4)
    row1[0].metric("Receita recebida (histórico)", reais_compacto(total_received), border=True,
                   help=f"Soma de {reais(total_received, 2)} em pagamentos com status pago, por data de pagamento.")
    row1[1].metric("Receita mensal contratada", reais_compacto(economics["preco"]), border=True,
                   help="Carteira ativa a preços atuais de catálogo.")
    row1[2].metric("Contribuição estimada / mês", reais_compacto(economics["margem"]),
                   f"{percentual(margin_pct)} da receita contratada", delta_color="off", border=True,
                   help="Receita contratada menos o custo mensal de catálogo; o custo é estimado.")
    row1[3].metric("Contratos ativos", formatar_br(len(portfolio)), border=True)

    row2 = st.columns(4)
    row2[0].metric("Saldo atrasado", reais_compacto(overdue_rate["Total Atrasado"]),
                   f"{percentual(overdue_rate['taxa_inadimplencia'], 2)} do cobrado", delta_color="off", border=True)
    row2[1].metric("Atraso médio", f"{formatar_br(mean_delay, 1)} dias", border=True,
                   help="Média de dias de atraso das cobranças quitadas após o vencimento.")
    row2[2].metric("Contratos cancelados", percentual(cancelled["percentual_cancelado"], 2),
                   f"{formatar_br(cancelled['contratos_cancelados'])} de {formatar_br(cancelled['total_contratos'])}",
                   delta_color="off", border=True)
    row2[3].metric("Top 5 clientes na receita", percentual(top5["Percentual de contribuição"], 2),
                   "sem dependência de um cliente", delta_color="off", border=True)

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Evolução mensal da receita recebida")
        shown = period.clip(revenue)
        st.altair_chart(
            plots.time_series(shown, y="receita", y_title="Receita recebida (R$)", formatter=reais,
                              partial=period.partial),
            width="stretch",
        )
    with right:
        st.subheader("Receita por categoria")
        st.altair_chart(
            plots.hbar(
                by_category, category="categoria", value="receita_por_categoria",
                value_title="Receita recebida (R$)", formatter=reais, color_by_category=True, height=320,
            ),
            width="stretch",
        )

    top_two = by_category.nlargest(2, "percentual")
    phases = metrics.revenue_phases(revenue)
    st.subheader("Principais leituras")
    st.markdown(
        f"- **Receita:** {reais_md(total_received, 2)} recebidos entre {revenue['data'].min():%m/%Y} e "
        f"{revenue['data'].max():%m/%Y}. "
        f"{' e '.join(top_two['categoria'])} concentram {percentual(top_two['percentual'].sum(), 1)}.\n"
        f"- **Crescimento:** a receita cresceu em três fases, com desaceleração entre out/2024 e set/2025 "
        f"(×{formatar_br(phases.loc[1, 'Multiplicador'], 1)}), depois retomou "
        f"(×{formatar_br(phases.loc[2, 'Multiplicador'], 1)}) sem nenhum mês de queda.\n"
        f"- **Risco:** {percentual(overdue_rate['taxa_inadimplencia'], 2)} do valor cobrado está atrasado "
        f"({reais_md(overdue_rate['Total Atrasado'], 2)}), espalhado por muitos clientes.\n"
        f"- **Cuidado:** a receita mensal contratada e o custo usam preços de catálogo atuais; "
        f"o mês parcial não deve ser comparado com os anteriores."
    )
