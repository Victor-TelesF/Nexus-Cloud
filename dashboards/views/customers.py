"""Clientes: segmentação por estado e setor e listas de relacionamento."""

import altair as alt
import pandas as pd
import streamlit as st

from .. import data, metrics, plots
from ..formatting import formatar_br, percentual, reais, reais_compacto, reais_md

MEASURES = {
    "Receita recebida": ("receita_recebida", "Receita recebida (R$)", reais),
    "Clientes com contrato": ("quantidade_clientes", "Clientes com contrato", formatar_br),
    "Receita por cliente": ("receita_por_cliente", "Receita por cliente (R$)", reais),
}


def render() -> None:
    segmentation = data.load("customer_intelligence", "customer_segmentation_by_state_and_sector")

    st.subheader("Segmentação da carteira")
    controls = st.columns([2, 2, 2])
    dimension = controls[0].radio("Agrupar por", ["Estado", "Setor"], horizontal=True)
    measure = controls[1].selectbox("Medida", list(MEASURES))
    all_states, all_sectors = sorted(segmentation["estado"].unique()), sorted(segmentation["setor"].unique())
    states = controls[2].multiselect("Estados", all_states, default=all_states)
    sectors = st.multiselect("Setores", all_sectors, default=all_sectors)
    if not states or not sectors:
        st.warning("Selecione ao menos um estado e um setor.")
        return

    filtered = segmentation[segmentation["estado"].isin(states) & segmentation["setor"].isin(sectors)]
    column = "estado" if dimension == "Estado" else "setor"
    summary = metrics.summarize_segment(filtered, column)
    value, title, fmt = MEASURES[measure]
    portfolio_average = summary["receita_recebida"].sum() / summary["quantidade_clientes"].sum()

    kpis = st.columns(3)
    kpis[0].metric("Clientes com contrato", formatar_br(summary["quantidade_clientes"].sum()), border=True)
    kpis[1].metric("Receita recebida", reais_compacto(summary["receita_recebida"].sum()), border=True)
    kpis[2].metric("Receita por cliente", reais(portfolio_average), border=True,
                   help="Média da seleção atual.")

    left, right = st.columns(2)
    with left:
        st.markdown(f"**{measure} por {dimension.lower()}**")
        extra = summary.assign(_pct_clientes=summary["pct_clientes"].map(lambda v: percentual(v, 1)),
                               _pct_receita=summary["pct_receita"].map(lambda v: percentual(v, 1)))
        st.altair_chart(
            plots.hbar(
                extra, category=column, value=value, value_title=title, formatter=fmt,
                sort=list(summary.sort_values(value, ascending=False)[column]),
                tooltip_extra=[alt.Tooltip("_pct_clientes:N", title="% dos clientes"),
                               alt.Tooltip("_pct_receita:N", title="% da receita")],
            ),
            width="stretch",
        )
    with right:
        st.markdown(f"**Tamanho da base × receita por cliente, por {dimension.lower()}**")
        st.altair_chart(_scatter(summary, column, portfolio_average), width="stretch")

    st.markdown(f"**{measure} por setor e estado**")
    st.altair_chart(_heatmap(filtered, measure), width="stretch")
    if measure == "Receita recebida":
        st.caption("Valores nas células em R$ mil.")

    _reading(summary, column, dimension, portfolio_average)
    st.divider()
    _relationship_lists()


def _scatter(summary: pd.DataFrame, column: str, average: float) -> alt.TopLevelMixin:
    data_ = summary.assign(
        _clientes=summary["quantidade_clientes"].map(formatar_br),
        _por_cliente=summary["receita_por_cliente"].map(reais),
        _receita=summary["receita_recebida"].map(reais),
    )
    base = alt.Chart(data_).encode(
        x=alt.X("quantidade_clientes:Q", title="Clientes com contrato"),
        y=alt.Y("receita_por_cliente:Q", title="Receita recebida por cliente (R$)", axis=plots.axis("~s"),
                scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip(f"{column}:N", title=column.capitalize()),
                 alt.Tooltip("_clientes:N", title="Clientes"),
                 alt.Tooltip("_por_cliente:N", title="Receita por cliente"),
                 alt.Tooltip("_receita:N", title="Receita recebida")],
    )
    points = base.mark_circle(size=130, color=plots.PRIMARY, stroke="white", strokeWidth=2)
    labels = base.mark_text(align="left", dx=9, dy=-6, fontSize=11, color=plots.text_color()).encode(text=f"{column}:N")
    rule = alt.Chart(pd.DataFrame({"media": [average]})).mark_rule(
        strokeDash=[5, 4], color=plots.NEUTRAL).encode(y="media:Q")
    return plots.finish(alt.layer(rule, points, labels), 340)


def _heatmap(filtered: pd.DataFrame, measure: str) -> alt.TopLevelMixin:
    value, title, fmt = MEASURES[measure]
    cells = filtered.assign(receita_por_cliente=filtered["receita_recebida"] / filtered["quantidade_clientes"])
    cells = cells.assign(_valor=cells[value].map(fmt), _mil=(cells[value] / 1000).map(lambda v: formatar_br(v, 0)))
    state_order = list(metrics.summarize_segment(filtered, "estado")["estado"])
    sector_order = list(metrics.summarize_segment(filtered, "setor")["setor"])
    threshold = cells[value].max() * 0.55
    base = alt.Chart(cells).encode(
        x=alt.X("estado:N", sort=state_order, title="Estado", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("setor:N", sort=sector_order, title=None),
    )
    heat = base.mark_rect(stroke="white", strokeWidth=2).encode(
        color=alt.Color(f"{value}:Q", title=title, scale=alt.Scale(range=plots.HEATMAP_RANGE),
                        legend=alt.Legend(orient="right", format="~s", labelExpr=plots.SI_LABEL_EXPR)),
        tooltip=[alt.Tooltip("setor:N", title="Setor"), alt.Tooltip("estado:N", title="Estado"),
                 alt.Tooltip("_valor:N", title=title),
                 alt.Tooltip("quantidade_clientes:Q", title="Clientes")],
    )
    text = base.mark_text(fontSize=11).encode(
        text=alt.Text("_mil:N") if value == "receita_recebida" else alt.Text(f"{value}:Q", format=",.0f"),
        color=alt.condition(alt.datum[value] > threshold, alt.value("white"), alt.value("#191919")),
    )
    chart = plots.finish(alt.layer(heat, text), 300)
    return chart.configure_view(stroke=None).configure_legend(orient="right", title=None, labelFontSize=11)


def _reading(summary: pd.DataFrame, column: str, dimension: str, average: float) -> None:
    top = summary.iloc[0]
    best_ticket = summary.sort_values("receita_por_cliente", ascending=False).iloc[0]
    worst_ticket = summary.sort_values("receita_por_cliente").iloc[0]
    st.info(
        f"**{top[column]}** lidera em receita, com {percentual(top['pct_receita'], 1)} do total e "
        f"{percentual(top['pct_clientes'], 1)} dos clientes. "
        f"Em receita por cliente, **{best_ticket[column]}** é o maior ({reais_md(best_ticket['receita_por_cliente'])}) e "
        f"**{worst_ticket[column]}** o menor ({reais_md(worst_ticket['receita_por_cliente'])}); a média é {reais_md(average)}. "
        "Mais clientes nem sempre significa mais receita por cliente."
        + (" Bases pequenas, como Amazonas e Goiás, geram médias menos estáveis." if dimension == "Estado" else "")
    )


def _relationship_lists() -> None:
    st.subheader("Relacionamento com a base")
    without = data.load("customer_intelligence", "customers_without_contracts")
    history = data.load("customer_intelligence", "customers_with_history_without_active_contracts")
    multiple = data.load("customer_intelligence", "customers_with_multiple_active_contracts")
    recent = data.load("customer_intelligence", "recent_customer_registrations")
    geography = data.load("customer_intelligence", "customer_geography")

    kpis = st.columns(4)
    kpis[0].metric("Clientes cadastrados", formatar_br(geography["clientes"].sum()), border=True)
    kpis[1].metric("Sem nenhum contrato", formatar_br(len(without)), border=True,
                   help="Cadastrados, mas nunca contrataram. Por isso a segmentação acima usa menos clientes.")
    kpis[2].metric("Com histórico, sem contrato ativo", formatar_br(len(history)), border=True,
                   help="Possíveis alvos de reativação.")
    kpis[3].metric("Com 2 ou mais contratos ativos", formatar_br(len(multiple)), border=True)

    tabs = st.tabs(["Sem contrato", "Histórico sem ativo", "Múltiplos contratos ativos", "Cadastros recentes",
                    "Clientes por estado"])
    with tabs[0]:
        _searchable(without, "Nome Empresa", "without", "clientes_sem_contrato.csv")
    with tabs[1]:
        _searchable(history, "empresa", "history", "clientes_com_historico_sem_ativo.csv")
    with tabs[2]:
        _searchable(multiple, "cliente", "multiple", "clientes_multiplos_contratos_ativos.csv")
    with tabs[3]:
        st.dataframe(recent, hide_index=True, width="stretch", column_config={
            "nome_empresa": "Empresa", "setor": "Setor", "cidade": "Cidade",
            "data_cadastro": st.column_config.DateColumn("Cadastro", format="DD/MM/YYYY")})
    with tabs[4]:
        st.altair_chart(
            plots.hbar(geography, category="estado", value="clientes", value_title="Clientes cadastrados",
                       formatter=formatar_br),
            width="stretch",
        )


def _searchable(frame: pd.DataFrame, name_column: str, key: str, filename: str) -> None:
    search = st.text_input("Buscar empresa", key=f"search_{key}")
    shown = frame[frame[name_column].str.contains(search, case=False, na=False)] if search else frame
    st.caption(f"{formatar_br(len(shown))} de {formatar_br(len(frame))} clientes")
    st.dataframe(shown, hide_index=True, width="stretch")
    st.download_button("Baixar CSV", shown.to_csv(index=False).encode("utf-8"), filename, "text/csv", key=f"dl_{key}")
