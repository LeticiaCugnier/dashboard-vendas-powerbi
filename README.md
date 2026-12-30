# Dashboard de Vendas — Power BI

Projeto de portfólio da **Letícia Cúgnier**: um dashboard de vendas de uma lojinha, modelado em **modelo estrela** com medidas **DAX** — do dado bruto ao KPI, do jeito que se faz no trabalho.

> Todos os dados são fictícios, gerados por script com semente fixa para este projeto. O arquivo `.pbix` não vai no repositório: ele é montado no Power BI Desktop a partir dos CSVs e das medidas daqui (passo a passo abaixo). A imagem `dashboard.png` mostra o resultado esperado, com os números conferidos contra o dataset.

![Dashboard de Vendas](dashboard.png)

## O problema

A lojinha vende todo mês, mas ninguém enxerga o conjunto: quanto faturou, qual categoria puxa o resultado, se o mês cresceu em relação ao anterior. O dashboard responde isso numa tela só, com filtro por mês, categoria e cidade.

## Modelo estrela

```
                 dim_produto          dim_cliente
              (produto, categoria)   (cliente, cidade, uf)
                       \                    /
                        \                  /
                         fato_vendas
                    (1 linha por item vendido:
                     quantidade, preço, desconto,
                     valor_total)
                                  |
                           dim_calendario
                    (data, mês, trimestre, ano)
```

| Tabela | Linhas | Papel |
|---|---|---|
| `fato_vendas` | 830 | medidas: quantidade, preço, desconto, valor total |
| `dim_produto` | 12 | produto e categoria |
| `dim_cliente` | 40 | cliente, cidade e UF |
| `dim_calendario` | 365 | data, mês, trimestre — base das medidas de tempo |

## Medidas DAX (`dax/medidas.dax`)

| Medida | O que faz |
|---|---|
| `Faturamento` | soma do valor vendido no contexto do visual |
| `Pedidos` | pedidos distintos (a fato é por item, não por pedido) |
| `Ticket Médio` | faturamento ÷ pedidos, com `DIVIDE` contra divisão por zero |
| `Itens Vendidos` | unidades vendidas |
| `Faturamento Mês Anterior` | mesmo período no mês passado, com `DATEADD` |
| `Variação MoM %` | crescimento mês a mês |
| `Faturamento Acumulado (YTD)` | acumulado do ano com `TOTALYTD` |
| `% do Total por Categoria` | participação usando `ALL` no denominador |
| `Top Produto` | produto líder no contexto, com `TOPN` + `MAXX` |

## Resultado com os dados de exemplo (2025)

- Faturamento: **R$ 57.472,68** em **435 pedidos** — ticket médio de **R$ 132,12** e **1.119 itens** vendidos
- Melhor mês: **dezembro (R$ 6.732,34)**, +4,8% sobre novembro — o fim de ano puxa a loja
- Categoria líder: **Vestuário (R$ 19.445,59, 33,8% do total)**, colada em Acessórios (R$ 19.263,44)
- Top produto: **Garrafa térmica 500ml (R$ 8.329,27)**, seguida de Moletom canguru (R$ 8.117,26)

Os mesmos números estão conferidos em SQL em `sql/02_conferencias.sql` — se o Power BI mostrar diferente, o problema está no modelo ou na medida, não no dado.

## Como abrir no Power BI Desktop

1. **Obter dados → Texto/CSV** e importar os 4 arquivos da pasta `dados/`.
2. Em **Exibição de modelo**, criar os relacionamentos:
   - `fato_vendas[produto_id]` → `dim_produto[produto_id]`
   - `fato_vendas[cliente_id]` → `dim_cliente[cliente_id]`
   - `fato_vendas[data_id]` → `dim_calendario[data_id]`
3. Clicar com o botão direito em `dim_calendario` → **Marcar como tabela de datas**, coluna `data` (necessário para MoM e YTD).
4. Criar as medidas colando o conteúdo de `dax/medidas.dax`, uma a uma em **Nova medida**.
5. Montar a página: cards com Faturamento, Pedidos, Ticket Médio e Itens Vendidos; colunas de Faturamento por `mes_nome` (ordenar por `mes`); barras por `categoria` e por `produto` (Top 5); segmentações de mês e categoria.

Sem Power BI, rode `python3 gerar_dados.py` — ele regenera os CSVs, imprime os KPIs e redesenha o `dashboard.png` com os mesmos números.

## Estrutura

```
dados/
  fato_vendas.csv       830 linhas de venda (12 meses)
  dim_produto.csv       12 produtos, 4 categorias
  dim_cliente.csv       40 clientes
  dim_calendario.csv    365 dias de 2025
  resumo_kpis.json      KPIs conferidos do dataset
sql/
  01_modelo_estrela.sql tabelas e índices do modelo (Oracle)
  02_conferencias.sql   KPIs, MoM e top 5 conferidos em SQL
dax/
  medidas.dax           as 9 medidas comentadas
gerar_dados.py          gera dados, KPIs e a imagem do dashboard
dashboard.png           o dashboard montado, números conferidos
```

## Tecnologias

Power BI · DAX · modelagem dimensional (modelo estrela) · SQL/Oracle · Python (geração e conferência dos dados)
