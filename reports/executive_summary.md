# Relatório executivo

## Contexto e objetivo

A Nexus Cloud é uma empresa fictícia de infraestrutura em nuvem B2B. O estudo combina cadastro, contratações e cobranças para responder quanto a carteira movimentou, quanto entrou no caixa, quanto está em atraso e qual contribuição mensal o catálogo sugere. Os resultados descrevem a base sintética disponível. [Contexto de negócio](../docs/business_context.md)

## Escopo e qualidade da evidência

A carga reconstruída reúne 1.000 clientes, 5.000 contratos, 30.000 cobranças, 20 serviços e 30 servidores. A data-base da reconstrução é 28/10/2026. Contratações e recebimentos foram observados de novembro de 2023 a outubro de 2026. Cadastros começam em outubro de 2023 e há vencimentos até novembro de 2026. Os CSVs preservam os resultados exportados e carecem de data e versão da extração. A última competência das séries pode estar incompleta. [Parâmetros do gerador](../seeds/README.md) · [Verificação de quantidades, datas e totais](../docs/analytical_methodology.md#validação-e-reconciliação)

## Indicadores consolidados

| Indicador | Valor | Recorte e fonte |
| --- | --- | --- |
| Receita recebida | **R$ 6.858.603,06** | Cobranças quitadas pela data de pagamento de nov/2023 a out/2026. [Mensal](datasets/revenue_analytics/monthly_cash_receipts.csv) · [Categoria](datasets/revenue_analytics/cash_receipts_by_service_category.csv) · [Setor](datasets/revenue_analytics/cash_receipts_by_customer_sector.csv) |
| Contratos administrativamente ativos | **3.738** | Carteira no estado exportado, um registro por contrato. [Carteira](datasets/commercial_performance/active_contract_portfolio.csv) |
| Receita mensal contratada estimada | **R$ 1.065.381,00/mês** | Soma do preço atual por contrato administrativamente ativo. [SQL e exportação](../docs/business_questions.md#d18) |
| Custo e contribuição estimados | **R$ 567.879,11/mês** de custo e **R$ 497.501,89/mês** de contribuição | Custo atual dos serviços da mesma carteira e diferença entre preço e custo. [Estimativa mensal](datasets/operational_economics/monthly_contracted_revenue_and_estimated_cost.csv) |
| Saldo atrasado | **R$ 1.308.648,71** em **4.740 cobranças de 660 clientes** | Cobranças classificadas como atrasadas no estado exportado. [Saldo por cliente](datasets/financial_risk/overdue_receivables_by_customer.csv) |
| Inadimplência por valor | **15,37%** | Saldo atrasado sobre **R$ 8.515.680,85** em cobranças registradas, inclusive pagas e pendentes. [Taxa por valor](datasets/financial_risk/overdue_share_by_billed_amount.csv) |
| Concentração da receita recebida | **5,67%** | Os cinco maiores pagadores somam **R$ 389.025,98** no mesmo histórico do caixa. [Concentração](datasets/revenue_analytics/top_five_customer_revenue_concentration.csv) |
| Atraso de cobranças quitadas | **26,67 dias**, em média | **7.107 cobranças** pagas após o vencimento, no histórico da exportação. [SQL e exportações](../docs/business_questions.md#d24) |
| Contratos cancelados | **816 de 5.000 (16,32%)** | Proporção do histórico de contratos no status cancelado. [Cancelamentos](datasets/commercial_performance/cancelled_contract_share.csv) |
| Capacidade nominal ativa | **95,74 TB em 27 servidores** | Soma da capacidade cadastrada dos servidores ativos, em TB decimais. [Infraestrutura](datasets/operational_economics/active_server_capacity.csv) |

A receita conciliou ao centavo por mês, categoria e setor. A soma dos saldos por cliente coincidiu com o total atrasado. A soma dos preços mensais da carteira ativa coincidiu com a estimativa pelo catálogo. A conferência refez os agregados publicados em memória sobre a carga reconstruída. [Método e resultados da conferência](../docs/analytical_methodology.md#validação-e-reconciliação)

## Descobertas e implicações

| Observação | Implicação no cenário estudado |
| --- | --- |
| Banco de dados gerou R$ 3.196.190,92, ou 46,60% da receita recebida. Os cinco maiores clientes juntos responderam por 5,67% do caixa. | Há evidência de concentração na categoria líder e de participação limitada dos cinco maiores pagadores no caixa total. A distribuição do saldo atrasado exige sua própria medição. [Categoria](datasets/revenue_analytics/cash_receipts_by_service_category.csv) · [Concentração](datasets/revenue_analytics/top_five_customer_revenue_concentration.csv) |
| As contratações passaram de 56 em jun/2025 a 134 em dez/2025, caíram para 131 em jan/2026 e chegaram a 600 em out/2026. Entre jan e out/2026 os cadastros passaram de 25 para 3, comparando os extremos do período. | As séries dão evidência descritiva da alta das contratações em 2026. A identificação dos clientes que mais contribuíram para a alta continua em aberto. [Contratações](datasets/commercial_performance/monthly_contract_starts.csv) · [Cadastros e observações](../notebooks/commercial_performance.ipynb) |
| São Paulo reúne 297 dos 1.000 clientes. Em toda a base, 184 clientes jamais contrataram e 20 já contrataram e hoje carecem de vínculo administrativamente ativo. | O cadastro permite comparar concentração regional e separar o público elegível para investigação de aquisição do público de reativação. A receita associada a perfis regionais e setoriais ainda requer análise conjunta. [Geografia](../docs/business_questions.md#d01) · [Sem histórico](../docs/business_questions.md#d07) · [Com histórico](../docs/business_questions.md#d12) |
| O saldo atrasado corresponde a 15,37% do valor total das cobranças. As cobranças quitadas depois do prazo levaram em média 26,67 dias além do vencimento. | Os indicadores medem, respectivamente, valores em aberto e comportamento das cobranças já regularizadas. O prazo médio observado ficou condicionado ao grupo que efetivamente pagou em atraso. [Saldo e taxa](../docs/business_questions.md#d17) · [Pagamentos tardios](../docs/business_questions.md#d24) |

## Recomendações condicionadas à evidência

- **Receita.** A participação acumulada de Banco de dados justifica acompanhar seu peso mensal. Antes de propor mudanças de portfólio, concilie a extração mês × categoria com o caixa mensal e verifique se a participação se mantém em períodos comparáveis. [Análise de receita](../notebooks/revenue_analysis.ipynb)
- **Comercial.** Avalie aquisição e reativação como públicos distintos a partir do histórico contratual. Para decidir se a alta de contratos indica expansão da carteira existente, identifique a contribuição dos grupos de clientes em cada mês com a população do indicador principal. [Diagnóstico comercial](../notebooks/commercial_performance.ipynb)
- **Financeiro.** Use a carteira de atrasos como ponto de partida para ordenar casos por saldo e vencimento se a concentração e a cobertura do recorte forem reconciliadas. Os cinco maiores pagadores do histórico servem a uma decisão de caixa diferente. [Saldo em atraso por cliente](../docs/business_questions.md#d14) · [Investigação de concentração do risco](../docs/business_questions.md#d29)
- **Operação.** Use a diferença mensal entre preços e custos de catálogo para comparar cenários de carteira sob a mesma regra. Uma decisão de rentabilidade por serviço exigiria despesas reais, preço negociado e alocação de infraestrutura. [Estimativa de contribuição](../docs/business_questions.md#d18) · [Limites de modelagem](../docs/data_model.md#limites-estruturais)

## Limitações e investigações abertas

- As distribuições vêm do gerador sintético. A data-base reproduz a carga, enquanto datas de exportação e fechamento das competências permanecem desconhecidas.
- Os status descrevem o estado registrado. Um indicador de churn, um histórico de saldos em atraso e a medição de lucro operacional exigem dados adicionais. A exploração de custos por cobrança de 2026 preserva um rascunho com granularidade distinta da estimativa mensal. [Metodologia e divergências](../docs/analytical_methodology.md#divergências-e-cobertura)
- Diagnóstico comercial e análise de receita estão em desenvolvimento. A segmentação por estado e setor e a priorização do risco por concentração de saldo continuam planejadas. O Streamlit tem página inicial e requisitos documentados para as visualizações executivas. [Notebooks](../notebooks/README.md) · [Painel](../docs/dashboard_specification.md)
- A exportação de cadastros recentes diverge da ordenação atual e do recorte histórico conferido. A comparação nesta revisão usou a carga reproduzida em memória. [Consulta e CSV](../docs/business_questions.md#d03)
