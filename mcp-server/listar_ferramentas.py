import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

URL = "http://localhost:8000/mcp"


async def main():
    async with streamable_http_client(URL) as (leitura, escrita, _):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            resposta = await sessao.list_tools()
            for ferramenta in resposta.tools:
                print(ferramenta.name)
                print(ferramenta.description)
                print("---")


asyncio.run(main())
