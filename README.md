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
- [dashboards/app.py](dashboards/app.py) — dashboard interativo em Streamlit (lê os CSVs de `reports/datasets`)
- [tests/](tests/) — testes automatizados

## Modelo de dados

<p align="center">
  <img src="docs/assets/data-model.svg" alt="Modelo relacional de clientes, serviços, contratos, cobranças e servidores" width="85%">
</p>

- **Carga sintética** (`--seed 42`, `--as-of 2026-10-28`): 1.000 clientes, 20 serviços, 5.000 contratos, 30.000 cobranças e 30 servidores.
- **Granularidade:** estime mensalidade contratada no grão de `contratos` e receita recebida/atrasos no grão de `pagamentos`; `servidores` é independente.

## Como executar

1. Copie `.env.example` para `.env` e ajuste a senha do banco.
2. Suba o PostgreSQL e execute a carga inicial. O Compose fixa `--seed 42 --as-of 2026-10-28`, então um banco recriado em qualquer dia gera os mesmos dados que sustentam os CSVs. A carga preserva volumes existentes; para recriar o banco do zero, use antes `docker compose down -v`:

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
uv run --locked python -m streamlit run dashboards/app.py --server.address 127.0.0.1
uv run --locked python -m unittest discover -s tests
```

### Dashboard

O dashboard lê somente os CSVs de `reports/datasets`, então não precisa do PostgreSQL no ar nem do `.env`. O `--server.address 127.0.0.1` mantém o servidor local acessível só a partir da sua máquina. Ele tem seis seções, uma por notebook ou domínio de análise:

| Seção | O que mostra |
| --- | --- |
| Visão geral | Indicadores principais, receita mensal e mix por categoria |
| Receita | Evolução mensal (escala linear ou log), fases de crescimento, categorias (valor ou participação), setores e concentração em clientes |
| Contratações e portfólio | Contratações × novos cadastros, serviços mais contratados, preços por categoria e carteira ativa |
| Clientes | Segmentação por estado e setor (barras, dispersão e mapa de calor) e listas de relacionamento para baixar |
| Risco financeiro | Concentração do saldo atrasado, clientes prioritários para cobrança (percentil ajustável) e distribuição dos atrasos |
| Operação e margem | Capacidade de servidores, receita contratada, custo e margem estimados |

A barra lateral filtra o período das séries mensais e permite excluir o mês parcial (out/2026, com dados só até a data-base).

#### Dashboard online

<!-- Depois de publicar no Streamlit Community Cloud, descomente a linha abaixo e troque a URL pela do seu app:
**[Abrir o dashboard interativo →](https://SEU-APP.streamlit.app)**
-->

Para publicar no [Streamlit Community Cloud](https://share.streamlit.io) (gratuito): crie um app apontando para este repositório, branch `main`, arquivo principal `dashboards/app.py` e Python 3.13. Como o app lê só os CSVs versionados, não precisa de banco nem de variáveis de ambiente. Se mudar as consultas, regenere os CSVs (veja *Dados e CSVs*) e faça commit deles, pois é o que o app publicado exibe.

### Dados e CSVs

As consultas de `sql/analysis` não usam `CURRENT_DATE`: elas leem a data-base da carga em `nexus.data_base()`, função criada pelo `seed.py`. Os CSVs de `reports/datasets` são derivados do banco e das consultas por um script, e `reports/datasets/manifest.json` registra a data-base, o hash de cada consulta e o hash de cada CSV.

```bash
uv run --locked --env-file .env python -m scripts.export_datasets --check   # compara sem gravar; sai com 1 se divergir
uv run --locked --env-file .env python -m scripts.export_datasets           # regenera os CSVs e o manifesto
```

A exportação se recusa a gravar quando a data-base do banco difere da do manifesto. Para adotar outra data-base de propósito, altere `--as-of` no `compose.yaml`, recrie o banco e rode a exportação com `--update-reference`. Se o `--check` apontar que o SQL mudou, regenere os CSVs e revise o diff antes de commitar.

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
