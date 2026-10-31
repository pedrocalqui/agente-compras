import asyncio
import httpx
from unittest.mock import AsyncMock, patch

from server import buscar_produtos

def test_buscar_produtos_sucesso():
    resposta_falsa = httpx.Response(
        200,
        json={"products": [{"id": 1, "title": "Laptop", "price": 2000, "stock": 5, "category": "Laptop", "description": "", "brand": ""}]},
        request=httpx.Request("GET", "https://dummyjson.com/products/search"),
    )
    
    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(return_value=resposta_falsa)):
        resultado = asyncio.run(buscar_produtos("laptop"))
        assert resultado
        assert resultado == [{"id": 1, "title": "Laptop", "price": 2000, "stock": 5, "category": "Laptop"}]
        assert "description" not in resultado[0]

def test_buscar_produtos_lista_vazia():
    resposta_falsa = httpx.Response(
        200,
        json={"products": []},
        request=httpx.Request("GET", "https://dummyjson.com/products/search"),
    )

    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(return_value=resposta_falsa)):
        resultado = asyncio.run(buscar_produtos("mouse"))
        assert resultado == []
