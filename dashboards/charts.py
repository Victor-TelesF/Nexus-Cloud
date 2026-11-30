"""Gráficos compartilhados pelos notebooks e pelo dashboard."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Literal

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.typing import ColorType
import numpy as np
import pandas as pd
import seaborn as sns


_REAL_VALUE_TYPES = {"integer", "floating", "mixed-integer-float", "decimal"}


@dataclass(frozen=True)
class ChartStyle:
    """Padrões de aparência aplicados à figura e aos eixos do gráfico."""

    figsize: tuple[float, float] = (10, 5)
    dpi: float = 100
    layout: Literal["constrained", "compressed", "tight", "none"] = "none"
    palette: str | tuple[ColorType, ...] = "tab10"
    font_size: float = 10
    grid: bool = True
    grid_axis: Literal["both", "x", "y"] = "both"
    grid_alpha: float = 0.3


class ChartBuilder:
    """Desenha DataFrames preparados e retorna a figura e o eixo Matplotlib."""

    def __init__(self, style: ChartStyle | None = None) -> None:
        self.style = style if style is not None else ChartStyle()

    def line(
        self,
        data: pd.DataFrame,
        *,
        x: str,
        y: str | Sequence[str],
        title: str | None = None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        legend: bool = False,
        style: ChartStyle | None = None,
        ax: Axes | None = None,
        **line_options,
    ) -> tuple[Figure, Axes]:
        """Desenha uma linha por coluna de y, seguindo a ordem dos dados.

        Opções como color, marker e linewidth são repassadas a Axes.plot.
        Passe ax para usar um eixo existente, com a figura e a paleta dele.
        """
        series = (y,) if isinstance(y, str) else tuple(y)
        if not series:
            raise ValueError("Informe pelo menos uma coluna para y.")
        self._validate_columns(data, x, *series)
        style = style if style is not None else self.style

        with self._axes(style, ax) as (figure, axes):
            for column in series:
                options = {"label": column, **line_options}
                axes.plot(data[x], data[column], **options)

            self._format_axes(axes, style, title, xlabel, ylabel)
            if legend:
                axes.legend(fontsize=style.font_size)

        return figure, axes

    def bar(
        self,
        data: pd.DataFrame,
        *,
        x: str,
        y: str,
        horizontal: bool = False,
        title: str | None = None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        legend: bool = False,
        style: ChartStyle | None = None,
        ax: Axes | None = None,
        **bar_options,
    ) -> tuple[Figure, Axes]:
        """Desenha uma barra por linha, com a categoria em x e o valor em y.

        Em barras horizontais, a categoria vai para o eixo vertical. Use uma
        linha por posição para evitar que categorias repetidas se sobreponham.
        """
        self._validate_columns(data, x, y)
        values = self._measure_values(data[y])
        style = style if style is not None else self.style

        with self._axes(style, ax) as (figure, axes):
            draw_bars = axes.barh if horizontal else axes.bar
            options = {"label": y, **bar_options}
            draw_bars(data[x], values, **options)
            self._format_axes(axes, style, title, xlabel, ylabel)
            if legend:
                axes.legend(fontsize=style.font_size)

        return figure, axes

    def scatter(
        self,
        data: pd.DataFrame,
        *,
        x: str,
        y: str,
        hue: str | None = None,
        title: str | None = None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        legend: bool = True,
        style: ChartStyle | None = None,
        ax: Axes | None = None,
        **scatter_options,
    ) -> tuple[Figure, Axes]:
        """Desenha as observações em x e y, com cor por grupo quando há hue.

        Opções como s, alpha e marker são repassadas ao Seaborn.
        """
        columns = (x, y) if hue is None else (x, y, hue)
        self._validate_columns(data, *columns)
        style = style if style is not None else self.style
        if hue is not None:
            palette = style.palette if isinstance(style.palette, str) else list(style.palette)
            scatter_options.setdefault("palette", palette)

        with self._axes(style, ax, use_palette=hue is None) as (figure, axes):
            sns.scatterplot(data=data, x=x, y=y, hue=hue, legend=legend, ax=axes, **scatter_options)
            self._format_axes(axes, style, title, xlabel, ylabel)
            if legend and hue is None and "label" in scatter_options:
                axes.legend(fontsize=style.font_size)
            if hue is not None and (group_legend := axes.get_legend()) is not None:
                group_legend.get_title().set_fontsize(style.font_size)
                for text in group_legend.get_texts():
                    text.set_fontsize(style.font_size)

        return figure, axes

    def histogram(
        self,
        data: pd.DataFrame,
        *,
        x: str,
        bins: int | str | Sequence[float] = "auto",
        title: str | None = None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        legend: bool = False,
        style: ChartStyle | None = None,
        ax: Axes | None = None,
        **histogram_options,
    ) -> tuple[Figure, Axes]:
        """Desenha a distribuição de uma coluna numérica em intervalos.

        bins aceita uma quantidade, uma regra como 'auto' ou limites explícitos.
        Opções como stat e color são repassadas ao Seaborn.
        """
        self._validate_columns(data, x)
        self._measure_values(data[x])
        style = style if style is not None else self.style

        with self._axes(style, ax) as (figure, axes):
            options = {"label": x, **histogram_options}
            sns.histplot(x=data[x], bins=bins, ax=axes, **options)
            self._format_axes(axes, style, title, xlabel, ylabel)
            if legend:
                axes.legend(fontsize=style.font_size)

        return figure, axes

    def boxplot(
        self,
        data: pd.DataFrame,
        *,
        y: str,
        x: str | None = None,
        title: str | None = None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        style: ChartStyle | None = None,
        ax: Axes | None = None,
        **box_options,
    ) -> tuple[Figure, Axes]:
        """Desenha a distribuição de y, com uma caixa por categoria de x se informada."""
        columns = (y,) if x is None else (x, y)
        self._validate_columns(data, *columns)
        self._measure_values(data[y])
        style = style if style is not None else self.style

        with self._axes(style, ax) as (figure, axes):
            sns.boxplot(data=data, x=x, y=y, ax=axes, **box_options)
            self._format_axes(axes, style, title, xlabel, ylabel)

        return figure, axes

    def heatmap(
        self,
        data: pd.DataFrame,
        *,
        annot: bool = False,
        cmap: str | None = None,
        title: str | None = None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        style: ChartStyle | None = None,
        ax: Axes | None = None,
        **heatmap_options,
    ) -> tuple[Figure, Axes]:
        """Desenha uma matriz numérica pronta com rótulos do índice e das colunas.

        O Seaborn mascara células vazias. Passe annot=True para escrever os
        valores e cmap para escolher o mapa de cores.
        """
        self._validate_columns(data)
        error_message = "A matriz do mapa de calor deve conter valores numéricos finitos ou ausentes."
        matrix_types = _REAL_VALUE_TYPES | {"boolean", "empty"}
        if any(pd.api.types.infer_dtype(column) not in matrix_types for _, column in data.items()):
            raise ValueError(error_message)
        try:
            values = data.to_numpy(dtype=float, na_value=np.nan)
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError(error_message) from error
        if np.isinf(values).any() or np.isnan(values).all():
            raise ValueError(f"{error_message} Informe pelo menos um número finito.")

        # O Seaborn aceita NaN na matriz numérica e usa o DataFrame para os rótulos.
        matrix = pd.DataFrame(values, index=data.index, columns=data.columns)
        style = style if style is not None else self.style
        text_options = {"fontsize": style.font_size, **(heatmap_options.pop("annot_kws", None) or {})}

        with self._axes(style, ax, use_palette=False) as (figure, axes):
            sns.heatmap(matrix, annot=annot, annot_kws=text_options, cmap=cmap, ax=axes, **heatmap_options)
            self._format_axes(axes, style, title, xlabel, ylabel, grid=False)

        return figure, axes

    def pie(
        self,
        data: pd.DataFrame,
        *,
        labels: str,
        values: str,
        title: str | None = None,
        legend: bool = False,
        style: ChartStyle | None = None,
        **pie_options,
    ) -> tuple[Figure, Axes]:
        """Desenha uma fatia por linha, usando as colunas de rótulos e valores.

        As opções adicionais são repassadas a Axes.pie, incluindo autopct,
        startangle e colors. Ative legend para exibir os rótulos na legenda.
        """
        self._validate_columns(data, labels, values)
        error_message = (
            f"A coluna {values!r} deve conter valores numéricos, finitos e não negativos, "
            "com pelo menos um valor positivo."
        )
        try:
            weights = data[values].to_numpy(dtype=float, na_value=np.nan)
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError(error_message) from error
        if not np.isfinite(weights).all() or (weights < 0).any() or not (weights > 0).any():
            raise ValueError(error_message)

        style = style if style is not None else self.style
        with self._axes(style, use_palette=False) as (figure, axes):
            if "colors" not in pie_options:
                pie_options["colors"] = sns.color_palette(style.palette, n_colors=len(weights))
            text_options = {"fontsize": style.font_size, **(pie_options.pop("textprops", None) or {})}
            wedges, *_ = axes.pie(
                weights,
                labels=None if legend else data[labels],
                textprops=text_options,
                **pie_options,
            )
            self._format_axes(axes, style, title, grid=False)
            if legend:
                axes.legend(wedges, data[labels], fontsize=style.font_size)

        return figure, axes

    @staticmethod
    def _validate_columns(data: pd.DataFrame, *columns: str) -> None:
        if not isinstance(data, pd.DataFrame):
            raise TypeError("Os dados devem ser um pandas DataFrame.")

        missing = [column for column in dict.fromkeys(columns) if column not in data.columns]
        if missing:
            names = ", ".join(repr(column) for column in missing)
            raise ValueError(f"Colunas inexistentes no DataFrame: {names}.")
        if any(not isinstance(data[column], pd.Series) for column in columns):
            raise ValueError("As colunas selecionadas devem identificar uma única série cada.")
        if data.empty:
            raise ValueError("O DataFrame deve conter pelo menos uma linha e uma coluna.")

    @staticmethod
    def _measure_values(series: pd.Series) -> np.ndarray:
        message = f"A coluna {series.name!r} deve conter números finitos e pode ter valores ausentes."
        if pd.api.types.infer_dtype(series, skipna=True) not in _REAL_VALUE_TYPES:
            raise ValueError(message)
        try:
            values = series.to_numpy(dtype=float, na_value=np.nan)
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError(message) from error
        if np.isinf(values).any() or np.isnan(values).all():
            raise ValueError(message)
        return values

    @staticmethod
    @contextmanager
    def _axes(
        style: ChartStyle, ax: Axes | None = None, *, use_palette: bool = True,
    ) -> Iterator[tuple[Figure, Axes]]:
        if ax is not None:
            yield ax.get_figure(root=True), ax
            return

        figure, axes = plt.subplots(figsize=style.figsize, dpi=style.dpi, layout=style.layout)
        try:
            if use_palette:
                axes.set_prop_cycle(color=sns.color_palette(style.palette))
            yield figure, axes
        except Exception:
            plt.close(figure)
            raise

    @staticmethod
    def _format_axes(
        axes: Axes,
        style: ChartStyle,
        title: str | None,
        xlabel: str | None = None,
        ylabel: str | None = None,
        *,
        grid: bool = True,
    ) -> None:
        if title is not None:
            axes.set_title(title, fontsize=style.font_size + 2)
        if xlabel is not None:
            axes.set_xlabel(xlabel, fontsize=style.font_size)
        if ylabel is not None:
            axes.set_ylabel(ylabel, fontsize=style.font_size)
        axes.tick_params(labelsize=style.font_size)
        axes.set_axisbelow(True)
        axes.grid(False, which="both")
        if grid and style.grid:
            axes.grid(True, axis=style.grid_axis, alpha=style.grid_alpha)
