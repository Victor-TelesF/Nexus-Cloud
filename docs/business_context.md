# Contexto de negócio

A Nexus Cloud é uma provedora fictícia de infraestrutura em nuvem B2B. Seu catálogo reúne hospedagem de aplicações, bancos de dados gerenciados, armazenamento e capacidade de computação. O estudo usa dados sintéticos para acompanhar o ciclo entre cadastro, contratação, cobrança e recebimento e para estimar a contribuição mensal da carteira.

## Ciclo comercial e contratação

Uma empresa cadastra-se com setor, cidade e UF. O cadastro pode existir sem contratação. Cada contrato liga uma empresa a um serviço, registra início e situação administrativa e pode ter data de fim. Uma empresa pode contratar o mesmo serviço mais de uma vez. A disponibilidade de uma oferta no catálogo e o status de um contrato são atributos separados.

A carteira administrativamente ativa é definida pelo status `ativo`. Para medir vigência em uma data, declare a data de referência e confira também as datas de início e fim. A vigência inclui a data final quando informada e admite fim em aberto. O cadastro de um cliente e sua presença na carteira ativa são eventos distintos. A proporção de contratos cancelados sobre todo o histórico descreve o estoque registrado. Churn exigiria medir perdas em uma janela sobre uma população elegível no início dela.

## Cobrança e recebimento

Os contratos podem gerar cobranças mensais. Cada cobrança tem vencimento, valor e situação. Uma cobrança paga em março com vencimento em fevereiro entra no caixa de março. Cobranças `pendente` ou `atrasado` continuam em aberto. Pagamentos já efetuados após o vencimento compõem o histórico de atraso, enquanto o saldo atrasado inclui apenas registros no estado `atrasado` da base analisada.

A taxa de inadimplência deste estudo divide o valor das cobranças classificadas como atrasadas pelo valor de todas as cobranças registradas. Uma taxa por cliente ou por quantidade de cobranças responde a outra pergunta. A base preserva o estado atual e a data efetiva de pagamento, com cobertura limitada para reconstruir saldos vencidos em datas passadas.

## Operação e custos

O catálogo registra preços e custos mensais atuais por serviço. A receita mensal contratada e a contribuição estimada usam esses valores para cada contrato administrativamente ativo. O valor de uma cobrança pode divergir do preço atual do catálogo. A diferença estimada entre preço e custo por contrato representa uma contribuição mensal em reais. A apuração do lucro operacional exigiria despesas, custos realizados e critérios de alocação adicionais.

O cadastro de infraestrutura contém região, capacidade nominal, custo mensal e status por servidor. Seu uso aqui se restringe à capacidade disponível segundo o status cadastrado. O modelo mantém servidores independentes de contratos e serviços, o que impede atribuir utilização física ou custo de infraestrutura a cada cliente.

As regras aplicam-se à [estrutura relacional](data_model.md) e às [definições de indicadores](analytical_methodology.md#definições-dos-indicadores). As distribuições da base são determinadas pelo [gerador sintético](../seeds/seed.py).
