import os

import psycopg

# Endereço do banco. No PC: localhost:5433. No compose será trocado pela variável de ambiente.
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://compras:compras_dev@localhost:5433/compras"
)


def salvar_requisicao(pedido: str, itens: list[dict], total: float) -> int:
    """Grava o pedido e seus itens e devolve o id da requisição."""
    with psycopg.connect(DATABASE_URL) as conexao:
        linha = conexao.execute(
            "INSERT INTO requisicoes (pedido, total) VALUES (%s, %s) RETURNING id",
            (pedido, total),
        ).fetchone()
        requisicao_id = linha[0]

        for item in itens:
            conexao.execute(
                "INSERT INTO itens_requisicao "
                "(requisicao_id, produto_id, titulo, preco, quantidade) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    requisicao_id,
                    item["produto_id"],
                    item["titulo"],
                    item["preco"],
                    item["quantidade"],
                ),
            )
    return requisicao_id
