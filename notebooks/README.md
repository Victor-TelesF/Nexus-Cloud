# Investigações em Jupyter

Os notebooks exploram os dados sintéticos com pandas e Matplotlib. Cada investigação conecta sua pergunta de negócio às fontes, às células disponíveis e aos pontos que aguardam validação.

| Investigação | Conteúdo e estado |
| --- | --- |
| [Exploração inicial](exploratory_data_analysis.ipynb) | Leitura das tabelas comerciais e financeiras e inspeção de tipos. |
| [Diagnóstico de contratações](commercial_performance.ipynb) | Séries de contratos e cadastros, consultas exploratórias e três observações. Em desenvolvimento. A atribuição do aumento a clientes já cadastrados permanece como hipótese. |
| [Receita por mês e categoria](revenue_analysis.ipynb) | Participação acumulada, séries mensais e exploração de contratos pagantes, com saídas salvas. Em desenvolvimento. A conciliação mês × categoria e a interpretação do mix estão pendentes. |
| [Segmentação da carteira](customer_segmentation.ipynb) | Escopo de comparação por estado e setor. Extração, análise e visualizações planejadas. |
| [Concentração do saldo atrasado](financial_risk.ipynb) | Escopo de análise de risco por cliente. Extração, análise e visualizações planejadas. |

Abra a raiz do repositório no VS Code e selecione o kernel de `.venv`. O diretório de execução no workspace é a raiz. Os CSVs carregados pelas células estão em `reports/datasets/`. Os notebooks comercial, de receita e de exploração usam `dashboards.database`, cuja importação requer configuração de conexão. As células de leitura SQL exigem PostgreSQL disponível. Saídas salvas correspondem a execuções anteriores. [Ambiente](../docs/environment_setup.md#ambiente-python-e-notebooks) · [Catálogo](../docs/business_questions.md) · [Registro de entregas](../docs/development/delivery_status.md)
