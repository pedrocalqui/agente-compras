from fastapi import FastAPI
from pydantic import BaseModel

from agente import extrair_itens, montar_agente
from banco import salvar_requisicao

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
    agente = await montar_agente()
    resultado = await agente.ainvoke({"messages": [("user", pedido.mensagem)]})
    resposta, itens, total = await extrair_itens(resultado["messages"])
    requisicao_id = salvar_requisicao(pedido.mensagem, itens, total)
    return RespostaChat(
        resposta=f"{resposta} (requisição {requisicao_id})",
        itens=itens,
        total=total,
    )