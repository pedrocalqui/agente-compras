import httpx
from mcp.server.fastmcp import FastMCP

URL_BUSCA = "https://dummyjson.com/products/search"

mcp = FastMCP("catalogo-produtos", host="0.0.0.0")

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

URL_DETALHE = "https://dummyjson.com/products"

@mcp.tool()
async def detalhar_produto(id: int) -> dict:
    """
    Mostra os detalhes de um único produto do catálogo a partir do seu id.
    Use depois de buscar_produtos, para confirmar o preço e o estoque atuais de um item já escolhido.

    Args:
        id: número inteiro do produto, o mesmo valor do campo "id" devolvido por buscar_produtos. (exemplo: 1)

    Returns:
        Um dicionário com id, title, price (em dólares), stock e category do produto.
        Se o id não existir, a ferramenta falha com o erro "Infelizmente não encontramos o ID.":
        não invente o produto, avise que ele não foi encontrado ou escolha outro da busca.
    """

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resposta = await client.get(f"{URL_DETALHE}/{id}")
            resposta.raise_for_status()
            ficha_grande = resposta.json()

            ficha_pequena = {
                "id": ficha_grande["id"],
                "title": ficha_grande["title"],
                "price": ficha_grande["price"],
                "stock": ficha_grande["stock"],
                "category": ficha_grande["category"],
            }
            return ficha_pequena

    except httpx.TimeoutException as erro:
        raise RuntimeError("A resposta está demorando, problemas de serviço no catálogo.") from erro
    except httpx.HTTPStatusError as erro:
        if erro.response.status_code == 404:
            raise RuntimeError("Infelizmente não encontramos o ID.") from erro
        raise RuntimeError("Nosso catálogo está passando por problemas, aguarde mais alguns instantes.") from erro
    except httpx.RequestError as erro:
        raise RuntimeError("O Catálogo de produtos está indisponível, tente novamente.") from erro

if __name__ == "__main__":
    mcp.run(transport="streamable-http")  