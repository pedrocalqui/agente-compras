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

Portas, testes pela API, exemplos de pedido, estrutura de pastas e testes automatizados: [docs/COMO-RODAR.md](docs/COMO-RODAR.md).

## Decisões e limitações

- **Ferramentas enxutas:** as duas ferramentas MCP devolvem só `id`, `title`, `price`, `stock` e `category`. Erros da DummyJSON viram `RuntimeError` com mensagem clara.
- **A busca da DummyJSON não aceita plural** ("laptop" acha 5 itens, "laptops" acha 0) e o catálogo não tem mouse; a instrução do agente manda buscar com uma palavra no singular.
- **Falhas do `/chat`:** se o LLM ou o MCP falham (chave sem crédito, rede), a API responde 500 com uma mensagem clara em `detail`, que o chat mostra em vermelho; o detalhe técnico fica só no log do backend.
- **Interpretação do pedido:** "2 laptops de até US$ 1.500 cada" foi lido como 2 laptops no total, um de cada modelo; a resposta diz o que foi escolhido.
- **Simplicidade de propósito:** sem autenticação, RAG, multiagente, Redis ou ORM. O grafo do agente é montado de novo a cada pedido.
- **Banco:** usuário e senha do Postgres são valores de desenvolvimento escritos no `docker-compose.yml`. A porta 5433 do PC só existe para desenvolvimento.
- **Observação aberta:** o log do servidor MCP mostra um traceback `Error in standalone SSE writer` (`ClosedResourceError`) logo depois de fechar cada sessão; as respostas são 200 e a ferramenta roda normalmente. Minha leitura é que é ruído do fechamento da sessão, mas não investiguei a fundo.

## Quem escreveu o quê

Fiz este projeto com o Claude Code como professor: ele explicava o conceito e entregava um esqueleto, eu escrevia e ele revisava. Os commits são meus.

- Escrevi eu: as duas ferramentas MCP (`buscar_produtos` e `detalhar_produto`) e seus 6 testes, o esquema do `db/init.sql`, o `main.py` com as fichas Pydantic e as rotas iniciais, e as decisões de projeto.
- Escreveu o Claude, a meu pedido: o `backend/agente.py` inteiro (grafo LangGraph, instruções e extração), a rota `/chat` com o agente, o `docker-compose.yml`, toda a pasta `frontend/`, o Dockerfile do `mcp-server`, os scripts de teste do backend e a documentação (este README e o `docs/APRENDIZADO.md`).
- Lista completa: [docs/AUTORIA.md](docs/AUTORIA.md)
