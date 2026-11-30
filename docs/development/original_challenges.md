# Desafios originais

Os enunciados e IDs históricos permanecem disponíveis para acompanhamento e revisão pedagógica. Consulte o [catálogo por domínio](../business_questions.md), o [registro de entregas](delivery_status.md) e os [requisitos do painel](../dashboard_specification.md) para a navegação atual.

## Carteira de clientes e catálogo de serviços (01–05)

<a id="d01"></a>

### 01 · Distribuição geográfica

Consulta SQL: [customer_geography.sql](../../sql/analysis/customer_intelligence/customer_geography.sql)

Em quais estados a Nexus Cloud possui mais clientes? Apresente a quantidade de clientes por estado, começando pelo maior.

<a id="d02"></a>

### 02 · Catálogo de serviços

Consulta SQL: [available_services_above_price_threshold.sql](../../sql/analysis/commercial_performance/available_services_above_price_threshold.sql)

Quais serviços disponíveis possuem mensalidade superior a R$ 300? Apresente seus nomes, categorias e preços, começando pelo mais caro.

<a id="d03"></a>

### 03 · Clientes recentes

Consulta SQL: [recent_customer_registrations.sql](../../sql/analysis/customer_intelligence/recent_customer_registrations.sql)

Quais empresas se cadastraram nos últimos 90 dias? Apresente o nome, o setor, a cidade e a data de cadastro.

<a id="d04"></a>

### 04 · Infraestrutura disponível

Consulta SQL: [active_server_capacity.sql](../../sql/analysis/operational_economics/active_server_capacity.sql)

Quantos servidores estão ativos e qual é a capacidade total de armazenamento deles?

<a id="d05"></a>

### 05 · Preços por categoria

Consulta SQL: [service_prices_by_category.sql](../../sql/analysis/commercial_performance/service_prices_by_category.sql)

Qual é o preço médio, o menor preço e o maior preço dos serviços em cada categoria?

## Contratos e operações (06–12)

<a id="d06"></a>

### 06 · Carteira de contratos

Consulta SQL: [active_contract_portfolio.sql](../../sql/analysis/commercial_performance/active_contract_portfolio.sql)

Quais empresas possuem contratos administrativamente ativos? Apresente a empresa, o serviço, o valor mensal e a data de início.

<a id="d07"></a>

### 07 · Clientes sem contratos

Consulta SQL: [customers_without_contracts.sql](../../sql/analysis/customer_intelligence/customers_without_contracts.sql)

Quais empresas estão cadastradas, mas nunca contrataram nenhum serviço?

<a id="d08"></a>

### 08 · Serviços mais contratados

Consulta SQL: [top_services_by_active_contracts.sql](../../sql/analysis/commercial_performance/top_services_by_active_contracts.sql)

Quais serviços possuem mais contratos ativos? Apresente um ranking com os dez primeiros.

<a id="d09"></a>

### 09 · Clientes com múltiplos contratos

Consulta SQL: [customers_with_multiple_active_contracts.sql](../../sql/analysis/customer_intelligence/customers_with_multiple_active_contracts.sql)

Quais empresas possuem três ou mais contratos ativos? Quantos contratos cada uma possui?

<a id="d10"></a>

### 10 · Serviços sem demanda

Consulta SQL: [services_never_contracted.sql](../../sql/analysis/commercial_performance/services_never_contracted.sql)

Quais serviços do catálogo nunca foram contratados, independentemente de estarem disponíveis atualmente?

<a id="d11"></a>

### 11 · Contratos vencidos

Consulta SQL: [expired_administratively_active_contracts.sql](../../sql/analysis/commercial_performance/expired_administratively_active_contracts.sql)

Quais contratos continuam registrados como ativos mesmo após sua data de encerramento? Apresente a empresa, o serviço, a data de encerramento e os dias decorridos desde então.

<a id="d12"></a>

### 12 · Clientes sem contratos ativos

Consulta SQL: [customers_with_history_without_active_contracts.sql](../../sql/analysis/customer_intelligence/customers_with_history_without_active_contracts.sql)

Quais empresas já contrataram pelo menos um serviço, mas atualmente não possuem nenhum contrato administrativamente ativo?

## Receita e indicadores financeiros (13–19)

<a id="d13"></a>

### 13 · Receita mensal recebida

Consulta SQL: [monthly_cash_receipts.sql](../../sql/analysis/revenue_analytics/monthly_cash_receipts.sql)

Quanto dinheiro a empresa efetivamente recebeu em cada mês? Considere a data do pagamento, não a data do vencimento.

<a id="d14"></a>

### 14 · Clientes inadimplentes

Consulta SQL: [overdue_receivables_by_customer.sql](../../sql/analysis/financial_risk/overdue_receivables_by_customer.sql)

Quais clientes possuem cobranças registradas como atrasadas? Apresente a quantidade de cobranças e o valor total em aberto por cliente.

<a id="d15"></a>

### 15 · Maiores clientes por receita

Consulta SQL: [top_customers_by_cash_receipts.sql](../../sql/analysis/revenue_analytics/top_customers_by_cash_receipts.sql)

Quais são os dez clientes que mais contribuíram para a receita efetivamente recebida pela Nexus Cloud?

<a id="d16"></a>

### 16 · Receita por categoria

Consulta SQL: [cash_receipts_by_service_category.sql](../../sql/analysis/revenue_analytics/cash_receipts_by_service_category.sql)

Qual categoria de serviços gerou a maior receita recebida durante o histórico disponível?

<a id="d17"></a>

### 17 · Taxa de inadimplência

Consulta SQL: [overdue_share_by_billed_amount.sql](../../sql/analysis/financial_risk/overdue_share_by_billed_amount.sql)

Qual percentual do valor total das cobranças registradas corresponde às cobranças atualmente classificadas como atrasadas?

<a id="d18"></a>

### 18 · Receita e custos operacionais

Consulta SQL: [monthly_contracted_revenue_and_estimated_cost.sql](../../sql/analysis/operational_economics/monthly_contracted_revenue_and_estimated_cost.sql)

Qual é a receita mensal contratada pelos contratos administrativamente ativos e qual seria o custo mensal estimado de fornecimento desses serviços? Calcule também a diferença entre os valores.

<a id="d19"></a>

### 19 · Concentração de receita

Consulta SQL: [top_five_customer_revenue_concentration.sql](../../sql/analysis/revenue_analytics/top_five_customer_revenue_concentration.sql)

Qual percentual de toda a receita recebida foi gerado individualmente pelos cinco maiores clientes?

## Séries temporais e análises avançadas (20–25)

<a id="d20"></a>

### 20 · Evolução das contratações

Consulta SQL: [monthly_contract_starts.sql](../../sql/analysis/commercial_performance/monthly_contract_starts.sql)

Quantos novos contratos foram iniciados em cada mês do histórico disponível?

<a id="d21"></a>

### 21 · Cancelamentos

Consulta SQL: [cancelled_contract_share.sql](../../sql/analysis/commercial_performance/cancelled_contract_share.sql)

Qual percentual do total de contratos registrados possui status cancelado? Apresente também a quantidade absoluta.

<a id="d22"></a>

### 22 · Crescimento da receita

Consulta SQL: [monthly_cash_receipts_change.sql](../../sql/analysis/revenue_analytics/monthly_cash_receipts_change.sql)

Como evoluiu a receita efetivamente recebida ao longo dos meses? Calcule a variação percentual de cada mês em relação ao anterior.

<a id="d23"></a>

### 23 · Desempenho por setor

Consulta SQL: [cash_receipts_by_customer_sector.sql](../../sql/analysis/revenue_analytics/cash_receipts_by_customer_sector.sql)

Quais setores econômicos dos clientes geraram mais receita para a Nexus Cloud?

<a id="d24"></a>

### 24 · Atraso nos pagamentos

Consulta SQL: [late_payment_behavior.sql](../../sql/analysis/financial_risk/late_payment_behavior.sql)

Entre as cobranças que foram pagas depois do vencimento, qual foi a quantidade de dias de atraso de cada pagamento? Qual é a média de dias de atraso?

<a id="d25"></a>

### 25 · Clientes acima da média

Consulta SQL: [customers_with_above_average_cash_receipts.sql](../../sql/analysis/revenue_analytics/customers_with_above_average_cash_receipts.sql)

Quais clientes geraram uma receita total superior à média de receita por cliente, considerando todos os clientes cadastrados, inclusive aqueles sem pagamentos?

## Visualizações e indicadores gerenciais (26–30)

As análises 26–29 usam Jupyter Notebook no VS Code, e o painel 30 tem implementação prevista em Python/Streamlit. Consulte a [configuração do ambiente](../environment_setup.md).

<a id="d26"></a>

### 26 · Diagnóstico comercial

Notebook: [commercial_performance.ipynb](../../notebooks/commercial_performance.ipynb)

Como evoluem as contratações e em quais períodos há crescimento ou queda? O escopo inclui um gráfico temporal e três observações sustentadas pelos dados.


<a id="d27"></a>

### 27 · Análise de receita

Notebook: [revenue_analysis.ipynb](../../notebooks/revenue_analysis.ipynb)

Como a receita recebida se distribui por mês e categoria? A análise deve identificar as categorias mais relevantes e as mudanças na composição da receita.


<a id="d28"></a>

### 28 · Perfil dos clientes

Notebook: [customer_segmentation.ipynb](../../notebooks/customer_segmentation.ipynb)

Como os clientes e a receita da carteira se distribuem por estado e setor econômico? A análise deve comparar esses segmentos e identificar concentrações.


<a id="d29"></a>

### 29 · Riscos financeiros

Notebook: [financial_risk.ipynb](../../notebooks/financial_risk.ipynb)

Em quais clientes se concentram as cobranças atrasadas? A análise deve mostrar a distribuição dos valores em aberto e possíveis prioridades de acompanhamento.


<a id="d30"></a>

### 30 · Dashboard executivo

Aplicação inicial: [app.py](../../dashboards/app.py)

O painel deve reunir indicadores de clientes, contratos, receita recebida, cobranças atrasadas, evolução mensal, serviços mais contratados e receita por categoria. O escopo inclui uma breve apresentação dos resultados mais relevantes.
