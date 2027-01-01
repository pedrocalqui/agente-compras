# Como rodar: detalhes

Complemento do [README](../README.md).

| Peça | Endereço no seu PC |
|---|---|
| Chat (React + nginx) | http://localhost:3000 |
| Backend (FastAPI) | http://localhost:8001 (rota de saúde: `/saude`) |
| Servidor MCP | http://localhost:8000/mcp |
| PostgreSQL | localhost:5433 (usuário e senha de desenvolvimento no `docker-compose.yml`) |

**Para desligar:** `docker compose down` (mantém os dados do banco; `docker compose down -v` apaga o banco).

## Testar pela API, sem o navegador

Linux, macOS ou Git Bash:

```
curl -s -X POST http://localhost:3000/api/chat -H "Content-Type: application/json" -d '{"mensagem": "Preciso de 2 laptops de até US$ 1.500 cada"}'
```

PowerShell (5.1). O corpo precisa ir em bytes UTF-8; do contrário, palavras com acento dão "error parsing the body":

```
Invoke-RestMethod -Method Post -Uri http://localhost:3000/api/chat -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes((@{mensagem="Preciso de 2 laptops de até US$ 1.500 cada"} | ConvertTo-Json))) | ConvertTo-Json -Depth 5
```

Para conferir o que foi gravado:

```
docker compose exec db psql -U compras -d compras -c "SELECT * FROM requisicoes; SELECT * FROM itens_requisicao;"
```

## Exemplos de pedido

| Pedido | Resultado esperado |
|---|---|
| "Preciso de 2 laptops de até US$ 1.500 cada" | 2 laptops dentro do orçamento, com preço unitário e total |
| "Quero 5 mouses para o escritório" | `itens` vazio, total 0 e a explicação de que o catálogo não tem mouses |

Cada pedido gasta cerca de 4 chamadas ao LLM (algumas ao agente e uma à extração).

## Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `mcp-server/` | servidor MCP (FastMCP) com `buscar_produtos` e `detalhar_produto` sobre a DummyJSON, testes (`pytest`) e Dockerfile |
| `backend/` | FastAPI: `main.py` (rotas `/saude` e `/chat`), `agente.py` (LangGraph, LLM e extração), `banco.py` (psycopg) |
| `frontend/` | chat em React + TypeScript (Vite), servido pelo nginx; veja `frontend/README.md` |
| `db/init.sql` | cria as tabelas `requisicoes` e `itens_requisicao` na primeira subida |
| `docs/APRENDIZADO.md` | diário do que aprendi, decisões, erros e testes reais |
| `docker-compose.yml` | as 4 peças: `db`, `mcp-server`, `backend`, `frontend` |

### Testes automatizados

Há 6 testes do servidor MCP (`mcp-server/test_server.py`): busca com sucesso, lista vazia, timeout e erro 500; detalhe com sucesso e com 404. Eles não gastam LLM. Para rodar, crie o venv do `mcp-server`, instale `mcp-server/requirements.txt` mais `pytest` e rode `python -m pytest` dentro dessa pasta.

O agente (backend) foi verificado por scripts de teste (`backend/teste_agente.py` sem LLM, com um ator falso, e `backend/teste_agente_llm.py` com o LLM real) e por testes manuais pela API. Não há suíte automatizada para o backend.
