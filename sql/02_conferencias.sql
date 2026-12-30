-- 02_conferencias.sql — os mesmos números do dashboard, conferidos em SQL
-- Se o Power BI mostrar diferente disto, o problema está no modelo/medida.

-- KPIs principais (cards do topo)
SELECT SUM(valor_total)                    AS faturamento,
       COUNT(DISTINCT pedido_id)           AS pedidos,
       SUM(valor_total) / COUNT(DISTINCT pedido_id) AS ticket_medio,
       SUM(quantidade)                     AS itens_vendidos,
       COUNT(*)                            AS linhas_fato
  FROM fato_vendas;

-- Faturamento por mês (gráfico de colunas)
SELECT c.ano_mes, c.mes_nome, SUM(f.valor_total) AS faturamento
  FROM fato_vendas f
  JOIN dim_calendario c ON c.data_id = f.data_id
 GROUP BY c.ano_mes, c.mes_nome
 ORDER BY c.ano_mes;

-- Faturamento e participação por categoria (barras + % do total)
SELECT p.categoria,
       SUM(f.valor_total) AS faturamento,
       ROUND(SUM(f.valor_total) / SUM(SUM(f.valor_total)) OVER () * 100, 1)
           AS pct_do_total
  FROM fato_vendas f
  JOIN dim_produto p ON p.produto_id = f.produto_id
 GROUP BY p.categoria
 ORDER BY faturamento DESC;

-- Top 5 produtos por faturamento
SELECT produto, faturamento
  FROM (SELECT p.produto, SUM(f.valor_total) AS faturamento
          FROM fato_vendas f
          JOIN dim_produto p ON p.produto_id = f.produto_id
         GROUP BY p.produto
         ORDER BY faturamento DESC)
 WHERE ROWNUM <= 5;

-- Variação mês a mês (MoM) com LAG — o mesmo que a medida DAX faz
SELECT ano_mes, faturamento,
       LAG(faturamento) OVER (ORDER BY ano_mes) AS mes_anterior,
       ROUND((faturamento / LAG(faturamento) OVER (ORDER BY ano_mes) - 1) * 100, 1)
           AS variacao_mom_pct
  FROM (SELECT c.ano_mes, SUM(f.valor_total) AS faturamento
          FROM fato_vendas f
          JOIN dim_calendario c ON c.data_id = f.data_id
         GROUP BY c.ano_mes)
 ORDER BY ano_mes;
