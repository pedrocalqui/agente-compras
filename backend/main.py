from fastapi import FastAPI
from pydantic import BaseModel

from agente import montar_agente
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
    texto = resultado["messages"][-1].content
    requisicao_id = salvar_requisicao(pedido.mensagem, [], 0.0)
    return RespostaChat(
        resposta=f"{texto} (requisição {requisicao_id})",
        itens=[],
        total=0.0,
    )