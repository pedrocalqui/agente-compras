from fastapi import FastAPI
from pydantic import BaseModel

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
    return RespostaChat(resposta=f"Recebi: {pedido.mensagem} (resposta falsa, ainda sem LLM)", itens=[], total=0.0)