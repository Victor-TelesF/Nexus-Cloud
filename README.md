<p align="center">
  <img src="docs/assets/nexus-cloud-banner.svg" alt="Nexus Cloud — estudo de caso com dados sintéticos de infraestrutura em nuvem" width="100%">
</p>

# Nexus Cloud — Business & Financial Analytics

Estudo de caso de análise de dados e SQL (PostgreSQL 17) sobre uma provedora fictícia de infraestrutura em nuvem B2B, acompanhando o ciclo entre cadastro, contratação, cobrança, pagamento e capacidade operacional.

## Estrutura do projeto

- [sql/models/model.sql](sql/models/model.sql) — DDL do schema `nexus` (`clientes`, `servico`, `contratos`, `pagamentos`, `servidores`)
- [sql/analysis/](sql/analysis/) — consultas analíticas em PostgreSQL por domínio (`customer_intelligence`, `commercial_performance`, `revenue_analytics`, `financial_risk`, `operational_economics`)
- [seeds/seed.py](seeds/seed.py) — gerador e carga da base sintética
- [reports/datasets/](reports/datasets/) — CSVs exportados das consultas
- [notebooks/](notebooks/) — análises exploratórias e visualizações em Jupyter
- [dashboards/app.py](dashboards/app.py) — aplicação Streamlit (em construção)
- [tests/](tests/) — testes automatizados

## Modelo de dados

<p align="center">
  <img src="docs/assets/data-model.svg" alt="Modelo relacional de clientes, serviços, contratos, cobranças e servidores" width="85%">
</p>

- **Carga sintética** (`--seed 42`, `--as-of 2026-10-28`): 1.000 clientes, 20 serviços, 5.000 contratos, 30.000 cobranças e 30 servidores.
- **Granularidade:** estime mensalidade contratada no grão de `contratos` e receita recebida/atrasos no grão de `pagamentos`; `servidores` é independente.

## Como executar

1. Copie `.env.example` para `.env` e ajuste a senha do banco.
2. Suba o PostgreSQL e execute a carga inicial (preserva volumes existentes; para reproduzir uma data-base em banco vazio, passe `--seed 42 --as-of 2026-10-28` ao `seed.py`):

```bash
docker compose up -d --build
docker compose wait seed
```

3. Instale as dependências Python (3.13+ com `uv`):

```bash
uv sync --locked
```

4. Execute o dashboard ou os testes:

```bash
uv run --locked python -m streamlit run dashboards/app.py
uv run --locked python -m unittest discover -s tests
```

> Conexão local padrão no host: `127.0.0.1:5500` (configurável via `POSTGRES_PORT` no `.env`).

## Principais resultados

| Indicador | Resultado |
| --- | --- |
| Receita recebida (nov/2023–out/2026) | R$ 6.858.603,06 — 46,60% em Banco de dados; top 5 clientes somam 5,67% |
| Carteira ativa | 3.738 contratos · R$ 1.065.381,00/mês estimados · R$ 497.501,89/mês de contribuição estimada |
| Saldo atrasado | R$ 1.308.648,71 (15,37% do total cobrado) |
| Atraso médio | 26,67 dias nas cobranças quitadas após o vencimento |

Os CSVs que sustentam esses números estão em [reports/datasets/](reports/datasets/).

## Tecnologias

PostgreSQL 17, Docker Compose, Python 3.13 com `uv`, pandas, Matplotlib, seaborn, SQLAlchemy, Jupyter e Streamlit.

## Limitações

- Os dados são sintéticos; as conclusões descrevem apenas o cenário fictício.
- A receita mensal contratada usa preços atuais de catálogo e o status administrativo dos contratos.
- O saldo atrasado reflete o estado exportado da base, enquanto a receita recebida usa a data do pagamento.
- Custos históricos e utilização real de infraestrutura não existem na base; o custo é estimado.
- O dashboard Streamlit ainda está em construção.
