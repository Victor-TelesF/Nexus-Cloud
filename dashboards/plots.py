"""Gráficos Altair do dashboard: paleta fixa, tooltips em pt-BR e hover nas séries temporais."""

from collections.abc import Callable, Sequence

import altair as alt
import pandas as pd
import streamlit as st

from .formatting import rotulo_mes

# Cor por entidade, não por posição: filtrar categorias não repinta as que ficam.
CATEGORY_COLORS = {
    "Banco de dados": "#257de0",
    "Hospedagem": "#f47230",
    "Computação": "#00b894",
    "Armazenamento": "#f2a600",
}
PRIMARY = "#257de0"
SECONDARY = "#f47230"
POSITIVE = "#257de0"
NEGATIVE = "#ec4647"
NEUTRAL = "#9c9c9c"
HEATMAP_RANGE = ["#cce3fd", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"]

_FORMAT_LOCALE = {
    "decimal": ",",
    "thousands": ".",
    "grouping": [3],
    "currency": ["R$ ", ""],
}


# Rótulos de eixo no padrão brasileiro: 0.2M -> 0,2 mi, 800k -> 800 mil. O formatLocale do Vega não é aplicado
# pelo Streamlit, então a troca é feita no rótulo já formatado.
SI_LABEL_EXPR = "replace(replace(replace(datum.label, '.', ','), 'M', ' mi'), 'k', ' mil')"


def axis(format: str | None = None, **options) -> alt.Axis:
    """Eixo com o formato dado; formatos SI (~s) ganham rótulos em português."""
    if format == "~s":
        options["labelExpr"] = SI_LABEL_EXPR
    return alt.Axis(format=format, **options)


def text_color() -> str:
    """Cor para rótulos de texto dentro dos gráficos: o Vega usa preto, que some no tema escuro."""
    theme = st.context.theme.get("type")
    if theme == "dark":
        return "#efefef"
    if theme == "light":
        return "#191919"
    return "#808080"  # tema desconhecido: cinza médio, legível nos dois fundos


def category_scale() -> alt.Scale:
    return alt.Scale(domain=list(CATEGORY_COLORS), range=list(CATEGORY_COLORS.values()))


def finish(chart: alt.TopLevelMixin, height: int = 320) -> alt.TopLevelMixin:
    """Aplica altura e o formato numérico brasileiro (separador de milhar com ponto, decimal com vírgula)."""
    return chart.properties(
        height=height,
        usermeta={"embedOptions": {"formatLocale": _FORMAT_LOCALE}},
    ).configure_axis(grid=True, gridOpacity=0.25, labelFontSize=11, titleFontSize=12).configure_legend(
        orient="top", title=None, labelFontSize=12
    )


def time_series(
    frame: pd.DataFrame,
    *,
    y: str,
    y_title: str,
    formatter: Callable[[float], str],
    series: str | None = None,
    color_scale: alt.Scale | None = None,
    log: bool = False,
    partial: pd.Timestamp | None = None,
    y_format: str = "~s",
    height: int = 320,
) -> alt.TopLevelMixin:
    """Linha mensal com marcador e régua vertical ao passar o mouse.

    frame precisa de uma coluna data (primeiro dia do mês); series, se informada, gera uma linha por valor.
    """
    data = frame.assign(
        _mes=frame["data"].map(rotulo_mes) + frame["data"].map(lambda d: " (parcial)" if d == partial else ""),
        _valor=frame[y].map(formatter),
    )
    tooltip = [alt.Tooltip("_mes:N", title="Mês")]
    if series:
        tooltip.append(alt.Tooltip(f"{series}:N", title="Categoria"))
    tooltip.append(alt.Tooltip("_valor:N", title=y_title))

    x = alt.X("data:T", title=None, axis=alt.Axis(format="%m/%Y", labelAngle=-45, tickCount="month" if len(data) < 15 else 8))
    y_scale = alt.Scale(type="log") if log else alt.Scale(zero=True)
    encode = {"x": x, "y": alt.Y(f"{y}:Q", title=y_title, scale=y_scale, axis=axis(y_format))}
    if series:
        encode["color"] = alt.Color(f"{series}:N", scale=color_scale or alt.Scale(scheme="tableau10"))
    else:
        encode["color"] = alt.value(PRIMARY)

    nearest = alt.selection_point(nearest=True, on="pointerover", fields=["data"], empty=False, clear="pointerout")
    base = alt.Chart(data)
    line = base.mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=25, filled=True)).encode(**encode)
    hit = base.mark_point(size=400, opacity=0).encode(**encode, tooltip=tooltip).add_params(nearest)
    hover = base.mark_point(size=80, filled=True, stroke="white", strokeWidth=2).encode(
        **encode, opacity=alt.condition(nearest, alt.value(1), alt.value(0))
    )
    rule = base.mark_rule(color=NEUTRAL, strokeDash=[3, 3]).encode(x="data:T").transform_filter(nearest)
    return finish(alt.layer(rule, line, hover, hit), height)


def hbar(
    frame: pd.DataFrame,
    *,
    category: str,
    value: str,
    value_title: str,
    formatter: Callable[[float], str],
    color: str = PRIMARY,
    color_by_category: bool = False,
    sort: Sequence[str] | str = "-x",
    label: bool = True,
    height: int | None = None,
    x_format: str = "~s",
    tooltip_extra: Sequence[alt.Tooltip] = (),
) -> alt.TopLevelMixin:
    """Barras horizontais ordenadas, com o valor ao fim de cada barra."""
    data = frame.assign(_valor=frame[value].map(formatter))
    y = alt.Y(f"{category}:N", sort=sort if isinstance(sort, str) else list(sort), title=None)
    x = alt.X(f"{value}:Q", title=value_title, axis=axis(x_format))
    tooltip = [alt.Tooltip(f"{category}:N", title=category.replace("_", " ").capitalize()),
               alt.Tooltip("_valor:N", title=value_title), *tooltip_extra]
    base = alt.Chart(data).encode(y=y, x=x, tooltip=tooltip)
    if color_by_category:
        bars = base.mark_bar(cornerRadiusEnd=4, size=18).encode(
            color=alt.Color(f"{category}:N", scale=category_scale(), legend=None))
    else:
        bars = base.mark_bar(cornerRadiusEnd=4, size=18, color=color)
    layers = [bars]
    if label:
        layers.append(base.mark_text(align="left", dx=4, fontSize=11, color=text_color()).encode(text="_valor:N"))
    chart = alt.layer(*layers)
    return finish(chart, height or max(120, 30 * len(data) + 40)).configure_view(stroke=None)
