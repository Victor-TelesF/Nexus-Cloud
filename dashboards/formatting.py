"""Formatação de números e datas no padrão brasileiro."""

import pandas as pd

MESES = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


def formatar_br(valor: float, casas: int = 0) -> str:
    """Formata número no padrão brasileiro: 1.234,5."""
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def reais(valor: float, casas: int = 0) -> str:
    return f"R$ {formatar_br(valor, casas)}"


def reais_md(valor: float, casas: int = 0) -> str:
    """Como reais(), mas com o cifrão escapado: dois "$" no mesmo parágrafo viram fórmula LaTeX no markdown."""
    return reais(valor, casas).replace("$", "\\$")


def reais_compacto(valor: float) -> str:
    """R$ 6,86 mi, R$ 497,5 mil ou R$ 980."""
    absoluto = abs(valor)
    if absoluto >= 1_000_000:
        return f"R$ {formatar_br(valor / 1_000_000, 2)} mi"
    if absoluto >= 10_000:
        return f"R$ {formatar_br(valor / 1_000, 1)} mil"
    return reais(valor)


def percentual(valor: float, casas: int = 1) -> str:
    return f"{formatar_br(valor, casas)}%"


def rotulo_mes(data: pd.Timestamp) -> str:
    """Rótulo curto de mês, como 'out/2026'."""
    return f"{MESES[data.month - 1]}/{data.year}"
