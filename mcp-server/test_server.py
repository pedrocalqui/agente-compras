import asyncio
import httpx
import pytest
from unittest.mock import AsyncMock, patch

from server import buscar_produtos
from server import detalhar_produto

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

def test_buscar_produtos_timeout():
    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(side_effect= httpx.TimeoutException("Qualquer texto"))):
        with pytest.raises(RuntimeError, match="A resposta está demorando, problemas de serviço no catálogo."):
            asyncio.run(buscar_produtos("laptop"))

def test_buscar_produtos_erro_500():
    resposta_falsa = httpx.Response(
        500,
        request=httpx.Request("GET", "https://dummyjson.com/products/search"),
    )

    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(return_value=resposta_falsa)):
        with pytest.raises(RuntimeError, match="respondeu"):
            asyncio.run(buscar_produtos("laptop"))

def test_detalhar_produto_sucesso():
    resposta_falsa = httpx.Response(
        200,
        json={"id": 1, "title": "Laptop", "price": 2000, "stock": 5, "category": "Laptop", "description": "", "brand": ""},
        request=httpx.Request("GET", "https://dummyjson.com/products/1"),
    )

    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(return_value=resposta_falsa)):
        resultado = asyncio.run(detalhar_produto(1))
        assert resultado == {"id": 1, "title": "Laptop", "price": 2000, "stock": 5, "category": "Laptop"}
        assert "description" not in resultado

def test_detalhar_produto_404():
    resposta_falsa = httpx.Response(
        404,
        request=httpx.Request("GET", "https://dummyjson.com/products/99999"),
    )

    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(return_value=resposta_falsa)):
        with pytest.raises(RuntimeError, match="Infelizmente não encontramos o ID."):
            asyncio.run(detalhar_produto(99999))