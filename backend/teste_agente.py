import asyncio

from agente import montar_agente


async def main():
    agente = await montar_agente()
    resultado = await agente.ainvoke({"messages": [("user", "preciso de laptops")]})
    for mensagem in resultado["messages"]:
        print(mensagem.type, "->", str(mensagem.content)[:150])


asyncio.run(main())
