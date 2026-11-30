# Modelo relacional

![Entidades e relacionamentos do schema nexus](assets/data-model.svg)

| Entidade | Granularidade | Relações |
| --- | --- | --- |
| `nexus.clientes` | Empresa cadastrada | Um cliente pode ter zero ou mais contratos. |
| `nexus.servico` | Oferta do catálogo | Um serviço pode aparecer em zero ou mais contratos. |
| `nexus.contratos` | Contratação de um serviço | Cada contrato exige um cliente e um serviço existentes. Pode originar zero ou mais cobranças. |
| `nexus.pagamentos` | Cobrança de um contrato por vencimento | Cada cobrança tem um contrato e o par contrato/vencimento é único. |
| `nexus.servidores` | Servidor cadastrado | Entidade independente. |

A integridade referencial é aplicada pelas três chaves estrangeiras. As PKs identificam registros mesmo quando nomes coincidem. O modelo admite múltiplas contratações entre o mesmo cliente e serviço. As datas e os estados usam as restrições descritas no [dicionário](data_dictionary.md). O gerador aplica também validações entre registros, como início do contrato a partir do cadastro do cliente e coerência do vencimento com o término da contratação. [DDL do modelo](../sql/models/model.sql) · [Gerador](../seeds/seed.py)

## Cuidados ao agregar

- A cadeia cliente → contrato → cobrança pode produzir várias linhas por contrato e cliente. Apure a receita recebida pela cobrança e a mensalidade estimada pelo contrato. Somar preço ou custo de catálogo após a junção com várias cobranças multiplica a estimativa.
- Conte empresas pela chave do cliente. Para uma população que inclui empresas sem contratos ou recebimentos, preserve esses registros na extração. Agrupar somente pelo nome pode misturar empresas homônimas.
- Agrupe datas no grão que responde à pergunta. A data de início mede contratação, o vencimento organiza as obrigações e a data de pagamento organiza o caixa.

## Limites estruturais

O catálogo guarda o preço e o custo atuais. O contrato carece de um campo próprio para o preço negociado e de um histórico de alterações de estado. A cobrança registra um valor e uma data de pagamento, com granularidade insuficiente para analisar parcelamento, abatimentos ou um histórico completo de saldos em atraso. Os servidores registram capacidade nominal e custo cadastrado, sem observações de utilização, associação a serviços ou dados para ratear custos. Os indicadores documentados exercitam apenas o que esse modelo sustenta. [Contexto de negócio](business_context.md) · [Metodologia](analytical_methodology.md)
