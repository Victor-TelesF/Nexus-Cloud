import gc
import unittest
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from streamlit.testing.v1 import AppTest

from dashboards import metrics
from dashboards.data import read_dataset

APP = str(Path(__file__).resolve().parents[1] / "dashboards" / "app.py")


class DashboardAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Outros testes deixam figuras do Matplotlib abertas com backend Tk. Se o coletor de lixo as destrói
        # na thread do AppTest, o Tcl trava por minutos; fechá-las aqui, na thread principal, evita isso.
        matplotlib.use("Agg")
        plt.close("all")
        gc.collect()

    def run_app(self):
        return AppTest.from_file(APP, default_timeout=120).run()

    def assertClean(self, app):
        self.assertEqual([e.value for e in app.exception], [])
        self.assertEqual([e.value for e in app.error], [])

    def test_renders_all_sections(self):
        app = self.run_app()
        self.assertClean(app)
        labels = [tab.label for tab in app.tabs]
        for section in ("Visão geral", "Receita", "Contratações e portfólio", "Clientes", "Risco financeiro",
                        "Operação e margem"):
            self.assertIn(section, labels)

    def test_headline_numbers_come_from_the_csvs(self):
        app = self.run_app()
        values = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(values["Contratos ativos"], "3.738")
        self.assertEqual(values["Receita recebida (histórico)"], "R$ 6,86 mi")

    def test_partial_month_toggle_trims_the_period(self):
        app = self.run_app()
        app.sidebar.toggle[0].set_value(False).run()
        self.assertClean(app)
        self.assertEqual(app.sidebar.select_slider[0].value[1].strftime("%Y-%m"), "2026-09")

    def test_period_filter_narrows_the_series(self):
        # O AppTest não aguenta várias execuções com select_slider; por isso o período entra antes da primeira.
        months = list(metrics.monthly_revenue(read_dataset("revenue_analytics", "monthly_cash_receipts"))["data"])
        app = AppTest.from_file(APP, default_timeout=120)
        app.session_state["period"] = (months[10], months[20])
        app.run()
        self.assertClean(app)
        self.assertEqual(app.sidebar.select_slider[0].value, (months[10], months[20]))

    def test_widgets_do_not_break_the_app(self):
        app = self.run_app()
        for radio in app.radio:
            radio.set_value(radio.options[-1])
        for toggle in app.toggle:
            toggle.set_value(True)
        for slider in app.slider:
            slider.set_value(slider.min)
        app.run()
        self.assertClean(app)

    def test_empty_selection_shows_warning_instead_of_failing(self):
        app = self.run_app()
        for widget in app.multiselect:
            if widget.label in {"Categorias", "Estados"}:
                widget.set_value([])
        app.run()
        self.assertClean(app)
        self.assertGreaterEqual(len(app.warning), 2)


if __name__ == "__main__":
    unittest.main()
