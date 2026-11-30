# Metodologia analítica

## Extração e tratamento

O gerador Python produz clientes, catálogo, contratos, cobranças e servidores a partir de uma semente, um identificador de carga e uma data-base. As revisões do gerador e do modelo também afetam a reprodução. A carga ocorre no PostgreSQL em transação, com validações de tipos, chaves, cronologia e reconciliação dos registros persistidos. [Gerador e manifesto](../seeds/README.md)

As consultas em `sql/analysis/` selecionam a população, agregam no grão da pergunta e produzem resultados tabulares. As exportações disponíveis foram preservadas em `reports/datasets/`. O [catálogo](business_questions.md) liga cada pergunta ao SQL e aos CSVs correspondentes. Alguns notebooks usam esses arquivos e também leem o PostgreSQL via SQLAlchemy e psycopg. As séries em pandas convertem ano e mês em datas ordenadas para visualização. Para confrontar duas fontes, confira se carga, recorte e população coincidem. [Notebooks](../notebooks/README.md)

## Definições dos indicadores

| Indicador | Objetivo | Definição | Cálculo | Granularidade | Período | Fonte | Limitações |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Clientes cadastrados | Medir tamanho e distribuição da carteira. | Empresas com registro no cadastro, incluindo empresas sem contratos. | Contagem de clientes pela PK. | Cliente, agregável por UF. | Cadastro disponível na extração. | [Distribuição geográfica](business_questions.md#d01) | UF é atributo cadastral. |
| Contratações mensais | Acompanhar a entrada de contratos. | Contratos iniciados no mês, incluindo todos os status atuais. | Contagem de contratos por ano e mês de início. | Mês de início. | Meses observados no histórico. | [Série de contratações](business_questions.md#d20) | A última competência pode estar aberta. |
| Contratos cancelados | Medir a presença de cancelamentos na carteira histórica. | Participação histórica do status `cancelado`. | Contratos cancelados ÷ todos os contratos registrados × 100. | Contrato, consolidado no histórico. | Estado observado dos contratos registrados. | [Cancelamentos](business_questions.md#d21) | Churn exigiria uma janela e uma população elegível no início. |
| Receita recebida | Medir entrada de caixa. | Valor das cobranças pagas, associado à data de pagamento. | Soma de `valor` para `pago` com data de pagamento. | Cobrança, agregável por mês, categoria ou setor. | Data efetiva de pagamento no recorte. | [Mensal](business_questions.md#d13) · [Categoria](business_questions.md#d16) · [Setor](business_questions.md#d23) | A categoria e o setor são os atributos do cadastro consultado. |
| Concentração dos recebimentos | Medir dependência dos principais pagadores. | Participação dos cinco maiores clientes, juntos ou individualmente. | Soma recebida do grupo ou cliente ÷ soma recebida de toda a população × 100. | Cliente e grupo dos cinco maiores. | Mesmo histórico no numerador e denominador. | [Concentração por cliente](business_questions.md#d19) | A exposição em atraso exige outro ranking e denominador. |
| Saldo atrasado | Medir a exposição nas cobranças classificadas em atraso. | Valores em aberto com status `atrasado`. | Soma de `valor` no status, somável entre clientes. | Cobrança, agregada por cliente ou no total. | Estado da base na extração. | [Saldo por cliente](business_questions.md#d14) · [Total atrasado](business_questions.md#d17) | O status atual tem cobertura insuficiente para reconstruir a exposição passada. |
| Inadimplência por valor | Dimensionar o saldo atrasado em relação ao total cobrado. | Fração do valor total registrado classificada como atrasada. | Saldo atrasado ÷ soma do valor de todas as cobranças registradas × 100. | Cobrança, consolidada no total. | Mesma extração no numerador e denominador. | [Inadimplência por valor](business_questions.md#d17) | O denominador inclui cobranças pagas e pendentes, inclusive vencimentos futuros na carga. |
| Atraso de cobranças quitadas | Medir o atraso efetivo de quem pagou depois do prazo. | Dias corridos entre vencimento e pagamento nas cobranças quitadas com atraso. | Data de pagamento menos vencimento, com média sobre as cobranças elegíveis. | Cobrança quitada após vencimento. | Pagamentos elegíveis no histórico da exportação. | [Comportamento de pagamento](business_questions.md#d24) | Exclui cobranças abertas e pagamentos no prazo. |
| Receita mensal contratada, custo e contribuição estimados | Dimensionar a carteira administrativamente ativa. | Mensalidade e custo estimados pelos valores vigentes no catálogo e diferença entre os dois. | Soma do preço e do custo atuais uma vez por contrato ativo. Contribuição = preço total menos custo total. | Contrato, agregado em reais por mês. | Carteira e catálogo observados na extração. | [Estimativa mensal da carteira](business_questions.md#d18) | Sem preços negociados, custos realizados ou rateio de infraestrutura. |
| Capacidade nominal ativa | Dimensionar armazenamento cadastrado como disponível. | Soma das capacidades dos servidores com status `ativo`. | Soma de GB dividida por 1.000 para TB decimais. | Servidor, agregado na infraestrutura. | Cadastro na extração. | [Capacidade](business_questions.md#d04) | Descreve capacidade nominal, com utilização fora do modelo. |

## Validação e reconciliação

- Confira população, granularidade, chaves e cardinalidades antes de agregar. Identifique nulos, duplicatas, limites de rankings e denominadores vazios.
- Compare totais independentes na mesma população. A receita por mês, categoria e setor deve conciliar ao centavo. O saldo por cliente deve conciliar com o saldo total. A soma das mensalidades dos contratos ativos deve conciliar com a estimativa do catálogo. Use decimais para conferir valores e arredonde na apresentação.
- Em uma série temporal, verifique lacunas, mudanças de ano e fechamento do mês. A variação mensal implementada usa a linha observada anterior. Um relatório com `CURRENT_DATE` exige registrar a data da sessão.
- Vincule, em cada análise visual, resultado, eixos, unidades e período à fonte. Saída salva registra uma execução anterior. Compare o visual com valores da mesma carga e registre a inspeção e os limites. [Rubrica de revisão](development/review_criteria.md)

Na refatoração de 30/11/2026, os indicadores do [sumário do README](../README.md) foram reconciliados com os CSVs e recalculados em memória a partir do gerador, com semente `42`, identificador `nexus-cloud-v1`, data-base `2026-10-28` e versão 2. O hash do plano gerado coincidiu com o manifesto local. Esse controle cobre a reconstrução da carga e os valores comparados. Os CSVs carecem de metadados de extração e a sessão PostgreSQL estava indisponível nesta rodada.

## Divergências e cobertura

- **Cadastros recentes.** O CSV tem 11 linhas em ordem decrescente de cadastro. O SQL atual ordena as datas de forma crescente e usa uma janela relativa de 90 dias. No recorte de 01/11/2026, a revisão histórica registrou 13 clientes, quantidade também reproduzida em memória a partir da carga regenerada. A data e a versão da extração do CSV são desconhecidas. A entrega aguarda reconciliação com a referência registrada. [Consulta e CSV](business_questions.md#d03)
- **Exploração de custos de 2026.** A primeira consulta do estudo de custos seleciona contratos administrativamente ativos e consolida valores por ano e mês de pagamento. O custo de catálogo entra uma vez por cobrança selecionada e pode se repetir para o mesmo contrato. A segunda consulta é a fonte da estimativa mensal publicada. [Consultas e exportações](business_questions.md#d18)
- **Comercial.** Há três observações no notebook. A atribuição do aumento das contratações a clientes já cadastrados permanece uma hipótese. As consultas exploratórias excluem cancelados, embora a série principal conte todos os status. [Notebook comercial](../notebooks/commercial_performance.ipynb)
- **Receita.** Os CSVs se conciliam por mês e por categoria separadamente. A extração conjunta no notebook exige validação na mesma carga e a interpretação da mudança de participação ao longo do período. [Notebook de receita](../notebooks/revenue_analysis.ipynb)

## Reprodutibilidade e interpretação

Registre a revisão do código, identificador e parâmetros da carga, data e fuso da consulta, filtros, granularidade e arquivo de saída. A [configuração do ambiente](environment_setup.md) documenta o banco, o kernel e a execução local. Em revisões com banco disponível, inspecione o SQL, use sessão somente leitura e registre o que foi executado.

Interprete os resultados como observações de um cenário sintético. Hipóteses sobre a causa de uma tendência exigem testes específicos no grão adequado. A escolha de uma ação comercial ou financeira depende da evidência e da população à qual ela se aplica.
