CREATE TABLE requisicoes(
    id SERIAL PRIMARY KEY,
    pedido TEXT NOT NULL,
    total NUMERIC(10, 2) NOT NULL,
    criado_em TIMESTAMP DEFAULT NOW()
);

CREATE TABLE itens_requisicao(
    id SERIAL PRIMARY KEY,
    requisicao_id INTEGER NOT NULL REFERENCES requisicoes(id),
    produto_id INTEGER NOT NULL,
    titulo TEXT NOT NULL,
    preco NUMERIC(10, 2) NOT NULL,
    quantidade INTEGER NOT NULL
);
