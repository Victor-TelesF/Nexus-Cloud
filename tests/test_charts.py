import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.colors import to_hex
from matplotlib.figure import Figure
import numpy as np
import pandas as pd

from dashboards.charts import ChartBuilder, ChartStyle


class ChartBuilderTests(unittest.TestCase):
    def setUp(self):
        self.builder = ChartBuilder()
        self.data = pd.DataFrame({
            "mes": ["Mar", "Jan", "Mar"],
            "contratos": [15, np.nan, 11],
            "cadastros": [8, 7, 5],
            "categoria": ["Backup", "Rede", "Storage"],
            "participacao": [50, 35, 15],
        })

    def test_line_preserves_order_values_and_gaps(self):
        original = self.data.copy(deep=True)
        figure, axes = self.builder.line(self.data, x="mes", y=["contratos", "cadastros"])
        self.addCleanup(plt.close, figure)

        self.assertIsInstance(figure, Figure)
        self.assertIsInstance(axes, Axes)
        self.assertIs(axes.get_figure(), figure)
        self.assertEqual(len(axes.lines), 2)
        for line, column in zip(axes.lines, ("contratos", "cadastros"), strict=True):
            np.testing.assert_array_equal(line.get_xdata(), self.data["mes"])
            np.testing.assert_array_equal(line.get_ydata(), self.data[column])
            self.assertEqual(line.get_label(), column)
        pd.testing.assert_frame_equal(self.data, original)

    def test_pie_draws_wedges_labels_and_percentages(self):
        figure, axes = self.builder.pie(
            self.data, labels="categoria", values="participacao", autopct="%1.1f%%", startangle=90,
        )
        self.addCleanup(plt.close, figure)

        self.assertIsInstance(figure, Figure)
        self.assertIsInstance(axes, Axes)
        self.assertIs(axes.get_figure(), figure)
        self.assertEqual(len(axes.patches), 3)
        self.assertAlmostEqual(axes.patches[0].theta1, 90)
        self.assertAlmostEqual(axes.patches[0].theta2, 270)
        self.assertCountEqual(
            [label.get_text() for label in axes.texts],
            ["Backup", "Rede", "Storage", "50.0%", "35.0%", "15.0%"],
        )

    def test_missing_columns_are_named_in_errors(self):
        with self.assertRaisesRegex(ValueError, "Colunas inexistentes.*'data'.*'receita'"):
            self.builder.line(self.data, x="data", y=["contratos", "receita"])
        with self.assertRaisesRegex(ValueError, "Colunas inexistentes.*'produto'"):
            self.builder.pie(self.data, labels="produto", values="participacao")

    def test_empty_and_ambiguous_inputs_produce_clear_errors(self):
        with self.assertRaisesRegex(ValueError, "pelo menos uma coluna para y"):
            self.builder.line(self.data, x="mes", y=[])
        with self.assertRaisesRegex(TypeError, "pandas DataFrame"):
            self.builder.line({}, x="mes", y="contratos")
        with self.assertRaisesRegex(ValueError, "pelo menos uma linha"):
            self.builder.line(self.data.iloc[:0], x="mes", y="contratos")
        duplicate = self.data[["mes", "contratos", "contratos"]]
        with self.assertRaisesRegex(ValueError, "única série"):
            self.builder.line(duplicate, x="mes", y="contratos")

    def test_pie_rejects_invalid_weights(self):
        for weights in ([0, 0, 0], [5, -1, 2], [5, np.nan, 2], [5, np.inf, 2], [5, "x", 2]):
            with self.subTest(weights=weights):
                with self.assertRaisesRegex(ValueError, "'participacao'.*pelo menos um valor positivo"):
                    self.builder.pie(
                        self.data.assign(participacao=weights), labels="categoria", values="participacao",
                    )

    def test_line_applies_shared_and_per_chart_options(self):
        builder = ChartBuilder(ChartStyle(font_size=13, palette=("#123456", "#abcdef")))
        figure, axes = builder.line(
            self.data, x="mes", y=["contratos", "cadastros"], title="Volume mensal",
            xlabel="Mês", ylabel="Quantidade", legend=True, marker="s", linewidth=2.5,
        )
        self.addCleanup(plt.close, figure)

        self.assertEqual(axes.get_title(), "Volume mensal")
        self.assertEqual(axes.title.get_fontsize(), 15)
        self.assertEqual(axes.get_xlabel(), "Mês")
        self.assertEqual(axes.get_ylabel(), "Quantidade")
        self.assertEqual(axes.xaxis.label.get_fontsize(), 13)
        self.assertEqual([to_hex(line.get_color()) for line in axes.lines], ["#123456", "#abcdef"])
        self.assertEqual([text.get_text() for text in axes.legend_.texts], ["contratos", "cadastros"])
        self.assertEqual(axes.lines[0].get_marker(), "s")
        self.assertEqual(axes.lines[0].get_linewidth(), 2.5)

        figure, axes = builder.line(
            self.data, x="mes", y="cadastros", color="purple",
            style=ChartStyle(figsize=(8, 4), dpi=144, layout="constrained", grid_axis="y", grid_alpha=0.6),
        )
        self.addCleanup(plt.close, figure)
        np.testing.assert_array_equal(figure.get_size_inches(), [8, 4])
        self.assertEqual(figure.dpi, 144)
        self.assertEqual(figure.get_layout_engine().__class__.__name__, "ConstrainedLayoutEngine")
        self.assertEqual(to_hex(axes.lines[0].get_color()), to_hex("purple"))
        self.assertFalse(any(line.get_visible() for line in axes.get_xgridlines()))
        self.assertTrue(all(line.get_visible() and line.get_alpha() == 0.6 for line in axes.get_ygridlines()))

    def test_line_supports_overlay_on_an_existing_axis(self):
        figure, axes = plt.subplots()
        self.addCleanup(plt.close, figure)
        secondary = axes.twinx()
        count = len(plt.get_fignums())

        result = self.builder.line(
            self.data, x="mes", y="cadastros", ax=secondary, style=ChartStyle(grid=False),
        )
        self.assertEqual(result, (figure, secondary))
        self.assertEqual(len(plt.get_fignums()), count)
        self.assertEqual(len(axes.lines), 0)
        self.assertEqual(len(secondary.lines), 1)
        self.assertFalse(any(line.get_visible() for line in secondary.get_ygridlines()))

    def test_pie_supports_legend_and_explicit_colors(self):
        figure, axes = self.builder.pie(
            self.data, labels="categoria", values="participacao", title="Participação",
            legend=True, colors=["red", "blue", "orange"], style=ChartStyle(font_size=14),
        )
        self.addCleanup(plt.close, figure)

        self.assertEqual(axes.title.get_text(), "Participação")
        self.assertEqual(to_hex(axes.patches[0].get_facecolor()), to_hex("red"))
        self.assertEqual([text.get_text() for text in axes.legend_.texts], list(self.data["categoria"]))
        self.assertEqual(axes.legend_.texts[0].get_fontsize(), 14)

    def test_bar_preserves_category_order_and_values_in_both_orientations(self):
        for horizontal in (False, True):
            with self.subTest(horizontal=horizontal):
                figure, axes = self.builder.bar(
                    self.data, x="categoria", y="participacao", horizontal=horizontal,
                    color="purple", legend=True,
                )
                self.addCleanup(plt.close, figure)

                self.assertIsInstance(figure, Figure)
                self.assertIsInstance(axes, Axes)
                self.assertIs(axes.get_figure(), figure)
                tick_labels = axes.get_yticklabels() if horizontal else axes.get_xticklabels()
                self.assertEqual([tick.get_text() for tick in tick_labels], list(self.data["categoria"]))
                values = [bar.get_width() if horizontal else bar.get_height() for bar in axes.patches]
                self.assertEqual(values, list(self.data["participacao"]))
                self.assertEqual(to_hex(axes.patches[0].get_facecolor()), to_hex("purple"))
                self.assertEqual(axes.get_legend().get_texts()[0].get_text(), "participacao")

    def test_bar_preserves_missing_numeric_values(self):
        data = self.data.assign(valores=pd.array([3, pd.NA, 5], dtype="Int64"))
        figure, axes = self.builder.bar(data, x="categoria", y="valores")
        self.addCleanup(plt.close, figure)

        np.testing.assert_array_equal([bar.get_height() for bar in axes.patches], [3, np.nan, 5])
        self.assertIs(data["valores"].iloc[1], pd.NA)

    def test_scatter_draws_points_and_group_legend(self):
        style = ChartStyle(palette=("#123456", "#abcdef"), font_size=13)
        figure, axes = self.builder.scatter(
            self.data, x="cadastros", y="participacao", hue="mes", style=style, s=42,
        )
        self.addCleanup(plt.close, figure)

        self.assertIs(axes.get_figure(), figure)
        points = axes.collections[0]
        np.testing.assert_array_equal(points.get_offsets(), self.data[["cadastros", "participacao"]])
        np.testing.assert_array_equal(points.get_sizes(), [42])
        self.assertEqual([to_hex(color) for color in points.get_facecolors()], ["#123456", "#abcdef", "#123456"])
        labels = axes.get_legend().get_texts()
        self.assertEqual([label.get_text() for label in labels], ["Mar", "Jan"])
        self.assertTrue(all(label.get_fontsize() == 13 for label in labels))

    def test_histogram_counts_values_in_explicit_intervals(self):
        data = self.data.assign(amostras=pd.array([1, pd.NA, 4], dtype="Int64"))
        figure, axes = self.builder.histogram(
            data, x="amostras", bins=[0, 2, 5], xlabel="Valor", legend=True,
        )
        self.addCleanup(plt.close, figure)

        self.assertIs(axes.get_figure(), figure)
        self.assertEqual(axes.get_xlabel(), "Valor")
        self.assertEqual([bar.get_x() for bar in axes.patches], [0, 2])
        self.assertEqual([bar.get_width() for bar in axes.patches], [2, 3])
        self.assertEqual([bar.get_height() for bar in axes.patches], [1, 1])
        self.assertEqual(axes.get_legend().get_texts()[0].get_text(), "amostras")

    def test_boxplot_draws_one_box_per_group(self):
        data = pd.DataFrame({"grupo": ["A"] * 3 + ["B"] * 3, "valor": [1, 3, 5, 8, 10, 12]})
        figure, axes = self.builder.boxplot(data, x="grupo", y="valor", order=["B", "A"], color="purple")
        self.addCleanup(plt.close, figure)

        self.assertIs(axes.get_figure(), figure)
        self.assertEqual([tick.get_text() for tick in axes.get_xticklabels()], ["B", "A"])
        quartiles = [np.unique(box.get_path().vertices[:, 1]).tolist() for box in axes.patches]
        self.assertEqual(quartiles, [[9, 11], [2, 4]])

    def test_heatmap_draws_matrix_and_preserves_labels_and_missing_values(self):
        data = pd.DataFrame(
            {"A": pd.array([1, pd.NA], dtype="Int64"), "B": [2.0, 3.0]},
            index=pd.Index(["Jan", "Fev"], name="Mês"),
        )
        original = data.copy(deep=True)
        figure, axes = self.builder.heatmap(data, cmap="magma", annot=True, fmt=".0f", cbar=False)
        self.addCleanup(plt.close, figure)

        self.assertIs(axes.get_figure(), figure)
        self.assertEqual(len(figure.axes), 1)
        self.assertEqual(axes.get_ylabel(), "Mês")
        self.assertEqual([tick.get_text() for tick in axes.get_xticklabels()], ["A", "B"])
        self.assertEqual([tick.get_text() for tick in axes.get_yticklabels()], ["Jan", "Fev"])
        self.assertEqual([item.get_text() for item in axes.texts], ["1", "2", "3"])
        self.assertEqual(axes.collections[0].get_cmap().name, "magma")
        mask = np.ma.getmaskarray(axes.collections[0].get_array())
        np.testing.assert_array_equal(mask, [[False, False], [True, False]])
        pd.testing.assert_frame_equal(data, original)

    def test_new_charts_report_missing_columns_and_invalid_numeric_data(self):
        for method, options in (
            (self.builder.bar, {"x": "categoria", "y": "ausente"}),
            (self.builder.scatter, {"x": "cadastros", "y": "participacao", "hue": "ausente"}),
            (self.builder.histogram, {"x": "ausente"}),
            (self.builder.boxplot, {"y": "participacao", "x": "ausente"}),
        ):
            with self.subTest(method=method.__name__):
                with self.assertRaisesRegex(ValueError, "Colunas inexistentes.*'ausente'"):
                    method(self.data, **options)

        with self.assertRaisesRegex(ValueError, "'categoria'.*números finitos"):
            self.builder.histogram(self.data, x="categoria")
        with self.assertRaisesRegex(ValueError, "'categoria'.*números finitos"):
            self.builder.bar(self.data, x="mes", y="categoria")
        with self.assertRaisesRegex(ValueError, "'categoria'.*números finitos"):
            self.builder.boxplot(self.data, y="categoria")
        with self.assertRaisesRegex(ValueError, "matriz.*valores numéricos"):
            self.builder.heatmap(self.data[["categoria"]])
        with self.assertRaisesRegex(ValueError, "matriz.*valores numéricos"):
            self.builder.heatmap(pd.DataFrame({"data": pd.date_range("2025-01-01", periods=3)}))
        with self.assertRaisesRegex(ValueError, "pelo menos uma linha"):
            self.builder.heatmap(self.data.iloc[:0])

    def test_building_neither_displays_nor_exports_and_caller_can_save(self):
        with patch.object(plt, "show") as show, patch.object(Figure, "savefig") as savefig:
            figure, axes = self.builder.line(self.data, x="mes", y="cadastros")
            self.addCleanup(plt.close, figure)
            show.assert_not_called()
            savefig.assert_not_called()

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "cadastros.png"
            axes.set_title("Título personalizado após a geração")
            figure.savefig(output)
            self.assertTrue(output.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_matplotlib_style_is_unchanged_after_building_or_failing(self):
        with plt.rc_context({"axes.facecolor": "#eeeeee", "axes.grid": True, "font.size": 16}):
            original = dict(plt.rcParams)
            style = ChartStyle(font_size=8, dpi=90, palette="deep", grid=False)
            line, _ = self.builder.line(self.data, x="mes", y="cadastros", style=style)
            self.addCleanup(plt.close, line)
            pie, _ = self.builder.pie(self.data, labels="categoria", values="participacao", style=style)
            self.addCleanup(plt.close, pie)

            for method, data, options in (
                (self.builder.bar, self.data, {"x": "categoria", "y": "participacao"}),
                (self.builder.scatter, self.data, {"x": "cadastros", "y": "participacao", "hue": "mes"}),
                (self.builder.histogram, self.data, {"x": "cadastros"}),
                (self.builder.boxplot, self.data, {"y": "participacao"}),
                (self.builder.heatmap, self.data[["cadastros", "participacao"]], {}),
            ):
                figure, _ = method(data, style=style, **options)
                self.addCleanup(plt.close, figure)
                figure.canvas.draw()

            figures = plt.get_fignums()
            with self.assertRaises(ValueError):
                self.builder.line(
                    self.data, x="mes", y="cadastros", style=ChartStyle(palette="paleta-inexistente"),
                )
            self.assertEqual(plt.get_fignums(), figures)
            self.assertEqual(dict(plt.rcParams), original)
