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

## Tratamento de erro no servidor MCP

Decisão: quando a DummyJSON falha, a ferramenta levanta uma exceção (raise) com mensagem clara, em vez de devolver um dict de erro. Motivo: o resultado fica marcado como erro, então o agente e o backend sabem que a ferramenta falhou e não confundem isso com "nada encontrado" (lista vazia). Também mantém o tipo de retorno list[dict] verdadeiro. Trade-off: o dict de erro é mais simples de escrever, mas parece uma resposta normal.

Há um except para cada tipo de problema: TimeoutException (demorou demais), HTTPStatusError (a API respondeu com erro) e RequestError (não consegui falar com a API). A ordem importa: TimeoutException é filha de RequestError, então precisa vir antes, senão o geral engole o específico. O FastMCP embrulha qualquer exceção da ferramenta e a mensagem que escrevo é a que o modelo lê, por isso ela diz qual serviço falhou (o catálogo) sem jogar o erro técnico cru.

Lição: sem resposta.raise_for_status() o httpx não reclama de um status 500, e o código só quebra adiante com um KeyError enganoso em dados["products"]. É o erro silencioso de novo. Testei os três cenários de falha (timeout com 0.001, status 500 e sem rede simulados) antes de devolver o timeout para 10.0.

## A ferramenta detalhar_produto

A busca devolve vários produtos e o agente escolhe um; detalhar_produto(id) é para quando ele já tem o id e quer confirmar preço e estoque de um item só, chamando /products/{id}. Devolve os mesmos 5 campos da busca (id, title, price, stock, category), para o modelo ler o mesmo formato nas duas ferramentas. Como é um produto só, não tem loop: lê a ficha grande com resposta.json() e monto a ficha pequena campo a campo.

Decisão: id inexistente levanta exceção em vez de devolver {}. Motivo: um dict vazio pareceria um produto sem dados, e o modelo poderia inventar o resto; a exceção marca claramente "esse id não existe". A docstring também diz isso e explica de onde o id vem (do campo id da buscar_produtos), porque o modelo só lê o manual, não o corpo da função.

O 404 e o 500 caem no mesmo except, o HTTPStatusError, porque são o mesmo tipo de exceção. O que muda é o número, que fica em erro.response.status_code. Por isso um if dentro do except separa os dois: 404 quer dizer "o produto não existe" (o agente pode escolher outro), qualquer outro status quer dizer "o catálogo está com problema". Sem essa separação o modelo trataria um id errado como catálogo fora do ar.

Erros que cometi: params={id} cria um set e não um dict, e o id deveria ir no caminho da URL com f"{URL_DETALHE}/{id}". Também esqueci os parênteses de raise_for_status, e sem eles o httpx nem executa a checagem (outro erro silencioso). Por fim, tinha digitado a ficha grande à mão em vez de lê-la da resposta.

Testei com a rede real: id 1 devolveu 200 e os 5 campos; id 99999 devolveu 404 e a minha mensagem. O traceback mostra "The above exception was the direct cause of the following exception", que é o from erro ligando a causa original à mensagem clara. Os caminhos de timeout e RequestError ainda não foram executados; vão para os testes com mock.

## Docker (servidor MCP)

Docker é uma caixa que leva o programa junto com tudo de que ele precisa (Python, mcp, httpx). Assim ele roda igual no meu PC e no de quem for avaliar, sem instalar nada à mão. O Dockerfile é a receita da caixa; a imagem é a caixa montada (como um prato congelado) e o contêiner é a caixa ligada, a imagem em execução (o prato servido). A mesma imagem pode gerar vários contêineres.

Cada linha do Dockerfile cria uma camada, e o Docker guarda cada camada em cache. Por isso o COPY do requirements.txt e o pip install vêm antes do COPY do server.py: o código muda toda hora e as dependências quase nunca, então, ao editar o server.py, o Docker reaproveita a camada do pip install e o build fica rápido. Se o server.py viesse primeiro, qualquer edição refaria a instalação inteira.

O .dockerignore é a lista do que não vai para dentro da caixa, e o .gitignore é a lista do que não entra no histórico do Git. Cada ferramenta lê a sua, e uma não substitui a outra. No meu caso o .dockerignore deixa de fora o .venv, os caches e os três scripts de estudo. O efeito apareceu no build: só 3,87 kB foram enviados ao Docker (o contexto), em vez de centenas de MB do .venv.

O EXPOSE 8000 só anota a porta; quem a abre de verdade é o -p 8000:8000 do docker run, que liga a porta 8000 do meu PC à porta 8000 do contêiner. Para isso o servidor precisa escutar em host="0.0.0.0" (o padrão 127.0.0.1 só aceita conexões de dentro da própria caixa).

Erros que cometi: o arquivo estava com o nome dockerfile e deve ser Dockerfile (em Linux a caixa de letra importa, e o Docker procura esse nome); o .dockerignore ficou vazio e depois sem uma linha, por falta de salvar; rodei docker build e -t mcp-server como dois comandos, mas é um comando só, em uma linha: docker build -t mcp-server . (o ponto final é a pasta de partida). Também o Docker Desktop precisava estar ligado, senão o comando docker existe mas não consegue fazer nada.

O resultado: o build terminou (imagem mcp-server:latest, 262 MB) e o contêiner subiu com docker run --rm -p 8000:8000 mcp-server. O curl em http://localhost:8000/mcp devolveu 406 Not Acceptable ("Client must accept text/event-stream"). Isso prova que o servidor está vivo e falando MCP, porque ele respondeu com erro de protocolo, mas não prova que as ferramentas buscar_produtos e detalhar_produto aparecem. Para isso falta um cliente MCP de verdade pedindo a lista de ferramentas (próxima etapa).

Trecho pedido: o conteúdo do Dockerfile foi escrito pelo Claude a meu pedido, com explicação linha por linha, e entra na lista "trechos pedidos prontos" do README. Esta seção do APRENDIZADO.md também foi escrita pelo Claude a meu pedido.

## Cliente MCP: listar as ferramentas do servidor

Até aqui eu tinha só o servidor (a tomada). O cliente MCP é quem se pluga nela, e no Dia 2 será o agente. O script listar_ferramentas.py é um cliente mínimo e faz três passos, como ligar para uma empresa: conectar (streamable_http_client(URL)), apresentar-se (sessao.initialize()) e perguntar (sessao.list_tools()). Conferi a API na versão mcp 1.30.0 instalada: streamable_http_client(url) devolve três valores (leitura, escrita e um terceiro que não uso, por isso o _). O async with abre e fecha a ligação sozinho, parecido com o with open dos arquivos.

O resultado real, contra o contêiner ligado: apareceram as duas ferramentas, buscar_produtos e detalhar_produto, cada uma com a docstring que eu escrevi. Isso fecha o que o 406 não provava: um cliente MCP de verdade enxerga as ferramentas. Também mostra que o "manual" que o modelo lê é nome, type hints e docstring, e nunca o corpo da função. Uma docstring vaga ou com exemplo errado (como "laptops" no plural) faria o modelo errar sem aparecer erro nenhum.

A URL é http://localhost:8000/mcp porque o script roda no meu PC e a porta 8000 do contêiner foi ligada à do PC pelo -p. Quando o backend também rodar dentro de um contêiner, localhost passa a significar "o próprio contêiner do backend", então a URL será o nome do serviço no docker compose (algo como http://mcp-server:8000/mcp). Ainda preciso testar isso no compose, inclusive se a proteção de DNS rebinding do MCP aceita esse Host.

Erro que passou por mim: a aba do VS Code ficou com a versão antiga do arquivo (com os TODOs) enquanto o arquivo no disco já estava completo, o editor mostrou erro vermelho e, ao salvar, a versão antiga sobrescreveu a nova e o código se perdeu. Lição: quando o arquivo muda por fora, usar Arquivo → Reverter Arquivo (ou fechar a aba sem salvar) antes de qualquer Ctrl+S, e conferir o disco com wc -l ou git diff.

Trecho pedido: o código de listar_ferramentas.py foi escrito pelo Claude a meu pedido (depois de eu não conseguir completar os TODOs sozinho) e entra na lista "trechos pedidos prontos" do README. Esta seção também foi escrita pelo Claude a meu pedido.