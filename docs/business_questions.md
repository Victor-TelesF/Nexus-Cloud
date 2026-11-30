# Perguntas de negócio

Cada pergunta aponta para seus artefatos. Os identificadores nas âncoras preservam a rastreabilidade das revisões anteriores. A situação e os requisitos de revisão estão no [registro de entregas](development/delivery_status.md) e nos [critérios de validação](development/review_criteria.md).

## Customer Intelligence

Perfil, distribuição e segmentação da carteira de clientes.

<a id="d01"></a>

### Distribuição geográfica

Em quais estados a Nexus Cloud possui mais clientes? Apresente a quantidade de clientes por estado, começando pelo maior.

[SQL](../sql/analysis/customer_intelligence/customer_geography.sql) · [CSV](../reports/datasets/customer_intelligence/customer_geography.csv)

<a id="d03"></a>

### Clientes recentes

Quais empresas se cadastraram nos últimos 90 dias? Apresente o nome, o setor, a cidade e a data de cadastro.

A janela depende da data de execução. A exportação disponível precisa de nova conferência de população e ordenação.

[SQL](../sql/analysis/customer_intelligence/recent_customer_registrations.sql) · [CSV](../reports/datasets/customer_intelligence/recent_customer_registrations.csv)

<a id="d07"></a>

### Clientes sem contratos

Quais empresas estão cadastradas, mas nunca contrataram nenhum serviço?

[SQL](../sql/analysis/customer_intelligence/customers_without_contracts.sql) · [CSV](../reports/datasets/customer_intelligence/customers_without_contracts.csv)

<a id="d09"></a>

### Clientes com múltiplos contratos

Quais empresas possuem três ou mais contratos ativos? Quantos contratos cada uma possui?

[SQL](../sql/analysis/customer_intelligence/customers_with_multiple_active_contracts.sql) · [CSV](../reports/datasets/customer_intelligence/customers_with_multiple_active_contracts.csv)

<a id="d12"></a>

### Clientes sem contratos ativos

Quais empresas já contrataram pelo menos um serviço, mas atualmente não possuem nenhum contrato administrativamente ativo?

[SQL](../sql/analysis/customer_intelligence/customers_with_history_without_active_contracts.sql) · [CSV](../reports/datasets/customer_intelligence/customers_with_history_without_active_contracts.csv)

<a id="d28"></a>

### Segmentação de clientes e receita

Como os clientes e a receita da carteira se distribuem por estado e setor econômico? A análise deve comparar esses segmentos e identificar concentrações.

As visões por [estado](#d01) e por [receita do setor](#d23) dão cobertura parcial. Compare clientes e receita por segmento, conte cada cliente uma vez na população e inclua clientes sem recebimentos na contagem de cadastrados.

[Notebook](../notebooks/customer_segmentation.ipynb)

## Commercial Performance

Catálogo, adoção de serviços, novas contratações, cancelamentos e oportunidades comerciais.

<a id="d02"></a>

### Catálogo de serviços

Quais serviços disponíveis possuem mensalidade superior a R$ 300? Apresente seus nomes, categorias e preços, começando pelo mais caro.

[SQL](../sql/analysis/commercial_performance/available_services_above_price_threshold.sql) · [CSV](../reports/datasets/commercial_performance/available_services_above_price_threshold.csv)

<a id="d05"></a>

### Preços por categoria

Qual é o preço médio, o menor preço e o maior preço dos serviços em cada categoria?

[SQL](../sql/analysis/commercial_performance/service_prices_by_category.sql) · [CSV](../reports/datasets/commercial_performance/service_prices_by_category.csv)

<a id="d06"></a>

### Carteira de contratos

Quais empresas possuem contratos administrativamente ativos? Apresente a empresa, o serviço, o valor mensal e a data de início.

A carteira reflete o status administrativo. O controle de registros com término anterior à data de referência tem [consulta própria](#d11).

[SQL](../sql/analysis/commercial_performance/active_contract_portfolio.sql) · [CSV](../reports/datasets/commercial_performance/active_contract_portfolio.csv)

<a id="d08"></a>

### Serviços mais contratados

Quais serviços possuem mais contratos ativos? Apresente um ranking com os dez primeiros.

[SQL](../sql/analysis/commercial_performance/top_services_by_active_contracts.sql) · [CSV](../reports/datasets/commercial_performance/top_services_by_active_contracts.csv)

<a id="d10"></a>

### Serviços sem demanda

Quais serviços do catálogo nunca foram contratados, independentemente de estarem disponíveis atualmente?

[SQL](../sql/analysis/commercial_performance/services_never_contracted.sql) · [CSV](../reports/datasets/commercial_performance/services_never_contracted.csv)

<a id="d11"></a>

### Contratos ativos com término ultrapassado

Quais contratos continuam registrados como ativos mesmo após sua data de encerramento? Apresente a empresa, o serviço, a data de encerramento e os dias decorridos desde então.

[SQL](../sql/analysis/commercial_performance/expired_administratively_active_contracts.sql) · [CSV](../reports/datasets/commercial_performance/expired_administratively_active_contracts.csv)

<a id="d20"></a>

### Evolução das contratações

Quantos novos contratos foram iniciados em cada mês do histórico disponível?

[SQL](../sql/analysis/commercial_performance/monthly_contract_starts.sql) · [CSV](../reports/datasets/commercial_performance/monthly_contract_starts.csv)

<a id="d21"></a>

### Proporção histórica de contratos cancelados

Qual percentual do total de contratos registrados possui status cancelado? Apresente também a quantidade absoluta.

O percentual descreve o estoque histórico de contratos. Medir churn exigiria uma janela de saída e uma base elegível no início dessa janela.

[SQL](../sql/analysis/commercial_performance/cancelled_contract_share.sql) · [CSV](../reports/datasets/commercial_performance/cancelled_contract_share.csv)

<a id="d26"></a>

### Diagnóstico comercial

Como evoluem as contratações e em quais períodos há crescimento ou queda? O escopo inclui um gráfico temporal e três observações sustentadas pelos dados.

Fontes complementares são a [série de contratações](#d20) e o cadastro no PostgreSQL. Declare a janela do gráfico, confira as competências e sustente as três observações com valores. A comparação de totais mensais de cadastro e contratação deixa em aberto quais clientes contrataram.

[Notebook](../notebooks/commercial_performance.ipynb)

## Revenue Analytics

Evolução, composição e concentração dos valores recebidos. A estimativa de receita mensal contratada está em [Operational Economics](#d18).

<a id="d13"></a>

### Receita mensal recebida

Quanto dinheiro a empresa efetivamente recebeu em cada mês? Considere a data do pagamento, não a data do vencimento.

[SQL](../sql/analysis/revenue_analytics/monthly_cash_receipts.sql) · [CSV](../reports/datasets/revenue_analytics/monthly_cash_receipts.csv)

<a id="d15"></a>

### Maiores clientes por receita

Quais são os dez clientes que mais contribuíram para a receita efetivamente recebida pela Nexus Cloud?

[SQL](../sql/analysis/revenue_analytics/top_customers_by_cash_receipts.sql) · [Participação na receita](../reports/datasets/revenue_analytics/top_customer_revenue_shares.csv) · [Receita e participação](../reports/datasets/revenue_analytics/top_customer_revenue_amounts_and_shares.csv)

<a id="d16"></a>

### Receita por categoria

Qual categoria de serviços gerou a maior receita recebida durante o histórico disponível?

[SQL](../sql/analysis/revenue_analytics/cash_receipts_by_service_category.sql) · [CSV](../reports/datasets/revenue_analytics/cash_receipts_by_service_category.csv)

<a id="d19"></a>

### Concentração de receita

Qual percentual de toda a receita recebida foi gerado individualmente pelos cinco maiores clientes?

[SQL](../sql/analysis/revenue_analytics/top_five_customer_revenue_concentration.sql) · [Participação conjunta](../reports/datasets/revenue_analytics/top_five_customer_revenue_concentration.csv) · [Participação individual](../reports/datasets/revenue_analytics/top_five_customer_revenue_shares.csv)

<a id="d22"></a>

### Crescimento da receita

Como evoluiu a receita efetivamente recebida ao longo dos meses? Calcule a variação percentual de cada mês em relação ao anterior.

A variação usa a observação anterior. Confira a continuidade do calendário antes de interpretá-la como variação de um mês civil para o outro.

[SQL](../sql/analysis/revenue_analytics/monthly_cash_receipts_change.sql) · [CSV](../reports/datasets/revenue_analytics/monthly_cash_receipts_change.csv)

<a id="d23"></a>

### Desempenho por setor

Quais setores econômicos dos clientes geraram mais receita para a Nexus Cloud?

[SQL](../sql/analysis/revenue_analytics/cash_receipts_by_customer_sector.sql) · [CSV](../reports/datasets/revenue_analytics/cash_receipts_by_customer_sector.csv)

<a id="d25"></a>

### Clientes acima da média

Quais clientes geraram uma receita total superior à média de receita por cliente, considerando todos os clientes cadastrados, inclusive aqueles sem pagamentos?

[SQL](../sql/analysis/revenue_analytics/customers_with_above_average_cash_receipts.sql) · [CSV](../reports/datasets/revenue_analytics/customers_with_above_average_cash_receipts.csv)

<a id="d27"></a>

### Composição da receita ao longo do tempo

Como a receita recebida se distribui por mês e categoria? A análise deve identificar as categorias mais relevantes e as mudanças na composição da receita.

As agregações [mensal](#d13) e [por categoria](#d16) são referências para conciliar a extração por mês e categoria. Verifique a participação de cada categoria no total do mesmo mês para interpretar mudanças no mix.

[Notebook](../notebooks/revenue_analysis.ipynb)

## Financial Risk

Saldo em atraso, exposição por cliente e comportamento de pagamento. Concentração de recebimentos é acompanhada em [Revenue Analytics](#d19).

<a id="d14"></a>

### Saldo atrasado por cliente

Quais clientes possuem cobranças registradas como atrasadas? Apresente a quantidade de cobranças e o valor total em aberto por cliente.

[SQL](../sql/analysis/financial_risk/overdue_receivables_by_customer.sql) · [CSV](../reports/datasets/financial_risk/overdue_receivables_by_customer.csv)

<a id="d17"></a>

### Taxa de inadimplência

Qual percentual do valor total das cobranças registradas corresponde às cobranças atualmente classificadas como atrasadas?

[SQL](../sql/analysis/financial_risk/overdue_share_by_billed_amount.sql) · [CSV](../reports/datasets/financial_risk/overdue_share_by_billed_amount.csv)

<a id="d24"></a>

### Atraso nos pagamentos

Entre as cobranças que foram pagas depois do vencimento, qual foi a quantidade de dias de atraso de cada pagamento? Qual é a média de dias de atraso?

[SQL](../sql/analysis/financial_risk/late_payment_behavior.sql) · [Contagem](../reports/datasets/financial_risk/late_payment_count.csv) · [Detalhamento](../reports/datasets/financial_risk/late_payment_detail.csv) · [Média](../reports/datasets/financial_risk/mean_late_payment_days.csv)

<a id="d29"></a>

### Concentração do saldo atrasado

Em quais clientes se concentram as cobranças atrasadas? A análise deve mostrar a distribuição dos valores em aberto e possíveis prioridades de acompanhamento.

O [saldo por cliente](#d14) é a referência para conciliar contagens e valores. Declare a data de referência e a cobertura do recorte dos maiores saldos ao interpretar a concentração.

[Notebook](../notebooks/financial_risk.ipynb)

## Operational Economics

Capacidade disponível, custo dos serviços e contribuição mensal estimada. Preços de catálogo são tratados em [Commercial Performance](#d05).

<a id="d04"></a>

### Infraestrutura disponível

Quantos servidores estão ativos e qual é a capacidade total de armazenamento deles?

[SQL](../sql/analysis/operational_economics/active_server_capacity.sql) · [CSV](../reports/datasets/operational_economics/active_server_capacity.csv)

<a id="d18"></a>

### Receita mensal contratada e custo estimado

Qual é a receita mensal contratada pelos contratos administrativamente ativos e qual seria o custo mensal estimado de fornecimento desses serviços? Calcule também a diferença entre os valores.

Use a segunda consulta para o indicador da carteira ativa. O primeiro resultado preserva uma exploração histórica por cobrança que pode repetir custos e fica fora do sumário executivo.

[SQL](../sql/analysis/operational_economics/monthly_contracted_revenue_and_estimated_cost.sql) · [CSV exploratório de 2026](../reports/datasets/operational_economics/contract_cost_exploration_2026.csv) · [Estimativa da carteira ativa](../reports/datasets/operational_economics/monthly_contracted_revenue_and_estimated_cost.csv)

## Síntese executiva

Requisitos de apresentação dos indicadores ao público gestor.

<a id="d30"></a>

### Dashboard executivo

O painel deve reunir indicadores de clientes, contratos, receita recebida, cobranças atrasadas, evolução mensal, serviços mais contratados e receita por categoria. O escopo inclui uma breve apresentação dos resultados mais relevantes.

Entrega planejada. A [especificação do painel](dashboard_specification.md) detalha indicadores, filtros, gráficos e critérios de aceite.

[Página inicial](../dashboards/app.py)
