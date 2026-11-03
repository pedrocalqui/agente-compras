import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agente import extrair_itens, montar_agente
from banco import salvar_requisicao

logger = logging.getLogger("uvicorn.error")

app = FastAPI()

class PedidoChat(BaseModel):
    mensagem: str

class ItemResposta(BaseModel):
    produto_id: int
    titulo: str
    preco: float
    quantidade: int

class RespostaChat(BaseModel):
    resposta: str
    itens: list[ItemResposta]
    total: float

@app.get("/saude")
def saude():
    r1 = {"status": "ok"}
    return r1

@app.post("/chat")
async def chat(pedido: PedidoChat) -> RespostaChat:
    try:
        agente = await montar_agente()
        resultado = await agente.ainvoke({"messages": [("user", pedido.mensagem)]})
        resposta, itens, total = await extrair_itens(resultado["messages"])
    except Exception:
        # O detalhe técnico vai só para o log; o usuário recebe uma mensagem clara.
        logger.exception("Falha no agente (LLM ou servidor MCP)")
        raise HTTPException(
            status_code=500,
            detail="Não consegui consultar o agente de compras agora. Tente de novo em instantes.",
        )

    try:
        requisicao_id = salvar_requisicao(pedido.mensagem, itens, total)
    except Exception:
        logger.exception("Falha ao salvar a requisição no banco")
        raise HTTPException(
            status_code=500,
            detail="Encontrei os itens, mas não consegui salvar a requisição no banco.",
        )

    return RespostaChat(
        resposta=f"{resposta} (requisição {requisicao_id})",
        itens=itens,
        total=total,
    )