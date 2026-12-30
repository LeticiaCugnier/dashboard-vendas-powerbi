-- 01_modelo_estrela.sql — tabelas do modelo estrela (Oracle)
-- A fato guarda só chaves e medidas; as dimensões guardam os atributos
-- que viram filtro e eixo nos visuais do Power BI.

CREATE TABLE dim_produto (
    produto_id NUMBER PRIMARY KEY,
    produto    VARCHAR2(100) NOT NULL,
    categoria  VARCHAR2(50)  NOT NULL,
    preco      NUMBER(10,2)  NOT NULL CHECK (preco > 0)
);

CREATE TABLE dim_cliente (
    cliente_id NUMBER PRIMARY KEY,
    cliente    VARCHAR2(100) NOT NULL,
    cidade     VARCHAR2(80),
    uf         CHAR(2)
);

CREATE TABLE dim_calendario (
    data_id   NUMBER PRIMARY KEY,  -- AAAAMMDD, ex.: 20251225
    data      DATE NOT NULL,
    ano       NUMBER NOT NULL,
    mes       NUMBER NOT NULL CHECK (mes BETWEEN 1 AND 12),
    mes_nome  VARCHAR2(20) NOT NULL,
    ano_mes   VARCHAR2(7)  NOT NULL,  -- AAAA-MM, para ordenar o eixo
    trimestre NUMBER NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    dia       NUMBER NOT NULL
);

CREATE TABLE fato_vendas (
    venda_id       NUMBER PRIMARY KEY,
    pedido_id      NUMBER NOT NULL,
    data_id        NUMBER NOT NULL REFERENCES dim_calendario(data_id),
    cliente_id     NUMBER NOT NULL REFERENCES dim_cliente(cliente_id),
    produto_id     NUMBER NOT NULL REFERENCES dim_produto(produto_id),
    quantidade     NUMBER NOT NULL CHECK (quantidade > 0),
    preco_unitario NUMBER(10,2) NOT NULL,
    desconto_pct   NUMBER(4,2) DEFAULT 0 CHECK (desconto_pct BETWEEN 0 AND 1),
    valor_total    NUMBER(10,2) NOT NULL
);

CREATE INDEX idx_fato_data    ON fato_vendas(data_id);
CREATE INDEX idx_fato_cliente ON fato_vendas(cliente_id);
CREATE INDEX idx_fato_produto ON fato_vendas(produto_id);
CREATE INDEX idx_fato_pedido  ON fato_vendas(pedido_id);
