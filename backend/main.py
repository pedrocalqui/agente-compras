from fastapi import FastAPI
from pydantic import BaseModel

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
def chat(pedido: PedidoChat) -> RespostaChat:
    requisicao_id = salvar_requisicao(pedido.mensagem, [], 0.0)
    return RespostaChat(
        resposta=f"Recebi: {pedido.mensagem} (requisição {requisicao_id}, resposta falsa, ainda sem LLM)",
        itens=[],
        total=0.0,
    )