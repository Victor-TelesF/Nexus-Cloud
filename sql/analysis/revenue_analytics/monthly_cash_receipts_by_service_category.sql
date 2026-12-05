-- Receita mensal recebida por categoria de serviço
--
-- Como a receita recebida de cada categoria evolui mês a mês?
-- Considere a data do pagamento e apenas cobranças pagas.

SELECT EXTRACT(YEAR FROM p.data_pagamento) AS ano,
EXTRACT(MONTH FROM p.data_pagamento) AS mes,
s.categoria AS categoria,
SUM(p.valor) AS valor_total
FROM nexus.pagamentos p
JOIN nexus.contratos c ON c.id = p.id_contrato
JOIN nexus.servico s ON c.id_servico = s.id
WHERE p.data_pagamento IS NOT NULL AND p.status = 'pago'
GROUP BY ano, mes, categoria
ORDER BY ano, mes, categoria;
