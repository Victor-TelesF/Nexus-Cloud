--Clientes recentes
--Quais empresas se cadastraram nos 90 dias anteriores à data-base do banco (nexus.data_base())?
--Apresente o nome, o setor, a cidade e a data de cadastro.

SELECT nome_empresa, setor, cidade, data_cadastro 
FROM nexus.clientes
WHERE data_cadastro >=  nexus.data_base() - INTERVAL '90 days'
ORDER BY data_cadastro, id DESC;