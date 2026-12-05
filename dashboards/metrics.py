"""Cálculos derivados dos CSVs, os mesmos feitos nos notebooks, sem dependência do Streamlit."""

from datetime import date

import numpy as np
import pandas as pd

# Fases da receita mensal identificadas em notebooks/revenue_analysis.ipynb.
REVENUE_PHASES = {
    "Fase 1: nov/2023 a set/2024": ("2023-11", "2024-09"),
    "Fase 2: out/2024 a set/2025": ("2024-10", "2025-09"),
    "Fase 3: out/2025 a set/2026": ("2025-10", "2026-09"),
}


def add_month(frame: pd.DataFrame) -> pd.DataFrame:
    """Troca as colunas ano e mes por uma coluna data (primeiro dia do mês)."""
    month = pd.to_datetime({"year": frame["ano"].astype(int), "month": frame["mes"].astype(int), "day": 1})
    return frame.drop(columns=["ano", "mes"]).assign(data=month).sort_values("data").reset_index(drop=True)


def partial_month(data_base: date) -> pd.Timestamp | None:
    """Mês da data-base, se ele ainda não terminou; os dados dele são parciais."""
    stamp = pd.Timestamp(data_base)
    return stamp.replace(day=1) if stamp != stamp + pd.offsets.MonthEnd(0) else None


def monthly_revenue(raw: pd.DataFrame) -> pd.DataFrame:
    revenue = add_month(raw).rename(columns={"valor_total": "receita"})
    revenue["variacao_pct"] = revenue["receita"].pct_change() * 100
    return revenue


def revenue_phases(revenue: pd.DataFrame) -> pd.DataFrame:
    series = revenue.set_index("data")["receita"]
    rows = []
    for name, (start, end) in REVENUE_PHASES.items():
        phase = series[start:end]
        change = phase.pct_change().dropna() * 100
        rows.append({
            "Fase": name,
            "Receita inicial": phase.iloc[0],
            "Receita final": phase.iloc[-1],
            "Multiplicador": phase.iloc[-1] / phase.iloc[0],
            "Meses com queda": f"{int((change < 0).sum())} de {len(change)}",
            "Variação mensal mediana (%)": change.median(),
        })
    return pd.DataFrame(rows)


def category_pivot(raw: pd.DataFrame) -> pd.DataFrame:
    """Receita mensal com uma coluna por categoria."""
    long = add_month(raw)
    return long.pivot(index="data", columns="categoria", values="valor_total").fillna(0.0)


def category_growth(pivot: pd.DataFrame, partial: pd.Timestamp | None) -> pd.DataFrame:
    """Crescimento e volatilidade por categoria, como na Observação 3 do notebook de receita.

    Compara a média dos 3 primeiros meses com a dos 3 últimos meses completos.
    """
    complete = pivot.loc[pivot.index < partial] if partial is not None else pivot
    change = complete.pct_change().dropna() * 100
    rows = []
    for category in pivot.columns:
        first = complete[category].iloc[:3].mean()
        last = complete[category].iloc[-3:].mean()
        rows.append({
            "Categoria": category,
            "Crescimento (×)": last / first if first else np.nan,
            "Desvio-padrão da variação (%)": change[category].std(),
            "Meses com queda": int((change[category] < 0).sum()),
            "Meses analisados": len(change),
            "Pior queda (%)": change[category].min(),
            "Maior alta (%)": change[category].max(),
        })
    return pd.DataFrame(rows).sort_values("Crescimento (×)", ascending=False).reset_index(drop=True)


def share_of_total(pivot: pd.DataFrame) -> pd.DataFrame:
    """Participação (%) de cada coluna no total da linha."""
    return pivot.div(pivot.sum(axis=1), axis=0) * 100


def summarize_segment(segmentation: pd.DataFrame, column: str) -> pd.DataFrame:
    """Clientes, receita e receita por cliente agrupados por estado ou setor."""
    summary = (
        segmentation.groupby(column, as_index=False)[["quantidade_clientes", "receita_recebida"]]
        .sum()
        .sort_values("receita_recebida", ascending=False)
        .reset_index(drop=True)
    )
    summary["receita_por_cliente"] = summary["receita_recebida"] / summary["quantidade_clientes"]
    summary["pct_clientes"] = summary["quantidade_clientes"] / summary["quantidade_clientes"].sum() * 100
    summary["pct_receita"] = summary["receita_recebida"] / summary["receita_recebida"].sum() * 100
    return summary


def overdue_concentration(overdue: pd.DataFrame) -> pd.DataFrame:
    """Participação e participação acumulada de cada cliente no saldo atrasado."""
    customers = overdue.sort_values("valor_total", ascending=False).reset_index(drop=True)
    customers["pct_saldo"] = customers["valor_total"] / customers["valor_total"].sum() * 100
    customers["pct_saldo_acumulado"] = customers["pct_saldo"].cumsum()
    customers["pct_clientes"] = (customers.index + 1) / len(customers) * 100
    return customers


def flag_priority(customers: pd.DataFrame, quantile: float = 0.9) -> pd.DataFrame:
    """Marca como prioritário o cliente no topo do saldo atrasado e da quantidade de cobranças atrasadas."""
    value_cut = customers["valor_total"].quantile(quantile)
    count_cut = customers["cobranças_atrasadas"].quantile(quantile)
    flagged = customers.assign(
        prioritario=(customers["valor_total"] >= value_cut) & (customers["cobranças_atrasadas"] >= count_cut)
    )
    flagged.attrs["corte_valor"] = value_cut
    flagged.attrs["corte_quantidade"] = count_cut
    return flagged
