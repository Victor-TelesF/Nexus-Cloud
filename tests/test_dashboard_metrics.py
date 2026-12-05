from datetime import date
import unittest

import pandas as pd

from dashboards import metrics
from dashboards.data import read_dataset
from dashboards.formatting import formatar_br, percentual, reais, reais_compacto, reais_md, rotulo_mes


class FormattingTests(unittest.TestCase):
    def test_brazilian_number_format(self):
        self.assertEqual(formatar_br(1234567.891, 2), "1.234.567,89")
        self.assertEqual(reais(8405), "R$ 8.405")
        self.assertEqual(percentual(15.37, 2), "15,37%")

    def test_markdown_currency_escapes_the_dollar_sign(self):
        # Dois "$" no mesmo parágrafo viram fórmula LaTeX no st.markdown/st.info.
        self.assertEqual(reais_md(9871), "R\\$ 9.871")
        self.assertNotIn("$", reais_md(9871).replace("\\$", ""))

    def test_compact_currency(self):
        self.assertEqual(reais_compacto(6858603.06), "R$ 6,86 mi")
        self.assertEqual(reais_compacto(497501.89), "R$ 497,5 mil")
        self.assertEqual(reais_compacto(980), "R$ 980")

    def test_month_label(self):
        self.assertEqual(rotulo_mes(pd.Timestamp("2026-10-01")), "out/2026")


class PartialMonthTests(unittest.TestCase):
    def test_data_base_inside_month_is_partial(self):
        self.assertEqual(metrics.partial_month(date(2026, 10, 28)), pd.Timestamp("2026-10-01"))

    def test_data_base_on_month_end_is_complete(self):
        self.assertIsNone(metrics.partial_month(date(2026, 10, 31)))


class RevenueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.revenue = metrics.monthly_revenue(read_dataset("revenue_analytics", "monthly_cash_receipts"))

    def test_total_matches_readme(self):
        self.assertAlmostEqual(self.revenue["receita"].sum(), 6858603.06, places=2)

    def test_months_are_sorted_and_first_has_no_change(self):
        self.assertTrue(self.revenue["data"].is_monotonic_increasing)
        self.assertTrue(pd.isna(self.revenue["variacao_pct"].iloc[0]))

    def test_phases_match_notebook(self):
        phases = metrics.revenue_phases(self.revenue)
        self.assertEqual([round(m, 1) for m in phases["Multiplicador"]], [5.1, 1.7, 5.5])
        self.assertEqual(list(phases["Meses com queda"]), ["1 de 10", "6 de 11", "0 de 11"])

    def test_category_growth_matches_notebook(self):
        pivot = metrics.category_pivot(read_dataset("revenue_analytics", "monthly_cash_receipts_by_service_category"))
        growth = metrics.category_growth(pivot, pd.Timestamp("2026-10-01")).set_index("Categoria")
        self.assertEqual(round(growth.loc["Hospedagem", "Crescimento (×)"], 1), 45.8)
        self.assertEqual(round(growth.loc["Banco de dados", "Crescimento (×)"], 1), 37.6)
        # O notebook conta 12 quedas por incluir a variação de out/2026, que é parcial; aqui o mês parcial fica de fora.
        self.assertEqual(growth.loc["Computação", "Meses com queda"], 11)
        self.assertEqual(growth.loc["Computação", "Meses analisados"], 34)

    def test_category_pivot_adds_up_to_monthly_revenue(self):
        pivot = metrics.category_pivot(read_dataset("revenue_analytics", "monthly_cash_receipts_by_service_category"))
        self.assertAlmostEqual(pivot.sum().sum(), self.revenue["receita"].sum(), places=2)
        shares = metrics.share_of_total(pivot)
        self.assertTrue(((shares.sum(axis=1) - 100).abs() < 1e-9).all())


class SegmentationTests(unittest.TestCase):
    def test_state_summary_matches_notebook(self):
        segmentation = read_dataset("customer_intelligence", "customer_segmentation_by_state_and_sector")
        by_state = metrics.summarize_segment(segmentation, "estado")
        self.assertEqual(by_state.loc[0, "estado"], "SP")
        self.assertEqual(by_state.loc[0, "quantidade_clientes"], 238)
        self.assertEqual(round(by_state.loc[0, "pct_receita"], 1), 32.2)

    def test_sector_ticket_matches_notebook(self):
        segmentation = read_dataset("customer_intelligence", "customer_segmentation_by_state_and_sector")
        by_sector = metrics.summarize_segment(segmentation, "setor").set_index("setor")
        self.assertEqual(round(by_sector.loc["Saúde", "receita_por_cliente"]), 9333)


class OverdueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.customers = metrics.overdue_concentration(read_dataset("financial_risk", "overdue_receivables_by_customer"))

    def test_concentration_is_cumulative_and_ends_at_100(self):
        self.assertTrue(self.customers["pct_saldo_acumulado"].is_monotonic_increasing)
        self.assertAlmostEqual(self.customers["pct_saldo_acumulado"].iloc[-1], 100.0)

    def test_ten_percent_of_base_matches_notebook(self):
        top_10_pct = self.customers.loc[self.customers["pct_clientes"] >= 10, "pct_saldo_acumulado"].iloc[0]
        self.assertGreater(top_10_pct, 47)
        self.assertLess(top_10_pct, 49)

    def test_priority_matches_notebook(self):
        priority = metrics.flag_priority(self.customers, 0.9).query("prioritario")
        self.assertEqual(len(priority), 44)
        self.assertEqual(round(priority["pct_saldo"].sum(), 1), 34.7)

    def test_looser_cutoff_flags_more_customers(self):
        strict = metrics.flag_priority(self.customers, 0.95)["prioritario"].sum()
        loose = metrics.flag_priority(self.customers, 0.75)["prioritario"].sum()
        self.assertLess(strict, loose)


if __name__ == "__main__":
    unittest.main()
