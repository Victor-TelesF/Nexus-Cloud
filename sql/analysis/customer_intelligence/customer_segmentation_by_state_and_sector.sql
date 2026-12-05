-- Segmentação da carteira por estado e setor
--
-- Quantos clientes com contrato e quanta receita recebida há em cada combinação de setor e estado?
-- Considere apenas clientes com ao menos um contrato e cobranças pagas.

SELECT cliente.setor, cliente.estado,
       COUNT(DISTINCT cliente.id) AS quantidade_clientes,
       SUM(CASE WHEN pagamento.status = 'pago' THEN pagamento.valor ELSE 0 END) AS receita_recebida
FROM nexus.clientes cliente
JOIN nexus.contratos contrato ON contrato.id_cliente = cliente.id
JOIN nexus.pagamentos pagamento ON pagamento.id_contrato = contrato.id
GROUP BY cliente.setor, cliente.estado
ORDER BY cliente.setor, cliente.estado;
