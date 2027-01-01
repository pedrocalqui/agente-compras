# Autoria e uso de IA

Lista detalhada que antes ficava no [README](../README.md).

Este projeto foi feito com o Claude Code (Anthropic) atuando como professor particular, porque eu sou iniciante em PostgreSQL e React e preciso conseguir explicar cada parte.

- **Método:** o Claude ensina o conceito, entrega um esqueleto com `TODO`, eu escrevo, rodo e ele revisa apontando o erro. Os commits são meus.
- **Registro:** `docs/APRENDIZADO.md` conta o que aprendi, os erros que cometi e os testes reais. As seções foram redigidas pelo Claude, a meu pedido, na primeira pessoa, a partir do que fizemos juntos.
- **Em tempo de execução:** o agente usa o modelo `openai/gpt-4o-mini` pela OpenRouter.

## Trechos pedidos prontos

Em alguns momentos eu pedi ao Claude que escrevesse o trecho em vez de eu mesmo. Estes são os trechos escritos pelo Claude a meu pedido:

- **Servidor MCP:** docstring e reindentação do bloco de `detalhar_produto`; `Dockerfile` do `mcp-server`; `mcp-server/listar_ferramentas.py`.
- **Banco:** correções no `db/init.sql` (o esquema das tabelas foi escrito por mim e testado num Postgres descartável).
- **Backend:** `backend/banco.py`; as mudanças no `main.py` para gravar a requisição; a linha do `psycopg` e as três linhas do LangChain/LangGraph no `requirements.txt`; `backend/agente.py` inteiro (`ator_falso`, `produtos_das_ferramentas`, `INSTRUCAO`, `criar_modelo`, `Escolha`, `Escolhas`, `INSTRUCAO_EXTRACAO`, `extrair_itens`, `montar_agente`); a rota `/chat` com o agente e o tratamento de falhas; a linha do `COPY` no `backend/Dockerfile`; `backend/teste_agente.py`, `backend/teste_agente_llm.py` e `backend/teste_llm.py` (este último é um teste de chave, fora do repositório).
- **Compose:** `docker-compose.yml` (`db`, `mcp-server`, `backend` com `MCP_URL`, `env_file` e `depends_on`, e `frontend`).
- **Front-end:** toda a pasta `frontend/` (delegada a mim a meu pedido, incluindo Dockerfile e `nginx.conf`).
- **Documentação:** as seções de `docs/APRENDIZADO.md` e o README.

O que eu escrevi: as duas ferramentas MCP e seus 6 testes, o `db/init.sql`, o `main.py` com as fichas Pydantic e as rotas iniciais, o cliente de banco (com correções apontadas na revisão) e as decisões de projeto.
