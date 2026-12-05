"""Risco financeiro: concentração do saldo atrasado e clientes prioritários para cobrança."""

import altair as alt
import pandas as pd
import streamlit as st

from .. import data, metrics, plots
from ..formatting import formatar_br, percentual, reais, reais_compacto, reais_md

PRIORITY_COLORS = alt.Scale(domain=["Demais clientes", "Prioritário"], range=["#c9c9c9", plots.NEGATIVE])


def render() -> None:
    rate = data.load("financial_risk", "overdue_share_by_billed_amount").iloc[0]
    late_count = data.load("financial_risk", "late_payment_count").iloc[0, 0]
    mean_delay = data.load("financial_risk", "mean_late_payment_days").iloc[0, 0]
    overdue = data.load("financial_risk", "overdue_receivables_by_customer")
    late_detail = data.load("financial_risk", "late_payment_detail")

    kpis = st.columns(5)
    kpis[0].metric("Total cobrado", reais_compacto(rate["valor_total"]), border=True)
    kpis[1].metric("Saldo atrasado", reais_compacto(rate["Total Atrasado"]), border=True)
    kpis[2].metric("Inadimplência", percentual(rate["taxa_inadimplencia"], 2), border=True,
                   help="Saldo atrasado sobre o total cobrado.")
    kpis[3].metric("Clientes com saldo atrasado", formatar_br(len(overdue)), border=True)
    kpis[4].metric("Atraso médio", f"{formatar_br(mean_delay, 1)} dias", border=True,
                   help=f"Entre {formatar_br(late_count)} cobranças quitadas após o vencimento.")

    customers = metrics.overdue_concentration(overdue)
    _concentration(customers)
    st.divider()
    _priority(customers)
    st.divider()
    _delay(late_detail, mean_delay)


def _concentration(customers: pd.DataFrame) -> None:
    st.subheader("Concentração do saldo atrasado")
    left, right = st.columns(2)
    with left:
        top_n = st.slider("Quantidade de clientes no ranking", 5, 30, 15)
        top = customers.head(top_n).assign(
            _cobrancas=lambda d: d["cobranças_atrasadas"].map(formatar_br),
            _pct=lambda d: d["pct_saldo"].map(lambda v: percentual(v, 2)),
        )
        st.altair_chart(
            plots.hbar(top, category="nome_empresa", value="valor_total", value_title="Saldo atrasado (R$)",
                       formatter=reais, sort=list(top["nome_empresa"]),
                       tooltip_extra=[alt.Tooltip("_cobrancas:N", title="Cobranças atrasadas"),
                                      alt.Tooltip("_pct:N", title="% do saldo atrasado")]),
            width="stretch",
        )
        st.caption(f"Os {top_n} maiores somam {percentual(top['pct_saldo'].sum(), 1)} do saldo atrasado.")
    with right:
        st.markdown("**Curva de concentração**")
        curve = pd.concat([pd.DataFrame({"pct_clientes": [0.0], "pct_saldo_acumulado": [0.0]}),
                           customers[["pct_clientes", "pct_saldo_acumulado"]]])
        curve = curve.assign(
            _clientes=curve["pct_clientes"].map(lambda v: percentual(v, 1)),
            _saldo=curve["pct_saldo_acumulado"].map(lambda v: percentual(v, 1)),
        )
        marks = pd.DataFrame([
            {"pct_clientes": pct, "pct_saldo_acumulado": customers.loc[customers["pct_clientes"] >= pct,
                                                                         "pct_saldo_acumulado"].iloc[0]}
            for pct in (10, 20)
        ])
        marks["texto"] = marks.apply(
            lambda r: f"{r['pct_clientes']:.0f}% dos clientes → {formatar_br(r['pct_saldo_acumulado'], 1)}% do saldo", axis=1)
        axes = dict(
            x=alt.X("pct_clientes:Q", title="% dos clientes (do maior ao menor saldo atrasado)",
                    scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("pct_saldo_acumulado:Q", title="% acumulado do saldo atrasado", scale=alt.Scale(domain=[0, 100])),
        )
        line = alt.Chart(curve).mark_line(strokeWidth=2.5, color=plots.PRIMARY).encode(
            **axes, tooltip=[alt.Tooltip("_clientes:N", title="Clientes (acumulado)"),
                             alt.Tooltip("_saldo:N", title="Saldo (acumulado)")])
        uniform = alt.Chart(pd.DataFrame({"x": [0, 100], "y": [0, 100]})).mark_line(
            strokeDash=[5, 4], color=plots.NEUTRAL).encode(x="x:Q", y="y:Q")
        points = alt.Chart(marks).mark_circle(size=90, color=plots.NEGATIVE, stroke="white", strokeWidth=2).encode(
            **axes, tooltip=[alt.Tooltip("texto:N", title="Ponto")])
        text = alt.Chart(marks).mark_text(align="left", dx=10, dy=12, fontSize=11, color=plots.text_color()).encode(
            x="pct_clientes:Q", y="pct_saldo_acumulado:Q", text="texto:N")
        st.altair_chart(plots.finish(alt.layer(uniform, line, points, text), 380), width="stretch")
        st.caption("Linha tracejada: distribuição uniforme, em que cada cliente teria a mesma fatia.")

    share_10 = customers.loc[customers["pct_clientes"] >= 10, "pct_saldo_acumulado"].iloc[0]
    st.info(
        f"**Concentração moderada, sem cliente dominante:** o maior saldo é {reais_md(customers['valor_total'].iloc[0])} "
        f"({percentual(customers['pct_saldo'].iloc[0], 1)} do total), mas 10% da base já responde por "
        f"{percentual(share_10, 1)} do saldo atrasado."
    )


def _priority(customers: pd.DataFrame) -> None:
    st.subheader("Clientes prioritários para cobrança")
    percentile = st.slider(
        "Percentil de corte", 50, 99, 90,
        help="Prioritário: cliente acima do percentil em saldo atrasado e também em quantidade de cobranças "
             "atrasadas. Assim a prioridade combina valor em risco e recorrência. Padrão: 90 (10% superior).",
    )
    flagged = metrics.flag_priority(customers, percentile / 100)
    value_cut, count_cut = flagged.attrs["corte_valor"], flagged.attrs["corte_quantidade"]
    priority = flagged[flagged["prioritario"]]

    kpis = st.columns(3)
    kpis[0].metric("Clientes prioritários", formatar_br(len(priority)), border=True,
                   help=f"{percentual(len(priority) / len(flagged) * 100, 1)} da base com saldo atrasado.")
    kpis[1].metric("Saldo atrasado deles", reais_compacto(priority["valor_total"].sum()), border=True)
    kpis[2].metric("Parcela do saldo atrasado", percentual(priority["pct_saldo"].sum(), 1), border=True)

    plot = flagged.assign(
        grupo=flagged["prioritario"].map({True: "Prioritário", False: "Demais clientes"}),
        _valor=flagged["valor_total"].map(reais),
        _cobrancas=flagged["cobranças_atrasadas"].map(formatar_br),
        _pct=flagged["pct_saldo"].map(lambda v: percentual(v, 2)),
    )
    base = alt.Chart(plot).encode(
        x=alt.X("cobranças_atrasadas:Q", title="Quantidade de cobranças atrasadas"),
        y=alt.Y("valor_total:Q", title="Saldo atrasado (R$)", axis=plots.axis("~s")),
    )
    points = base.mark_circle(size=60, opacity=0.8).encode(
        color=alt.Color("grupo:N", scale=PRIORITY_COLORS, sort=["Demais clientes", "Prioritário"]),
        tooltip=[alt.Tooltip("nome_empresa:N", title="Empresa"), alt.Tooltip("_valor:N", title="Saldo atrasado"),
                 alt.Tooltip("_cobrancas:N", title="Cobranças atrasadas"), alt.Tooltip("_pct:N", title="% do saldo")])
    cuts = alt.layer(
        alt.Chart(pd.DataFrame({"x": [count_cut]})).mark_rule(strokeDash=[4, 4], color=plots.NEUTRAL).encode(x="x:Q"),
        alt.Chart(pd.DataFrame({"y": [value_cut]})).mark_rule(strokeDash=[4, 4], color=plots.NEUTRAL).encode(y="y:Q"),
    )
    st.altair_chart(plots.finish(alt.layer(cuts, points), 380), width="stretch")
    correlation = customers["cobranças_atrasadas"].corr(customers["valor_total"])
    st.caption(f"Cortes: saldo ≥ {reais_md(value_cut)} e ≥ {formatar_br(count_cut, 0)} cobranças atrasadas. "
               f"Correlação entre quantidade e saldo: {formatar_br(correlation, 2)}.")

    table = priority[["nome_empresa", "cobranças_atrasadas", "valor_total", "pct_saldo"]]
    st.dataframe(table, hide_index=True, width="stretch", column_config={
        "nome_empresa": "Empresa",
        "cobranças_atrasadas": st.column_config.NumberColumn("Cobranças atrasadas"),
        "valor_total": st.column_config.NumberColumn("Saldo atrasado (R$)", format="localized"),
        "pct_saldo": st.column_config.NumberColumn("% do saldo atrasado", format="%.2f"),
    })
    st.download_button("Baixar lista de prioritários (CSV)", table.to_csv(index=False).encode("utf-8"),
                       "clientes_prioritarios_cobranca.csv", "text/csv")
    st.info("A base não registra há quanto tempo cada cobrança está em aberto, então a idade da dívida "
            "não entra no critério.")


def _delay(late_detail: pd.DataFrame, mean_delay: float) -> None:
    st.subheader("Atraso das cobranças quitadas após o vencimento")
    stats = late_detail["dias_atrasados"]
    chart = (
        alt.Chart(late_detail)
        .mark_bar(color=plots.PRIMARY, cornerRadiusEnd=3, stroke="white", strokeWidth=1)
        .encode(
            x=alt.X("dias_atrasados:Q", bin=alt.Bin(maxbins=30), title="Dias de atraso"),
            y=alt.Y("count():Q", title="Cobranças"),
            tooltip=[alt.Tooltip("dias_atrasados:Q", bin=alt.Bin(maxbins=30), title="Faixa (dias)"),
                     alt.Tooltip("count():Q", title="Cobranças")],
        )
    )
    mean_rule = alt.Chart(pd.DataFrame({"x": [mean_delay]})).mark_rule(color=plots.NEGATIVE, strokeDash=[5, 4]).encode(x="x:Q")
    st.altair_chart(plots.finish(alt.layer(chart, mean_rule), 280), width="stretch")
    st.caption(f"Linha vermelha: média de {formatar_br(mean_delay, 1)} dias. Mediana: {formatar_br(stats.median(), 0)} dias; "
               f"máximo: {formatar_br(stats.max(), 0)} dias.")
