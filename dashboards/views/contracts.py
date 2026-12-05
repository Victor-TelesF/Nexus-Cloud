"""Contratações e portfólio: ritmo de contratação, serviços mais contratados e preços."""

import altair as alt
import pandas as pd
import streamlit as st

from .. import data, metrics, plots
from ..filters import Period
from ..formatting import formatar_br, percentual, reais, reais_compacto, reais_md, rotulo_mes


def render(period: Period) -> None:
    portfolio = data.load("commercial_performance", "active_contract_portfolio")
    cancelled = data.load("commercial_performance", "cancelled_contract_share").iloc[0]
    never = data.load("commercial_performance", "services_never_contracted")
    expired = data.load("commercial_performance", "expired_administratively_active_contracts")

    kpis = st.columns(4)
    kpis[0].metric("Contratos ativos", formatar_br(len(portfolio)), border=True)
    kpis[1].metric("Receita mensal contratada", reais_compacto(portfolio["Valor Mensal"].sum()), border=True,
                   help="Soma dos valores mensais da carteira ativa, a preços de catálogo.")
    kpis[2].metric("Contratos cancelados", percentual(cancelled["percentual_cancelado"], 2), border=True,
                   help=f"{formatar_br(cancelled['contratos_cancelados'])} de {formatar_br(cancelled['total_contratos'])}.")
    kpis[3].metric("Serviços nunca contratados", formatar_br(len(never)), border=True,
                   help=", ".join(never["nome_servico"]))

    _pace(period)
    st.divider()
    _services(portfolio)
    st.divider()
    _prices()

    with st.expander("Serviços nunca contratados e contratos vencidos ainda ativos"):
        st.markdown("**Serviços nunca contratados**")
        st.dataframe(never.rename(columns={"nome_servico": "Serviço", "categoria": "Categoria"}),
                     hide_index=True, width="stretch")
        if expired.empty:
            st.success("Nenhum contrato vencido segue como ativo.")
        else:
            st.dataframe(expired, hide_index=True, width="stretch")

    with st.expander("Explorar a carteira ativa"):
        services = st.multiselect("Serviço", sorted(portfolio["servico"].unique()), key="portfolio_services")
        search = st.text_input("Buscar empresa", key="portfolio_search")
        table = portfolio
        if services:
            table = table[table["servico"].isin(services)]
        if search:
            table = table[table["empresa"].str.contains(search, case=False, na=False)]
        st.caption(f"{formatar_br(len(table))} contratos · {reais_md(table['Valor Mensal'].sum(), 2)}/mês")
        st.dataframe(table, hide_index=True, width="stretch", column_config={
            "empresa": "Empresa", "servico": "Serviço",
            "Valor Mensal": st.column_config.NumberColumn("Valor mensal (R$)", format="localized"),
            "Data de contrato": st.column_config.DateColumn("Data de contrato", format="DD/MM/YYYY"),
        })


def _pace(period: Period) -> None:
    st.subheader("Contratações e novos cadastros por mês")
    starts = metrics.add_month(data.load("commercial_performance", "monthly_contract_starts"))
    registrations = metrics.add_month(data.load("customer_intelligence", "monthly_customer_registrations"))
    starts_shown, registrations_shown = period.clip(starts), period.clip(registrations)

    left, right = st.columns(2)
    with left:
        st.markdown("**Contratos iniciados**")
        st.altair_chart(
            plots.time_series(starts_shown, y="quantidade_contratos", y_title="Contratos iniciados",
                              formatter=formatar_br, partial=period.partial, y_format="d"),
            width="stretch",
        )
    with right:
        st.markdown("**Clientes cadastrados**")
        st.altair_chart(
            plots.time_series(registrations_shown, y="quantidade_clientes", y_title="Clientes cadastrados",
                              formatter=formatar_br, partial=period.partial, y_format="d"),
            width="stretch",
        )

    yearly = (
        starts.groupby(starts["data"].dt.year)["quantidade_contratos"].agg(["min", "max", "sum"])
        .join(registrations.groupby(registrations["data"].dt.year)["quantidade_clientes"].agg(["min", "max", "sum"]),
              suffixes=("_c", "_r"))
    )
    yearly.columns = ["Contratos: mínimo/mês", "Contratos: máximo/mês", "Contratos: total",
                      "Cadastros: mínimo/mês", "Cadastros: máximo/mês", "Cadastros: total"]
    yearly.index.name = "Ano"
    with st.expander("Resumo por ano (histórico completo)"):
        st.dataframe(yearly.reset_index().astype({"Ano": str}), hide_index=True, width="stretch")

    last_year = period.end.year
    year_starts = starts[starts["data"].dt.year == last_year].set_index("data")["quantidade_contratos"]
    year_regs = registrations[registrations["data"].dt.year == last_year].set_index("data")["quantidade_clientes"]
    if len(year_starts) > 1 and len(year_regs) > 1:
        st.info(
            f"**Divergência em {last_year}:** de {rotulo_mes(year_starts.index[0])} a {rotulo_mes(year_starts.index[-1])}, "
            f"os contratos iniciados foram de {formatar_br(year_starts.iloc[0])} para {formatar_br(year_starts.iloc[-1])}, "
            f"enquanto os novos clientes cadastrados foram de {formatar_br(year_regs.iloc[0])} para "
            f"{formatar_br(year_regs.iloc[-1])}. O crescimento vem de contratações da base existente, não de novos clientes."
        )


def _services(portfolio: pd.DataFrame) -> None:
    st.subheader("Serviços mais contratados")
    controls = st.columns([2, 2])
    metric = controls[0].radio("Medida", ["Contratos ativos", "Receita mensal contratada"], horizontal=True)
    top_n = controls[1].slider("Quantidade de serviços", 5, 20, 10)
    by_service = (
        portfolio.groupby("servico", as_index=False)
        .agg(contratos=("empresa", "size"), receita=("Valor Mensal", "sum"))
    )
    column, title, fmt = (("contratos", "Contratos ativos", formatar_br) if metric == "Contratos ativos"
                          else ("receita", "Receita mensal contratada (R$)", reais))
    shown = by_service.nlargest(top_n, column)
    st.altair_chart(
        plots.hbar(shown, category="servico", value=column, value_title=title, formatter=fmt,
                   x_format="~s"),
        width="stretch",
    )
    leader = shown.iloc[0]
    st.caption(f"{leader['servico']} lidera em {metric.lower()}: {fmt(leader[column])}.")


def _prices() -> None:
    st.subheader("Preços de catálogo por categoria")
    prices = data.load("commercial_performance", "service_prices_by_category").rename(columns={
        "Preço Médio": "media", "Menor Preço": "minimo", "Maior Preço": "maximo"})
    above = data.load("commercial_performance", "available_services_above_price_threshold")
    prices = prices.assign(
        _media=prices["media"].map(lambda v: reais(v, 2)),
        _minimo=prices["minimo"].map(lambda v: reais(v, 2)),
        _maximo=prices["maximo"].map(lambda v: reais(v, 2)),
    )
    base = alt.Chart(prices).encode(y=alt.Y("categoria:N", title=None, sort="-x"))
    tooltip = [alt.Tooltip("categoria:N", title="Categoria"), alt.Tooltip("_minimo:N", title="Menor"),
               alt.Tooltip("_media:N", title="Média"), alt.Tooltip("_maximo:N", title="Maior")]
    chart = alt.layer(
        base.mark_rule(strokeWidth=3).encode(
            x=alt.X("minimo:Q", title="Preço mensal (R$)", axis=plots.axis("~s")), x2="maximo:Q",
            color=alt.Color("categoria:N", scale=plots.category_scale(), legend=None), tooltip=tooltip),
        base.mark_circle(size=140, stroke="white", strokeWidth=2).encode(
            x="media:Q", color=alt.Color("categoria:N", scale=plots.category_scale(), legend=None),
            tooltip=tooltip),
    )
    left, right = st.columns([3, 2])
    with left:
        st.altair_chart(plots.finish(chart, 220), width="stretch")
        st.caption("A barra vai do menor ao maior preço da categoria; o ponto marca o preço médio.")
    with right:
        st.markdown(f"**Serviços acima do limite de preço ({len(above)})**")
        st.dataframe(above.rename(columns={"serviço": "Serviço", "categoria": "Categoria", "preço": "Preço (R$)"}),
                     hide_index=True, width="stretch", height=250,
                     column_config={"Preço (R$)": st.column_config.NumberColumn(format="localized")})
