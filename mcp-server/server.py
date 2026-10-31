import httpx
from mcp.server.fastmcp import FastMCP

URL_BUSCA = "https://dummyjson.com/products/search"

mcp = FastMCP("catalogo-produtos")

@mcp.tool()
async def buscar_produtos(termo: str) -> list[dict]:
    """
    Busca produtos no catálogo baseado por palavra-chave.
    
    Args:
        termo: é uma palavra-chave curta, escrita em inglês, lida no singular, porque o catálogo está em inglês. (exemplo: Laptop)

    Returns:
        A Lista de produtos pode ter vários itens e o Agente deve escolher entre eles, cada um com id, title, price, stock e category.
        Se nenhum produto for encontrado, devolve uma lista vazia. 
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resposta = await client.get(URL_BUSCA, params={"q": termo})    
            resposta.raise_for_status()
            dados = resposta.json()
            produtos = dados["products"]

            resultado = []
            for produto in produtos:
                resultado.append({
                    "id": produto["id"],
                    "title": produto["title"],
                    "price": produto["price"],
                    "stock": produto["stock"],
                    "category": produto["category"],
                })
            return resultado

    except httpx.TimeoutException as erro:
            raise RuntimeError("A resposta está demorando, problemas de serviço no catálogo.") from erro
    except httpx.HTTPStatusError as erro:
         raise RuntimeError("O catálogo está passando por problemas, respondeu com erro.") from erro
    except httpx.RequestError as erro:
         raise RuntimeError("O catálogo de produtos está indisponível, tente novamente em alguns instantes.") from erro

if __name__ == "__main__":
    mcp.run(transport="streamable-http")  