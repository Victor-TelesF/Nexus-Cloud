"""Filtro de período da barra lateral, aplicado às séries mensais."""

from dataclasses import dataclass

import pandas as pd
import streamlit as st

from .formatting import rotulo_mes


@dataclass(frozen=True)
class Period:
    start: pd.Timestamp
    end: pd.Timestamp
    partial: pd.Timestamp | None  # mês parcial a destacar; None se o filtro o exclui ou ele não existe

    def clip(self, frame: pd.DataFrame, column: str = "data") -> pd.DataFrame:
        """Mantém apenas as linhas do período; o mês parcial sai quando o filtro o exclui."""
        return frame.loc[(frame[column] >= self.start) & (frame[column] <= self.end)]


def sidebar_period(months: list[pd.Timestamp], partial: pd.Timestamp | None) -> Period:
    """Controles de período. months é a lista ordenada de meses disponíveis nos dados."""
    include_partial = True
    if partial is not None:
        include_partial = st.sidebar.toggle(
            f"Incluir {rotulo_mes(partial)} (mês parcial)",
            value=True,
            help="A base vai até a data-base da carga; o último mês não está completo e não deve ser comparado "
                 "com os anteriores.",
        )
    available = [m for m in months if include_partial or m != partial]
    start, end = st.sidebar.select_slider(
        "Período",
        options=available,
        value=(available[0], available[-1]),
        format_func=rotulo_mes,
        key="period",
        help="Vale para as séries mensais de receita, contratações e cadastros.",
    )
    return Period(start, end, partial if include_partial else None)
