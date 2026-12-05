-- Novos clientes cadastrados por mês
--
-- Quantos clientes foram cadastrados em cada mês?

SELECT EXTRACT(YEAR FROM data_cadastro) AS ano,
EXTRACT(MONTH FROM data_cadastro) AS mes,
COUNT(id) AS quantidade_clientes
FROM nexus.clientes
GROUP BY ano, mes
ORDER BY ano, mes;
