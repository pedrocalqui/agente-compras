# Aprendizado .gitignore e .env.example

Um segredo no histórico é perigoso pois qualquer um que tenha acesso ao .zip pode ver o histórico e aquela Chave API que já foi commitada, o jeito seria reescrever o histórico do repositório, para remover o .env de todos os commits em que aquela Chave API apareceu. O papel do .gitignore é prevenir, impedindo que o .env entre no commit.

.env.example é o molde, com mesmos nomes de variáveis, com valores falsos e vai para o git. Já o .env guarda segredos, como a chave API, se ele for commitado, a chave fica pública para sempre no histórico, mesmo que vc apague depois. Por isso .env entra no .gitignore.

## Python básico: venv, listas, dicts e type hints

O venv é um ambiente isolado por projeto: as bibliotecas ficam numa pasta própria e não se misturam com o Python global. Ele não vai para o git (está no .gitignore); o que vai é o requirements.txt, a receita para quem clonar criar o seu e instalar o mesmo.

A resposta de uma API como a DummyJSON é uma lista de dicts: a lista é a fila de produtos e cada dict é uma ficha com campos nomeados, lidos com produto["price"]. Os type hints (list[dict], float) documentam o contrato da função, mesmo que o Python não os obrigue.

Os erros que mais pesaram: a indentação define o que está dentro da função e do for, e o return precisa ficar fora do for. O pior erro é o silencioso, como comparar números fixos ou usar len() de um dict (conta os campos): o código roda, não dá mensagem e devolve a resposta errada.

## Async e Await

Async seria fazer com que o programa aproveite para fazer outras atividades enquanto espera uma resposta. Await marca o ponto exato onde ela espera. Significa: "inicie essa atividade enquanto não termina, o programa pode fazer outra coisa; me devolva o resultado quando estiver pronto".

## MCP e a ferramenta buscar_produtos

MCP é a tomada padrão entre o agente e as ferramentas: o servidor publica a lista de ferramentas e o modelo decide sozinho quando chamar cada uma. O FastMCP monta o "manual" da ferramenta a partir de três coisas da função: o nome, os type hints e a docstring. O modelo nunca vê o corpo da função, então a docstring precisa explicar o que o termo espera, o que volta e o que acontece quando nada é encontrado.

Decisão: a ferramenta devolve só id, title, price, stock e category, e não o JSON inteiro da DummyJSON. Trade-off: escrevo um pouco mais de código, mas gasto menos tokens e o modelo tem menos coisa para confundir ou citar errado.

Descoberta nos testes: a busca da DummyJSON não aceita plural (laptops dá 0 resultados, laptop dá 5) e o catálogo não tem mouse. Um exemplo ruim na docstring faria o modelo errar sem aparecer erro nenhum, e o caso "nada atende" volta como lista vazia, que o agente deve avisar em vez de inventar.