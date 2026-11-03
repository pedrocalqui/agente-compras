import asyncio
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from agente import extrair_itens, montar_agente, produtos_das_ferramentas  # noqa: E402


async def main():
    agente = await montar_agente()
    pedido = "Preciso de 2 laptops de até US$ 1.500 cada"
    resultado = await agente.ainvoke({"messages": [("user", pedido)]})
    for mensagem in resultado["messages"]:
        print(mensagem.type, "->", str(mensagem.content)[:100])
    print("produtos:", list(produtos_das_ferramentas(resultado["messages"])))
    resposta, itens, total = await extrair_itens(resultado["messages"])
    print("\nRESPOSTA:", resposta)
    print("ITENS:", itens)
    print("TOTAL:", total)


asyncio.run(main())
