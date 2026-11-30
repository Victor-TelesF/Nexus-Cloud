# Configuração do ambiente

Execute os comandos a partir da raiz do repositório. Para o banco e a carga inicial, use Docker com Docker Compose e suporte a `docker compose wait`. Para os notebooks, testes e Streamlit, use Python 3.13 ou superior e uv.

## PostgreSQL e carga inicial

Em uma configuração nova, copie [`.env.example`](../.env.example) e substitua a senha de exemplo antes de iniciar os serviços.

```bash
cp .env.example .env
docker compose up -d --build
docker compose wait seed
docker compose logs seed
```

No host, conecte em `127.0.0.1:5500` por padrão. A porta publicada usa `POSTGRES_PORT`. Entre serviços Docker, o endereço é `db:5432`. Use os valores de usuário, senha e nome do banco configurados em `.env`.

O Compose mantém os volumes `postgres_data` e `seed_state`. O serviço `seed` aguarda o banco ficar saudável, inicializa o modelo quando necessário e ignora a inserção se alguma tabela já contiver registros. Para reconstruir uma data-base específica, consulte o comando parametrizado e os requisitos de banco vazio. [Geração, manifesto e persistência](../seeds/README.md)

## Ambiente Python e notebooks

```bash
uv sync --locked
```

Abra a pasta inteira no VS Code para aplicar as [configurações do workspace](../.vscode/settings.json). As [extensões recomendadas](../.vscode/extensions.json) cobrem Python, Pylance, Jupyter e PostgreSQL. A tarefa **Nexus: sincronizar ambiente Python** executa o comando acima. Em **Python: Select Interpreter** e no seletor **Select Kernel** dos notebooks, escolha o ambiente `.venv`.

O workspace configura a raiz do repositório como diretório de execução com `jupyter.notebookFileRoot`. Em outro frontend Jupyter, configure o kernel para iniciar na raiz e confira com `Path.cwd()`. Os imports do pacote local `dashboards` e os caminhos como `reports/datasets/` são resolvidos a partir daí. [Fontes e execução dos notebooks](../notebooks/README.md)

As células que acessam o banco usam `dashboards.database`. O módulo lê `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_DB` e `POSTGRES_PASSWORD` por meio de Pydantic Settings, a partir de `.env` na raiz ou do ambiente do processo. O host padrão é `127.0.0.1` e pode ser ajustado com `DB_HOST`. O gerador usa configuração própria e também aceita `DATABASE_URL`. Mantenha as credenciais em `.env` ou no ambiente local. [Configuração Python](../dashboards/config.py) · [Conexão](../dashboards/database.py)

## Executar SQL e exportar resultados

Abra a consulta pelo [catálogo](business_questions.md) em um cliente PostgreSQL conectado ao banco local. Confira a granularidade, o recorte e os filtros. Em arquivos com vários comandos, selecione a consulta correspondente à exportação. No estudo de custos, a segunda consulta produz a estimativa mensal da carteira. No estudo dos cinco maiores clientes, a primeira calcula a participação conjunta e a segunda, a individual.

Salve uma nova exportação pelo cliente usado para executar o SQL. Registre versão da consulta, parâmetros da carga, data, fuso e recorte antes de comparar com os CSVs versionados. As cópias em `reports/datasets/` são referências analíticas. A exportação é manual. [Metodologia](analytical_methodology.md)

## Abrir a página inicial do Streamlit

```bash
uv run --locked python -m streamlit run dashboards/app.py
```

A tarefa **Nexus: iniciar Streamlit** usa esse comando da raiz. Abra `http://127.0.0.1:8501` e encerre o processo com `Ctrl+C`. A página atual exibe o título. O teste de abertura cobre a estrutura da página. Indicadores, gráficos, filtros e conexão do painel estão planejados. [Configuração do Streamlit](../.streamlit/config.toml) · [Especificação](dashboard_specification.md)

## Executar os testes

```bash
uv run --locked python -m unittest discover -s tests
```

Os testes cobrem o módulo de gráficos e a configuração da conexão do gerador. Os testes de integração da carga são opcionais e requerem `NEXUS_SEED_TEST_DSN` com um servidor descartável, onde a suíte cria e remove bancos temporários. [Testes de gráficos](../tests/test_charts.py) · [Testes da carga](../tests/test_seed.py)
