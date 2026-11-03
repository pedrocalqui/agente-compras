# Agente de compras

Um chat em que a pessoa escreve o que precisa comprar ("2 laptops de até US$ 1.500 cada") e um agente de IA procura no catálogo, escolhe os itens, salva a requisição no banco e responde com **itens, quantidade, preço unitário e total**. Se nada atender, ele diz o que falta, sem inventar produto nem preço.

Projeto feito para o processo seletivo de Forward Deployed Engineer.

## Como funciona

```
Chat (React) --> nginx --> Backend (FastAPI + LangGraph) --> LLM (OpenRouter)
                                   |                  \
                                   |                   --> Servidor MCP --> DummyJSON (catálogo)
                                   v
                              PostgreSQL (requisicoes, itens_requisicao)
```

1. O React envia `POST /api/chat` com `{"mensagem": "..."}`; o nginx repassa para o backend.
2. O backend monta um grafo LangGraph: o LLM (`ator`) decide quais ferramentas chamar, o `ToolNode` executa as ferramentas do servidor MCP e devolve o resultado ao LLM, até ele terminar.
3. Uma segunda chamada ao LLM, com saída estruturada (Pydantic), preenche só `produto_id` e `quantidade`.
4. O **código** (não o LLM) busca título e preço nos dados que o MCP devolveu e calcula o total. Um id que o MCP nunca devolveu é descartado.
5. A requisição e os itens são gravados no PostgreSQL e a resposta volta ao chat.

### Por que o agente não inventa

- A instrução proíbe inventar produto, preço, estoque ou id.
- Título e preço vêm sempre dos dados das ferramentas; o LLM só escolhe id e quantidade.
- O total é calculado pelo código.
- Se nada atende, `itens` vem vazio, `total` é 0 e a resposta diz o que falta.

## Como rodar

Pré-requisito: Docker Desktop ligado e uma chave da [OpenRouter](https://openrouter.ai/keys) com algum crédito.

**1. Crie o arquivo `.env`** a partir do modelo e coloque a sua chave em `OPENROUTER_API_KEY` (o `.env` não vai para o git):

```
cp .env.example .env
```

No PowerShell: `Copy-Item .env.example .env`

**2. Suba as 4 peças:**

```
docker compose up -d --build
```

**3. Abra o chat:** http://localhost:3000

| Peça | Endereço no seu PC |
|---|---|
| Chat (React + nginx) | http://localhost:3000 |
| Backend (FastAPI) | http://localhost:8001 (rota de saúde: `/saude`) |
| Servidor MCP | http://localhost:8000/mcp |
| PostgreSQL | localhost:5433 (usuário e senha de desenvolvimento no `docker-compose.yml`) |

**Para desligar:** `docker compose down` (mantém os dados do banco; `docker compose down -v` apaga o banco).

### Testar pela API, sem o navegador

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

### Exemplos de pedido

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

## Decisões e limitações

- **Ferramentas enxutas:** as duas ferramentas MCP devolvem só `id`, `title`, `price`, `stock` e `category`. Erros da DummyJSON viram `RuntimeError` com mensagem clara.
- **A busca da DummyJSON não aceita plural** ("laptop" acha 5 itens, "laptops" acha 0) e o catálogo não tem mouse; a instrução do agente manda buscar com uma palavra no singular.
- **Falhas do `/chat`:** se o LLM ou o MCP falham (chave sem crédito, rede), a API responde 500 com uma mensagem clara em `detail`, que o chat mostra em vermelho; o detalhe técnico fica só no log do backend.
- **Interpretação do pedido:** "2 laptops de até US$ 1.500 cada" foi lido como 2 laptops no total, um de cada modelo; a resposta diz o que foi escolhido.
- **Simplicidade de propósito:** sem autenticação, RAG, multiagente, Redis ou ORM. O grafo do agente é montado de novo a cada pedido.
- **Banco:** usuário e senha do Postgres são valores de desenvolvimento escritos no `docker-compose.yml`. A porta 5433 do PC só existe para desenvolvimento.
- **Observação aberta:** o log do servidor MCP mostra um traceback `Error in standalone SSE writer` (`ClosedResourceError`) logo depois de fechar cada sessão; as respostas são 200 e a ferramenta roda normalmente. Minha leitura é que é ruído do fechamento da sessão, mas não investiguei a fundo.

## Uso de IA

Este projeto foi feito com o Claude Code (Anthropic) atuando como professor particular, porque eu sou iniciante em PostgreSQL e React e preciso conseguir explicar cada parte.

- **Método:** o Claude ensina o conceito, entrega um esqueleto com `TODO`, eu escrevo, rodo e ele revisa apontando o erro. Os commits são meus.
- **Registro:** `docs/APRENDIZADO.md` conta o que aprendi, os erros que cometi e os testes reais. As seções foram redigidas pelo Claude, a meu pedido, na primeira pessoa, a partir do que fizemos juntos.
- **Em tempo de execução:** o agente usa o modelo `openai/gpt-4o-mini` pela OpenRouter.

### Trechos pedidos prontos

Em alguns momentos eu pedi ao Claude que escrevesse o trecho em vez de eu mesmo. Estes são os trechos escritos pelo Claude a meu pedido:

- **Servidor MCP:** docstring e reindentação do bloco de `detalhar_produto`; `Dockerfile` do `mcp-server`; `mcp-server/listar_ferramentas.py`.
- **Banco:** correções no `db/init.sql` (o esquema das tabelas foi escrito por mim e testado num Postgres descartável).
- **Backend:** `backend/banco.py`; as mudanças no `main.py` para gravar a requisição; a linha do `psycopg` e as três linhas do LangChain/LangGraph no `requirements.txt`; `backend/agente.py` inteiro (`ator_falso`, `produtos_das_ferramentas`, `INSTRUCAO`, `criar_modelo`, `Escolha`, `Escolhas`, `INSTRUCAO_EXTRACAO`, `extrair_itens`, `montar_agente`); a rota `/chat` com o agente e o tratamento de falhas; a linha do `COPY` no `backend/Dockerfile`; `backend/teste_agente.py`, `backend/teste_agente_llm.py` e `backend/teste_llm.py` (este último é um teste de chave, fora do repositório).
- **Compose:** `docker-compose.yml` (`db`, `mcp-server`, `backend` com `MCP_URL`, `env_file` e `depends_on`, e `frontend`).
- **Front-end:** toda a pasta `frontend/` (delegada a mim a meu pedido, incluindo Dockerfile e `nginx.conf`).
- **Documentação:** as seções de `docs/APRENDIZADO.md` e este README.

O que eu escrevi: as duas ferramentas MCP e seus 6 testes, o `db/init.sql`, o `main.py` com as fichas Pydantic e as rotas iniciais, o cliente de banco (com correções apontadas na revisão) e as decisões de projeto.
