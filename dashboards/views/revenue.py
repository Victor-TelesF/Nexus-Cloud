"""Receita: evolução mensal, mix por categoria, setores e concentração em clientes."""

import altair as alt
import pandas as pd
import streamlit as st

from .. import data, metrics, plots
from ..filters import Period
from ..formatting import formatar_br, percentual, reais, reais_compacto, rotulo_mes

CHANGE_COLORS = alt.Scale(domain=["Alta", "Queda", "Mês parcial"], range=[plots.POSITIVE, plots.NEGATIVE, plots.NEUTRAL])


def render(period: Period, partial_month: pd.Timestamp | None) -> None:
    revenue = metrics.monthly_revenue(data.load("revenue_analytics", "monthly_cash_receipts"))

    st.subheader("Evolução mensal da receita recebida")
    log_scale = st.toggle(
        "Escala logarítmica", value=False,
        help="Útil porque a receita cresceu mais de 50 vezes: na escala linear, 2023 e 2024 parecem planos.",
    )
    shown = period.clip(revenue)
    st.altair_chart(
        plots.time_series(shown, y="receita", y_title="Receita recebida (R$)", formatter=reais,
                          log=log_scale, partial=period.partial, height=340),
        width="stretch",
    )

    change = shown.dropna(subset=["variacao_pct"]).assign(
        tipo=lambda d: d["variacao_pct"].map(lambda v: "Alta" if v >= 0 else "Queda")
    )
    change.loc[change["data"] == period.partial, "tipo"] = "Mês parcial"
    change = change.assign(
        _mes=change["data"].map(rotulo_mes),
        _variacao=change["variacao_pct"].map(lambda v: f"{formatar_br(v, 1)}%"),
    )
    bars = (
        alt.Chart(change)
        .mark_bar(cornerRadiusEnd=3, size=10)
        .encode(
            x=alt.X("data:T", title=None, axis=alt.Axis(format="%m/%Y", labelAngle=-45)),
            y=alt.Y("variacao_pct:Q", title="Variação sobre o mês anterior (%)", axis=plots.axis("~s")),
            color=alt.Color("tipo:N", scale=CHANGE_COLORS),
            tooltip=[alt.Tooltip("_mes:N", title="Mês"), alt.Tooltip("_variacao:N", title="Variação"),
                     alt.Tooltip("tipo:N", title="Leitura")],
        )
    )
    st.altair_chart(plots.finish(bars, 220), width="stretch")
    if period.partial is not None:
        st.caption(f"{rotulo_mes(period.partial)} é parcial (dados até {data.load_data_base():%d/%m/%Y}) "
                   "e não deve ser comparado com setembro.")

    st.markdown("**Fases da receita** (histórico completo, sem o mês parcial)")
    phases = metrics.revenue_phases(revenue)
    st.dataframe(
        phases, hide_index=True, width="stretch",
        column_config={
            "Receita inicial": st.column_config.NumberColumn("Receita inicial (R$)", format="localized"),
            "Receita final": st.column_config.NumberColumn("Receita final (R$)", format="localized"),
            "Multiplicador": st.column_config.NumberColumn("Multiplicador (×)", format="%.1f"),
            "Variação mensal mediana (%)": st.column_config.NumberColumn(format="%.1f"),
        },
    )
    st.info(
        "**Fase 1** teve crescimento forte e consistente, com uma única queda. **Fase 2** desacelerou: queda em "
        f"{phases.loc[1, 'Meses com queda']} meses e mediana de {formatar_br(phases.loc[1, 'Variação mensal mediana (%)'], 1)}% "
        "ao mês. **Fase 3** voltou a crescer forte e sem nenhuma queda."
    )

    st.divider()
    _categories(period, partial_month)
    st.divider()
    _sectors_and_customers()


def _categories(period: Period, partial_month: pd.Timestamp | None) -> None:
    st.subheader("Receita por categoria de serviço")
    pivot = metrics.category_pivot(data.load("revenue_analytics", "monthly_cash_receipts_by_service_category"))
    pivot = pivot[[c for c in plots.CATEGORY_COLORS if c in pivot.columns]]

    controls = st.columns([3, 2, 1])
    selected = controls[0].multiselect("Categorias", list(pivot.columns), default=list(pivot.columns))
    mode = controls[1].radio("Medida", ["Receita (R$)", "Participação (%)"], horizontal=True)
    log_scale = controls[2].toggle("Escala log", value=False, key="log_category",
                                   disabled=mode != "Receita (R$)")
    if not selected:
        st.warning("Selecione ao menos uma categoria.")
        return

    # A participação é calculada sobre as quatro categorias, para não mudar ao filtrar a seleção.
    values = metrics.share_of_total(pivot) if mode == "Participação (%)" else pivot
    long = (
        period.clip(values.reset_index())
        .melt(id_vars="data", value_vars=selected, var_name="categoria", value_name="valor")
    )
    is_share = mode == "Participação (%)"
    st.altair_chart(
        plots.time_series(
            long, y="valor", y_title=mode, series="categoria", color_scale=plots.category_scale(),
            formatter=(lambda v: percentual(v, 1)) if is_share else reais,
            log=log_scale and not is_share, partial=period.partial,
            y_format=".0f" if is_share else "~s", height=360,
        ),
        width="stretch",
    )

    left, right = st.columns(2)
    with left:
        st.markdown("**Participação anual de cada categoria**")
        yearly = pivot.groupby(pivot.index.year).sum()
        shares = metrics.share_of_total(yearly)
        labels = {}
        for year in yearly.index:
            months = pivot.index[pivot.index.year == year]
            labels[year] = str(year) if len(months) == 12 else \
                f"{year} ({rotulo_mes(months[0])[:3]}–{rotulo_mes(months[-1])[:3]})"
        annual = (
            shares.rename(index=labels).rename_axis("ano").reset_index()
            .melt(id_vars="ano", var_name="categoria", value_name="pct")
        )
        annual["_pct"] = annual["pct"].map(lambda v: percentual(v, 1))
        chart = (
            alt.Chart(annual)
            .mark_bar(stroke="white", strokeWidth=2)
            .encode(
                y=alt.Y("ano:N", title=None, sort=list(labels.values())),
                x=alt.X("pct:Q", title="Participação (%)", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color("categoria:N", scale=plots.category_scale()),
                order=alt.Order("categoria:N"),
                tooltip=[alt.Tooltip("ano:N", title="Ano"), alt.Tooltip("categoria:N", title="Categoria"),
                         alt.Tooltip("_pct:N", title="Participação")],
            )
        )
        st.altair_chart(plots.finish(chart, 230), width="stretch")
    with right:
        st.markdown("**Crescimento e volatilidade**")
        growth = metrics.category_growth(pivot, partial_month)
        st.dataframe(
            growth, hide_index=True, width="stretch",
            column_config={
                "Crescimento (×)": st.column_config.NumberColumn(format="%.1f"),
                "Desvio-padrão da variação (%)": st.column_config.NumberColumn(format="%.0f"),
                "Pior queda (%)": st.column_config.NumberColumn(format="%.0f"),
                "Maior alta (%)": st.column_config.NumberColumn(format="%.0f"),
                "Meses analisados": None,
            },
        )
        st.caption("Crescimento: média dos 3 últimos meses completos contra a dos 3 primeiros meses.")

    most_stable = growth.sort_values("Desvio-padrão da variação (%)").iloc[0]
    most_volatile = growth.sort_values("Desvio-padrão da variação (%)").iloc[-1]
    fastest = growth.iloc[0]
    st.info(
        f"**{fastest['Categoria']}** foi a que mais cresceu (×{formatar_br(fastest['Crescimento (×)'], 1)}). "
        f"**{most_stable['Categoria']}** é a mais estável e **{most_volatile['Categoria']}** a mais volátil "
        f"(pior queda de {formatar_br(most_volatile['Pior queda (%)'], 0)}%). O mix mudou pouco desde 2024: "
        "o crescimento veio de todas as categorias juntas."
    )


def _sectors_and_customers() -> None:
    sectors = data.load("revenue_analytics", "cash_receipts_by_customer_sector")
    top_customers = data.load("revenue_analytics", "top_customer_revenue_amounts_and_shares")
    top5 = data.load("revenue_analytics", "top_five_customer_revenue_concentration").iloc[0]
    above_average = data.load("revenue_analytics", "customers_with_above_average_cash_receipts")

    left, right = st.columns(2)
    with left:
        st.subheader("Receita por setor do cliente")
        st.altair_chart(
            plots.hbar(sectors, category="setor", value="receita_recebida",
                       value_title="Receita recebida (R$)", formatter=reais_compacto),
            width="stretch",
        )
        two = sectors.nlargest(2, "receita_recebida")
        st.caption(f"{' e '.join(two['setor'])} somam "
                   f"{percentual(two['receita_recebida'].sum() / sectors['receita_recebida'].sum() * 100, 0)} da receita.")
    with right:
        st.subheader("Maiores clientes por receita")
        count = st.slider("Quantidade de clientes", 3, len(top_customers), len(top_customers))
        shown = top_customers.head(count).assign(
            _pct=lambda d: d["percentual"].map(lambda v: percentual(v, 2))
        )
        st.altair_chart(
            plots.hbar(shown, category="nome_empresa", value="valor_total", value_title="Receita recebida (R$)",
                       formatter=reais, sort=list(shown["nome_empresa"]),
                       tooltip_extra=[alt.Tooltip("_pct:N", title="Participação no total")]),
            width="stretch",
        )

    kpis = st.columns(3)
    kpis[0].metric("Top 5 clientes", reais_compacto(top5["Contribuição"]), border=True)
    kpis[1].metric("Participação do top 5", percentual(top5["Percentual de contribuição"], 2), border=True,
                   help=f"Do total de {reais(top5['Total Geral da Empresa'], 2)}.")
    kpis[2].metric("Clientes acima da média", formatar_br(len(above_average)), border=True,
                   help="Clientes com receita recebida acima da média por cliente.")
    st.info("A receita não depende de um cliente: o maior responde por pouco mais de 1% do total.")

    with st.expander("Clientes com receita acima da média"):
        search = st.text_input("Buscar cliente", key="search_above_average")
        table = above_average[["nome_empresa", "receita_total"]]
        if search:
            table = table[table["nome_empresa"].str.contains(search, case=False, na=False)]
        st.dataframe(table, hide_index=True, width="stretch", column_config={
            "nome_empresa": "Empresa",
            "receita_total": st.column_config.NumberColumn("Receita recebida (R$)", format="localized"),
        })
