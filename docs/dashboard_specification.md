# Especificação do dashboard

O [Streamlit](../dashboards/app.py) configura a página e mostra o título. As quatro áreas abaixo são requisitos planejados. Os módulos de configuração, conexão e gráficos podem ser usados na implementação. O [catálogo](business_questions.md#d30) registra a pergunta que orienta a entrega.

## Executive Overview

| Item | Especificação |
| --- | --- |
| Objetivo | Resumir escala da carteira, atividade contratual, caixa e exposição financeira. |
| Indicadores | Empresas cadastradas, contratos registrados e administrativamente ativos, receita recebida, saldo atrasado e inadimplência por valor. |
| Filtros previstos | Período de pagamento para caixa e data de referência para as carteiras. Identificar ao lado de cada indicador a data ou o filtro aplicável. |
| Fontes | [Cadastro](business_questions.md#d01), [carteira ativa](business_questions.md#d06), [total de contratos](business_questions.md#d21), [caixa](business_questions.md#d13), [atraso](business_questions.md#d17). |
| Visuais previstos | Cartões com unidade, população e referência temporal. Breve apresentação com os resultados e limitações. |
| Aceite | Conferir contagem distinta de clientes, consistência dos contratos por status e valores financeiros no mesmo recorte. Validar que um filtro de pagamento afeta apenas métricas com essa regra temporal. |

## Commercial Performance

| Item | Especificação |
| --- | --- |
| Objetivo | Acompanhar novas contratações, composição da carteira e adesão aos serviços. |
| Indicadores | Contratos iniciados por mês, ranking de serviços por contratos administrativamente ativos e proporção histórica de contratos cancelados. |
| Filtros previstos | Intervalo de início para a série, categoria de serviço ou serviço e população de contratos quando aplicável. Indicar o limite do ranking. |
| Fontes | [Carteira](business_questions.md#d06), [ranking](business_questions.md#d08), [contratações](business_questions.md#d20), [cancelamentos](business_questions.md#d21) e [diagnóstico comercial](business_questions.md#d26). |
| Visuais previstos | Série mensal de entradas, ranking horizontal e indicador da proporção cancelada. |
| Aceite | Conciliar a série com a contagem de contratos por data de início. Conferir lacunas, competências abertas e status do ranking. Apresentar cancelamentos com seu denominador histórico. |

## Revenue Analytics

| Item | Especificação |
| --- | --- |
| Objetivo | Identificar evolução de caixa, mix de serviços e dependência dos maiores pagadores. |
| Indicadores | Receita recebida por mês e categoria, variação mensal e participação dos cinco maiores clientes. |
| Filtros previstos | Intervalo de pagamento, categoria e setor. Declarar se a participação usa o total filtrado ou o total geral. |
| Fontes | [Série mensal](business_questions.md#d13), [categorias](business_questions.md#d16), [concentração](business_questions.md#d19), [variação](business_questions.md#d22), [setor](business_questions.md#d23) e [análise em notebook](business_questions.md#d27). |
| Visuais previstos | Série temporal de recebimentos, composição por categoria e ranking de concentração. |
| Aceite | Conciliar a série e o total por categoria no mesmo recorte e conferir o denominador da participação. Identificar primeiro mês, lacunas e períodos incompletos. |

## Financial Risk

| Item | Especificação |
| --- | --- |
| Objetivo | Dimensionar o saldo atrasado e identificar clientes para acompanhamento. |
| Indicadores | Valor e quantidade de cobranças atrasadas por cliente, inadimplência por valor e dias de atraso de pagamentos regularizados. |
| Filtros previstos | Cliente e intervalo de vencimento para exposição, com data de referência visível. Intervalo de pagamento para atraso realizado. A análise histórica de status depende de dados adicionais. |
| Fontes | [Saldo por cliente](business_questions.md#d14), [inadimplência](business_questions.md#d17), [pagamentos com atraso](business_questions.md#d24) e [investigação prevista de risco](business_questions.md#d29). |
| Visuais previstos | Ranking de saldos, participação no saldo atrasado e resumo do comportamento de pagamento. |
| Aceite | Conciliar quantidade e valor por cliente com o total. Conferir filtro e denominador no mesmo universo. Mostrar a cobertura do ranking, distinguir aberto de quitado e verificar o estado vazio. |

## Critérios de publicação

Exibir período, unidade, filtros e origem dos dados junto aos visuais. Validar o fluxo local de abertura, reconciliação, aplicação combinada de filtros e inspeção visual. A apresentação final deve associar cada observação a um valor e declarar as limitações da base sintética. [Ambiente](environment_setup.md) · [Metodologia](analytical_methodology.md) · [Rubrica](development/review_criteria.md)
