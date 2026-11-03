import asyncio

from agente import ator_falso, montar_agente, produtos_das_ferramentas


async def main():
    agente = await montar_agente(ator=ator_falso)
    resultado = await agente.ainvoke({"messages": [("user", "preciso de laptops")]})
    for mensagem in resultado["messages"]:
        print(mensagem.type, "->", str(mensagem.content)[:150])
    print("produtos:", produtos_das_ferramentas(resultado["messages"]))


asyncio.run(main())
