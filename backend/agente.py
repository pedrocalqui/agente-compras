import json
import os

from langchain_core.messages import AIMessage, SystemMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from pydantic import BaseModel

# Endereço do servidor MCP. No compose é http://mcp-server:8000/mcp.
MCP_URL = os.environ.get("MCP_URL", "http://localhost:8000/mcp")

# Regulamento que o modelo lê antes de cada pedido.
INSTRUCAO = """Você é um agente de compras. Responda sempre em português.
- Para achar produtos, use a ferramenta buscar_produtos com UMA palavra no singular (laptop, não laptops). Para ver um produto específico, use detalhar_produto.
- Nunca invente produto, preço, estoque ou id: use somente o que as ferramentas devolveram.
- Respeite quantidade, orçamento e categoria pedidos. Faça uma busca por tipo de produto pedido.
- Se nenhum produto atender ou o catálogo não tiver o item, diga claramente o que falta, sem sugerir produtos que não foram pedidos.
- Na resposta final, liste cada item com id, título, quantidade e preço unitário, e o total."""


INSTRUCAO_EXTRACAO = """Com base na conversa, preencha a ficha:
- itens: os produtos que atendem o pedido, cada um com produto_id (um id que apareceu nos resultados das ferramentas) e quantidade (a quantidade PEDIDA pelo usuário, nunca o estoque). Se o pedido não diz a quantidade, use 1.
- resposta: um resumo curto em português do que foi escolhido.
Se nenhum produto atender, deixe itens vazio e explique em resposta o que falta. Não invente ids."""


def criar_modelo() -> ChatOpenAI:
    """Cria o cliente do LLM na OpenRouter.

    temperature=0: respostas estáveis, sem criatividade em preço e quantidade.
    """
    return ChatOpenAI(
        model=os.environ["OPENROUTER_MODEL"],
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url="https://openrouter.ai/api/v1",
        temperature=0,
        timeout=60,
        max_retries=1,
    )


class Escolha(BaseModel):
    produto_id: int
    quantidade: int


class Escolhas(BaseModel):
    resposta: str
    itens: list[Escolha]  # vazio quando nada atende


def ator_falso(estado: MessagesState) -> dict:
    """Faz o papel do LLM enquanto não temos chave.

    1ª vez: pede para usar a ferramenta buscar_produtos.
    2ª vez (já existe resposta da ferramenta): dá a resposta final.
    """
    ultima = estado["messages"][-1]

    # Se a última mensagem é o resultado de uma ferramenta, encerra.
    if ultima.type == "tool":
        return {"messages": [AIMessage(content="Busca feita (resposta do ator falso).")]}

    # Senão, pede a ferramenta.
    pedido_de_ferramenta = {
        "name": "buscar_produtos",
        "args": {"termo": "laptop"},
        "id": "chamada-1",
    }
    return {"messages": [AIMessage(content="", tool_calls=[pedido_de_ferramenta])]}


def produtos_das_ferramentas(mensagens) -> dict[int, dict]:
    """Devolve {id: produto} com tudo que as ferramentas retornaram.

    O resultado de cada ferramenta chega como uma lista de blocos, e o JSON do
    produto está como texto na chave "text". Se a ferramenta deu erro, o
    conteúdo vem como texto simples (não lista), e é ignorado.
    """
    produtos = {}
    for m in mensagens:
        if m.type != "tool" or not isinstance(m.content, list):
            continue
        for bloco in m.content:
            produto = json.loads(bloco["text"])
            produtos[produto["id"]] = produto
    return produtos


async def extrair_itens(mensagens) -> tuple[str, list[dict], float]:
    """Devolve (resposta, itens, total) a partir da conversa do agente.

    O modelo escolhe só produto_id e quantidade; título e preço vêm dos dados
    do MCP e o total é calculado aqui, para o modelo não inventar valores.
    """
    produtos = produtos_das_ferramentas(mensagens)
    modelo = criar_modelo().with_structured_output(Escolhas)
    escolhas = await modelo.ainvoke([SystemMessage(INSTRUCAO_EXTRACAO)] + mensagens)

    itens = []
    for escolha in escolhas.itens:
        produto = produtos.get(escolha.produto_id)
        if produto is None or escolha.quantidade < 1:
            continue  # id que as ferramentas nunca devolveram: descarta
        itens.append(
            {
                "produto_id": produto["id"],
                "titulo": produto["title"],
                "preco": produto["price"],
                "quantidade": escolha.quantidade,
            }
        )

    total = round(sum(i["preco"] * i["quantidade"] for i in itens), 2)
    return escolhas.resposta, itens, total


async def montar_agente(ator=None):
    """Monta o grafo: ator -> (ferramentas -> ator) -> fim.

    `ator` é o nó que "pensa". Sem argumento, usa o LLM da OpenRouter
    (precisa de OPENROUTER_API_KEY e OPENROUTER_MODEL no ambiente).
    Para testar sem LLM, passe ator=ator_falso.
    """
    cliente = MultiServerMCPClient(
        {"catalogo": {"url": MCP_URL, "transport": "streamable_http"}}
    )
    ferramentas = await cliente.get_tools()

    if ator is None:
        # bind_tools entrega ao modelo o "cardápio" das ferramentas.
        modelo = criar_modelo().bind_tools(ferramentas)

        async def ator(estado: MessagesState) -> dict:
            resposta = await modelo.ainvoke(
                [SystemMessage(INSTRUCAO)] + estado["messages"]
            )
            return {"messages": [resposta]}

    grafo = StateGraph(MessagesState)
    grafo.add_node("ator", ator)
    grafo.add_node("ferramentas", ToolNode(ferramentas))

    grafo.add_edge(START, "ator")
    # tools_condition decide: se o ator pediu ferramenta vai para "tools", senão END.
    grafo.add_conditional_edges(
        "ator", tools_condition, {"tools": "ferramentas", END: END}
    )
    grafo.add_edge("ferramentas", "ator")

    return grafo.compile()
