<p align="center">
  <img src="docs/assets/nexus-cloud-banner.svg" alt="Nexus Cloud — estudo de caso com dados sintéticos de infraestrutura em nuvem" width="100%">
</p>

# Nexus Cloud — Business & Financial Analytics

*Commercial Performance, Revenue Intelligence & Financial Risk*

**Quanto a provedora de nuvem vendeu, quanto cobrou e quanto entrou no caixa?**

## Visão geral

A Nexus Cloud é uma provedora fictícia de infraestrutura B2B. Um cliente pode contratar um banco de dados em janeiro, receber uma cobrança em fevereiro e pagá-la em março. Este estudo de caso usa dados sintéticos para acompanhar esses eventos, estimar a contribuição mensal da carteira e identificar onde se concentram recebimentos e atrasos.

[Relatório executivo](reports/executive_summary.md) · [Perguntas de negócio](docs/business_questions.md) · [Reproduzir localmente](docs/environment_setup.md)

## Objetivos de negócio

- Entender a composição da carteira e a evolução de novas contratações.
- Identificar as categorias e os clientes com maior participação nos recebimentos.
- Dimensionar o saldo atrasado e distinguir exposição atual de pagamentos feitos após o prazo.
- Estimar a contribuição mensal da carteira ativa e medir a capacidade nominal disponível.

## Dimensão e características dos dados

A carga sintética reconstruída para a data-base **28/10/2026** contém **1.000 clientes, 5.000 contratos, 30.000 cobranças, 20 serviços e 30 servidores**. Os cadastros observados começam em outubro de 2023. As séries de contratações e recebimentos abrangem novembro de 2023 a outubro de 2026. Os vencimentos estendem-se até novembro de 2026. O gerador local define as distribuições, valores e estados. [Geração e reprodução](seeds/README.md) · [Verificação](docs/analytical_methodology.md#validação-e-reconciliação)

## Sumário executivo

| Indicador | Resultado e população | Evidência |
| --- | --- | --- |
| Receita recebida | **R$ 6.858.603,06** nas cobranças pagas de nov/2023 a out/2026, pela data do pagamento. | [Série mensal](reports/datasets/revenue_analytics/monthly_cash_receipts.csv) |
| Receita mensal contratada estimada | **R$ 1.065.381,00/mês** pelos preços de catálogo dos 3.738 contratos administrativamente ativos. | [Carteira](reports/datasets/commercial_performance/active_contract_portfolio.csv) · [Estimativa](reports/datasets/operational_economics/monthly_contracted_revenue_and_estimated_cost.csv) |
| Saldo atrasado | **R$ 1.308.648,71** em 4.740 cobranças de 660 clientes, conforme o status na base exportada. | [Saldo por cliente](reports/datasets/financial_risk/overdue_receivables_by_customer.csv) |
| Inadimplência por valor | **15,37%** dos R$ 8.515.680,85 em cobranças registradas, incluindo pagas, pendentes e atrasadas. | [Taxa por valor](reports/datasets/financial_risk/overdue_share_by_billed_amount.csv) |
| Concentração de recebimentos | **5,67%** da receita recebida no histórico veio dos cinco maiores clientes juntos. | [Participação conjunta](reports/datasets/revenue_analytics/top_five_customer_revenue_concentration.csv) |
| Comportamento de pagamento | **26,67 dias** de atraso médio entre 7.107 cobranças quitadas após o vencimento. | [Contagem](reports/datasets/financial_risk/late_payment_count.csv) · [Média](reports/datasets/financial_risk/mean_late_payment_days.csv) |

## Principais descobertas

- **Banco de dados gerou R$ 3.196.190,92, ou 46,60% dos recebimentos.** A categoria tem o maior peso no caixa do cenário sintético. A composição por mês ainda precisa de validação e interpretação para avaliar se essa participação persistiu ao longo do período. [Recebimentos por categoria](reports/datasets/revenue_analytics/cash_receipts_by_service_category.csv) · [Investigação de receita](notebooks/revenue_analysis.ipynb)
- **Contratações subiram de 131 em janeiro para 600 em outubro de 2026.** Nos mesmos extremos, os novos cadastros passaram de 25 para 3. As séries descrevem eventos distintos. A contribuição de clientes novos e já cadastrados segue como hipótese a investigar. [Série de contratos](reports/datasets/commercial_performance/monthly_contract_starts.csv) · [Diagnóstico comercial](notebooks/commercial_performance.ipynb)
- **Na carteira cadastrada, 184 empresas nunca contrataram e 20 têm histórico, porém nenhum contrato administrativamente ativo.** Os grupos permitem investigar aquisição e reativação separadamente. As consultas identificam elegibilidade pelo histórico de contratos, com interesse comercial ainda por avaliar. [Sem histórico](reports/datasets/customer_intelligence/customers_without_contracts.csv) · [Com histórico](reports/datasets/customer_intelligence/customers_with_history_without_active_contracts.csv)

Os períodos representam eventos observados. A última competência pode estar incompleta e os CSVs carecem de data de extração. O relatório consolida as reconciliações, as implicações e as recomendações condicionadas aos dados. [Relatório executivo](reports/executive_summary.md)

## Domínios analíticos

| Domínio | Responsabilidade e artefatos |
| --- | --- |
| Customer Intelligence | Perfil, distribuição e segmentação de clientes. [Perguntas](docs/business_questions.md#customer-intelligence) · [SQL](sql/analysis/customer_intelligence/) · [CSV](reports/datasets/customer_intelligence/) |
| Commercial Performance | Catálogo, adoção, contratações e cancelamentos. [Perguntas](docs/business_questions.md#commercial-performance) · [SQL](sql/analysis/commercial_performance/) · [CSV](reports/datasets/commercial_performance/) |
| Revenue Analytics | Evolução, composição e concentração dos recebimentos. [Perguntas](docs/business_questions.md#revenue-analytics) · [SQL](sql/analysis/revenue_analytics/) · [CSV](reports/datasets/revenue_analytics/) |
| Financial Risk | Saldo atrasado, inadimplência e comportamento de pagamento. [Perguntas](docs/business_questions.md#financial-risk) · [SQL](sql/analysis/financial_risk/) · [CSV](reports/datasets/financial_risk/) |
| Operational Economics | Capacidade nominal, custo e contribuição estimados. [Perguntas](docs/business_questions.md#operational-economics) · [SQL](sql/analysis/operational_economics/) · [CSV](reports/datasets/operational_economics/) |

## Visualizações e dashboard

O diagnóstico comercial traz séries mensais de contratações e cadastros, além de três observações. O notebook de receita traz gráficos de participação acumulada, evolução mensal total e valores mensais por categoria. Ambos seguem em desenvolvimento. Segmentação e concentração do saldo atrasado têm escopo definido. O Streamlit dispõe de página inicial com o título. Os indicadores, gráficos e filtros do painel estão planejados. [Notebooks e situação](notebooks/README.md) · [Especificação do dashboard](docs/dashboard_specification.md)

## Modelo de dados

<p align="center">
  <img src="docs/assets/data-model.svg" alt="Modelo relacional de clientes, serviços, contratos, cobranças e servidores" width="85%">
</p>

Cada cliente pode contratar vários serviços, e cada contrato pode gerar várias cobranças. A junção contrato–cobrança repete a mensalidade do catálogo a cada cobrança. Por isso, a estimativa mensal usa o grão de contrato e o caixa usa o grão de cobrança. Servidores têm cadastro independente. [Modelo relacional](docs/data_model.md) · [Dicionário de dados](docs/data_dictionary.md)

## Metodologia analítica

O gerador Python prepara a carga sintética e valida sua integridade. As consultas PostgreSQL produzem as agregações e os CSVs registram os resultados disponíveis. Os notebooks combinam exportações e leituras do banco para explorar e visualizar os dados. Nesta revisão, os indicadores publicados foram reconciliados com as fontes e reapurados em memória a partir da carga identificada pelo manifesto local. [Metodologia, métricas e divergências](docs/analytical_methodology.md)

## Tecnologias utilizadas

PostgreSQL 17 armazena e consulta os dados. Docker Compose organiza o banco e a carga inicial. Python e uv gerenciam o ambiente de análise. Jupyter, pandas, Matplotlib e seaborn apoiam a exploração e a visualização, com acesso ao banco via SQLAlchemy e psycopg. Streamlit fornece a estrutura inicial do painel.

## Reprodutibilidade

Na raiz do repositório, copie `.env.example` para `.env` em uma configuração nova e ajuste as credenciais. Com Docker Compose, Python 3.13 ou superior e uv instalados, execute:

```bash
docker compose up -d --build
docker compose wait seed
docker compose logs seed
uv sync --locked
```

Use o PostgreSQL em `127.0.0.1:5500` por padrão. Abra a raiz no VS Code, selecione o kernel de `.venv` e execute os notebooks a partir da raiz. A carga inicial do Compose preserva bases existentes. O guia detalha como reproduzir a data-base, exportar SQL, executar os testes e abrir a página inicial. [Configuração do ambiente](docs/environment_setup.md)

## Limitações

Os dados representam distribuições geradas para um cenário fictício. As conclusões descrevem esse cenário. A receita mensal contratada usa preços atuais de catálogo e status administrativos. Custos históricos, utilização de infraestrutura e eventos de mudança de status exigem dados adicionais. O saldo atrasado e seu denominador descrevem o estado exportado, enquanto o caixa usa as datas de pagamento. [Limites do modelo](docs/data_model.md#limites-estruturais)

## Documentação complementar

- Regras comerciais, financeiras e operacionais. [Contexto de negócio](docs/business_context.md)
- Definições, recortes e critérios de reconciliação. [Metodologia](docs/analytical_methodology.md)
- Extrações verificadas, implicações e investigações abertas. [Relatório executivo](reports/executive_summary.md)
- Configuração do banco, Jupyter e Streamlit. [Ambiente](docs/environment_setup.md)
- Rastreabilidade das entregas e critérios de revisão. [Histórico de desenvolvimento](docs/development/)
