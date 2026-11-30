# Dicionário de dados

As tabelas pertencem ao schema `nexus`. Cada `id` é uma chave primária `BIGINT GENERATED ALWAYS AS IDENTITY`. Todos os campos são obrigatórios, com exceção de `contratos.data_fim` e `pagamentos.data_pagamento`. O tipo monetário `NUMERIC(10,2)` armazena valores em reais com centavos. O [modelo SQL](../sql/models/model.sql) define as restrições do banco.

## Clientes

Uma linha por empresa cadastrada.

| Campo | Tipo | Significado e restrições |
| --- | --- | --- |
| `id` | `BIGINT` | Identificador da empresa, PK. |
| `nome_empresa` | `VARCHAR(100)` | Nome de exibição. A identidade vem da PK. |
| `setor` | `VARCHAR(50)` | Setor econômico. O gerador usa Tecnologia, Comércio, Saúde, Educação, Finanças, Indústria, Logística e Serviços. |
| `cidade` | `VARCHAR(80)` | Município do cadastro. |
| `estado` | `VARCHAR(2)` | Sigla do estado. O banco exige dois caracteres. |
| `data_cadastro` | `DATE` | Data de entrada no cadastro, com padrão `CURRENT_DATE`. Deve ser igual ou anterior à data corrente. |

## Serviços

Uma linha por oferta do catálogo. O nome físico da tabela é `servico`.

| Campo | Tipo | Significado e restrições |
| --- | --- | --- |
| `id` | `BIGINT` | Identificador da oferta, PK. |
| `nome_servico` | `VARCHAR(250)` | Nome comercial da oferta. |
| `categoria` | `VARCHAR(50)` | O gerador utiliza Hospedagem, Banco de dados, Armazenamento e Computação. |
| `preco_mensal` | `NUMERIC(10,2)` | Preço mensal de catálogo, estritamente positivo. |
| `custo_mensal` | `NUMERIC(10,2)` | Custo mensal estimado por serviço, maior ou igual a zero. |
| `ativo` | `BOOLEAN` | Disponibilidade atual da oferta no catálogo. |

## Contratos

Uma linha por contratação de um serviço por um cliente.

| Campo | Tipo | Significado e restrições |
| --- | --- | --- |
| `id` | `BIGINT` | Identificador da contratação, PK. |
| `id_cliente` | `BIGINT` | FK para `clientes.id`. |
| `id_servico` | `BIGINT` | FK para `servico.id`. |
| `data_inicio` | `DATE` | Data de início da contratação. |
| `data_fim` | `DATE` | Término, igual ou posterior ao início quando preenchido. Nulo indica fim em aberto no modelo. |
| `status` | `VARCHAR(20)` | Estado administrativo. Valores válidos: `ativo`, `suspenso`, `cancelado`. |

## Cobranças

Uma linha por cobrança de um contrato. A tabela `pagamentos` inclui registros em aberto. O par `(id_contrato, data_vencimento)` é único.

| Campo | Tipo | Significado e restrições |
| --- | --- | --- |
| `id` | `BIGINT` | Identificador da cobrança, PK. |
| `id_contrato` | `BIGINT` | FK para `contratos.id`. |
| `data_vencimento` | `DATE` | Data prevista para o pagamento. |
| `data_pagamento` | `DATE` | Data efetiva, obrigatória para `pago` e nula para `pendente` ou `atrasado`. |
| `valor` | `NUMERIC(10,2)` | Valor da cobrança, estritamente positivo. |
| `status` | `VARCHAR(20)` | Estado financeiro. Valores válidos: `pago`, `pendente`, `atrasado`. |

## Servidores

Uma linha por servidor cadastrado.

| Campo | Tipo | Significado e restrições |
| --- | --- | --- |
| `id` | `BIGINT` | Identificador do servidor, PK. |
| `nome_servidor` | `VARCHAR(80)` | Nome do host. |
| `regiao` | `VARCHAR(50)` | Região da infraestrutura, com localidades brasileiras e internacionais no gerador. |
| `capacidade_gb` | `INTEGER` | Capacidade nominal em GB, estritamente positiva. |
| `custo_mensal` | `NUMERIC(10,2)` | Custo mensal cadastrado, maior ou igual a zero. |
| `status` | `VARCHAR(20)` | Situação operacional. Valores válidos: `ativo`, `inativo`, `manutencao`. |

Setor, categoria de serviço e região são textos sem catálogo de valores imposto no SQL. Regras adicionais de cronologia e de vocabulário são verificadas na [geração sintética](../seeds/seed.py).
