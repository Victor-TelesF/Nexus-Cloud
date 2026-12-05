"""Economia operacional: capacidade de servidores, receita contratada e custo estimado."""

import altair as alt
import pandas as pd
import streamlit as st

from .. import data, plots
from ..formatting import formatar_br, percentual, reais, reais_compacto, rotulo_mes

SERIES_COLORS = alt.Scale(
    domain=["Faturamento", "Custo estimado", "Margem"],
    range=[plots.PRIMARY, plots.SECONDARY, "#00b894"],
)


def render() -> None:
    capacity = data.load("operational_economics", "active_server_capacity").iloc[0]
    economics = data.load("operational_economics", "monthly_contracted_revenue_and_estimated_cost").iloc[0]
    monthly = data.load("operational_economics", "contract_cost_exploration_2026")
    monthly.columns = ["ano", "mes", "Faturamento", "Custo estimado", "Margem"]

    margin_pct = economics["margem"] / economics["preco"] * 100
    kpis = st.columns(5)
    kpis[0].metric("Servidores ativos", formatar_br(capacity.iloc[0]), border=True)
    kpis[1].metric("Capacidade total", f"{formatar_br(capacity.iloc[1], 2)} TB", border=True)
    kpis[2].metric("Receita contratada / mês", reais_compacto(economics["preco"]), border=True)
    kpis[3].metric("Custo estimado / mês", reais_compacto(economics["custo"]), border=True)
    kpis[4].metric("Margem estimada", percentual(margin_pct, 1), reais_compacto(economics["margem"]),
                   delta_color="off", border=True)

    st.subheader("Faturamento, custo estimado e margem em 2026")
    monthly = monthly.assign(
        data=pd.to_datetime({"year": monthly["ano"], "month": monthly["mes"], "day": 1}),
        margem_pct=monthly["Margem"] / monthly["Faturamento"] * 100,
    )
    long = monthly.melt(id_vars=["data", "margem_pct"], value_vars=["Faturamento", "Custo estimado", "Margem"],
                        var_name="serie", value_name="valor")
    long = long.assign(
        _mes=long["data"].map(rotulo_mes),
        _valor=long["valor"].map(reais),
        _margem=long["margem_pct"].map(lambda v: percentual(v, 1)),
    )
    chart = (
        alt.Chart(long)
        .mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=60, filled=True))
        .encode(
            x=alt.X("data:T", title=None, axis=alt.Axis(format="%m/%Y", tickCount="month")),
            y=alt.Y("valor:Q", title="R$ por mês", axis=alt.Axis(format="~s")),
            color=alt.Color("serie:N", scale=SERIES_COLORS),
            tooltip=[alt.Tooltip("_mes:N", title="Mês"), alt.Tooltip("serie:N", title="Série"),
                     alt.Tooltip("_valor:N", title="Valor"), alt.Tooltip("_margem:N", title="Margem sobre faturamento")],
        )
    )
    st.altair_chart(plots.finish(chart, 340), width="stretch")
    st.caption(
        f"A margem fica estável em torno de {percentual(monthly['margem_pct'].mean(), 1)} do faturamento, porque "
        "o custo é estimado a partir do custo mensal de catálogo de cada serviço."
    )
    st.warning(
        "Custos históricos e utilização real de infraestrutura não existem na base: o custo é uma estimativa, "
        "e o faturamento usa preços de catálogo atuais e o status administrativo dos contratos. "
        "Por isso não coincide com a receita efetivamente recebida."
    )
