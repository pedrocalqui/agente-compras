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

## PostgreSQL e o db/init.sql

Postgres e PostgreSQL são o mesmo programa: PostgreSQL é o nome oficial e Postgres é o apelido. SQL é outra coisa, é a linguagem dos pedidos (CREATE TABLE, INSERT, SELECT) que o Postgres entende. Uma tabela é uma planilha com colunas fixas e tipadas: o banco recusa um texto numa coluna de número. Cada coluna se escreve como nome, tipo e regras, separadas por vírgula, e a última coluna da tabela não leva vírgula.

Decisão: salvar a requisição em duas tabelas, como uma nota fiscal. A requisicoes é o cabeçalho (id, pedido com o texto do usuário, total, criado_em) e a itens_requisicao são as linhas (id, requisicao_id, produto_id, titulo, preco, quantidade). A coluna requisicao_id é uma chave estrangeira (REFERENCES requisicoes(id)): diz que o item pertence àquele pedido e que o pedido precisa existir. Por isso a requisicoes vem antes no arquivo, já que a outra aponta para ela. Trade-off: são duas tabelas em vez de uma, mas um pedido com vários itens cabe sem repetir o cabeçalho.

Tipos escolhidos: SERIAL PRIMARY KEY para o id que o banco conta sozinho; NUMERIC(10, 2) para dinheiro (valor exato com 2 casas, ao contrário do decimal comum de ponto flutuante, em que 0.1 + 0.2 não dá exatamente 0.3); TIMESTAMP DEFAULT NOW() para o banco preencher a hora do pedido; NOT NULL onde o dado é obrigatório. Guardo titulo e preco no item, e não só o produto_id, porque o pedido registra o que foi comprado naquele momento: se a DummyJSON mudar o preço depois, o histórico não muda.

Como o init.sql roda: a imagem oficial do Postgres executa os arquivos da pasta /docker-entrypoint-initdb.d na primeira vez que o banco sobe, então quem rodar docker compose up recebe as tabelas prontas. Testei com um Postgres 16 descartável (docker run --rm, porta 5433, senha só do teste): o log mostrou "running /docker-entrypoint-initdb.d/init.sql" e dois CREATE TABLE sem erro. Inseri um pedido e um item e li de volta com JOIN (pedido 1, total 3600.50, 3 unidades a 1200.17). O banco recusou um item com requisicao_id 999 (violação da chave estrangeira) e um pedido sem texto (violação do NOT NULL), o que mostra que ele protege os dados sozinho.

Erros que cometi: vírgula sobrando na última coluna das duas tabelas; a coluna da chave estrangeira sem nome (escrevi só o tipo); e depois as peças da linha trocadas, com requisicoes(id) no começo e REFERENCES sozinho no fim. A regra que ficou: toda coluna é nome, tipo e regras, e o REFERENCES leva o destino logo depois.

Ainda não testado: o init.sql dentro do docker compose, e o backend gravando de verdade (isso vem com o FastAPI). Atenção: o init.sql só roda quando o volume do banco está vazio; se eu mudar o schema depois, preciso recriar o volume (docker compose down -v, que apaga os dados e só faço com cuidado).

Trecho pedido: esta seção foi escrita pelo Claude a meu pedido e entra na lista "trechos pedidos prontos" do README. As colunas do init.sql eu escrevi, com correções apontadas na revisão.

## docker compose: banco e servidor MCP juntos

Até aqui eu ligava cada caixa com um docker run longo. O docker-compose.yml é a lista de pedidos: descreve todas as caixas (serviços) num arquivo só, e docker compose up liga tudo de uma vez. Para o case são 4 peças, então isso é o que permite ao avaliador rodar o projeto com um comando. Conferi a versão instalada (Docker Compose v5.1.3): nela não se escreve a linha version: do topo, que é obsoleta. O arquivo é YAML, e a indentação (2 espaços, nunca Tab) é o que diz a quem cada linha pertence.

Por enquanto são dois serviços. O mcp-server usa build: ./mcp-server (o Dockerfile que escrevi) e publica a porta 8000. O db usa a imagem postgres:16 (a mesma do teste), com POSTGRES_USER, POSTGRES_PASSWORD e POSTGRES_DB em environment, o init.sql ligado a /docker-entrypoint-initdb.d/init.sql e um volume nomeado, db_dados, em /var/lib/postgresql/data. O volume é o armário do Docker que guarda os dados do banco mesmo que o contêiner seja apagado. O db não tem ports: quem vai falar com o banco são os outros contêineres, pela rede interna, então não precisa abrir porta no meu PC.

Decisão: usuário e senha simples, escritos direto no compose (compras / compras_dev), porque o banco só existe localmente. Trade-off: uma senha no repositório é uma má prática em produção; mais para frente posso mover para o .env. A chave da OpenRouter nunca vai no compose.

O compose cria uma rede interna em que cada serviço é achado pelo nome. Por isso o backend vai falar com http://mcp-server:8000/mcp, e não com localhost (dentro do contêiner do backend, localhost seria ele mesmo). Testei: de um contêiner à parte, ligado à rede agente-compras_default, o cliente MCP usou o endereço http://mcp-server:8000/mcp e listou buscar_produtos e detalhar_produto. A proteção de DNS rebinding do MCP não bloqueou o nome mcp-server.

O que vi na prática ao subir com docker compose up -d --build: o build da imagem, a rede e o volume criados, os dois serviços ligados, o log do banco com "running /docker-entrypoint-initdb.d/init.sql" e dois CREATE TABLE, e as duas tabelas listadas com \dt (dono compras). Havia um contêiner de teste antigo ocupando a porta 8000, que precisou ser parado antes.

Erros que cometi no arquivo: nomes de serviço colados na margem (sem os 2 espaços de recuo); environment escrito como uma lista separada por vírgulas, e não uma linha por variável no formato NOME: valor; depends-on com hífen e vazio (o certo seria depends_on, e o mcp-server nem depende do banco); postgressql com dois "s" no caminho do volume, erro silencioso, porque o arquivo seria aceito mas os dados não ficariam guardados no volume; e dados: db_dados no lugar de declarar o volume com volumes: e db_dados: recuado. Também deixei a aba do VS Code com uma versão antiga do arquivo, e ela mostrou erros que já não existiam no disco.

Cuidados: docker compose down desliga tudo e mantém os dados; docker compose down -v apaga o volume e os dados do banco, então só uso se quiser recomeçar do zero. O init.sql só roda quando o volume está vazio: se eu mudar o schema, preciso recriar o volume.

Trecho pedido: o docker-compose.yml foi corrigido e escrito pelo Claude a meu pedido, depois que meus erros foram apontados na revisão, e entra na lista "trechos pedidos prontos" do README. Esta seção também foi escrita pelo Claude a meu pedido.

## FastAPI: as rotas /saude e /chat

A API do backend é o garçom do restaurante: o chat em React faz o pedido, o garçom leva até a cozinha (agente, LLM, banco) e volta com a resposta. Uma rota é um item do cardápio, formado por método e caminho: GET /saude (me mostre algo, sem enviar dados) e POST /chat (tome este pedido, que vem no corpo). O FastAPI transforma uma função Python em rota com um decorador (@app.get, @app.post) e converte o dict ou a ficha que a função devolve em JSON. O uvicorn é o programa que mantém o app ligado e escutando. Conferi as versões instaladas no venv do backend: fastapi 0.162.0 e uvicorn 0.54.0.

Decisão: o backend tem um venv próprio (backend/.venv) e um requirements.txt próprio, separados do mcp-server, porque cada peça do compose vai ter a sua imagem com as suas dependências. Em desenvolvimento, rodo o uvicorn na porta 8001 (uvicorn main:app --port 8001 --reload), porque a 8000 é do mcp-server no compose.

O Pydantic é o fiscal da portaria: eu descrevo uma ficha (class PedidoChat(BaseModel) com mensagem: str) e ele recusa, antes de a minha função rodar, qualquer pedido fora do formato. Testei: POST /chat com {"mensagem": "3 laptops"} devolveu 200 e a ficha; com {} devolveu 422, dizendo qual campo faltava (body, mensagem), sem eu escrever nenhuma linha para isso. A mesma ficha vale para a saída: se a minha resposta não tem todos os campos, o Pydantic a recusa e o cliente receberia 500.

Contrato do chat, que é uma decisão minha porque o React vai depender dele: entra PedidoChat (mensagem) e sai RespostaChat (resposta, itens e total), onde cada item é um ItemResposta (produto_id, titulo, preco, quantidade). Isso espelha o que o case pede: itens, quantidade, preço e total. Por enquanto a resposta é falsa (itens vazios e total 0.0), para eu montar o React em cima do contrato sem esperar o LLM. A ordem das classes importa: ItemResposta vem antes de RespostaChat, porque a segunda usa a primeira.

Erros que cometi: a função /saude guardou o dict numa variável e esqueceu o return, então devolveria null sem nenhuma mensagem de erro (erro silencioso); o requirements.txt foi escrito com = em vez de ==, o que o pip recusa e quebraria o docker build do backend mais à frente; o RespostaChat da rota /chat foi chamado só com resposta=, e o Pydantic reclamou de itens e total; e depois copiei os nomes do exemplo do professor (produtos e valor) em vez dos nomes da minha própria ficha (itens e total). Também fiz git add com o caminho errado, estando dentro de backend/, e corrigi o requirements.txt depois do git add, então o git ainda guardava a versão antiga (conferi com git show :arquivo antes do commit).

Ainda não feito: salvar a requisição no Postgres, ligar o LLM e o LangGraph à rota (a chave da OpenRouter fornecida pela empresa chegou com o teto de US$ 20 esgotado, 403, e estou esperando uma nova), e o backend no docker compose.

Trecho pedido: esta seção foi escrita pelo Claude a meu pedido e entra na lista "trechos pedidos prontos" do README. As classes e a rota /chat eu escrevi, com correções apontadas na revisão.

## Python e Postgres: psycopg e salvar_requisicao

Para o backend falar com o banco por código eu uso um driver, o psycopg (versão 3.3.6, com [binary], que traz o que o Windows precisa). O fluxo é o de uma ligação: conectar (psycopg.connect), executar (conexao.execute), confirmar (commit) e desligar. Dentro de um bloco with psycopg.connect(...) as conexao, a conexão confirma tudo e fecha sozinha ao sair sem erro; se acontecer uma exceção no meio, ele desfaz tudo (rollback). Por isso o cabeçalho e os itens ficam no mesmo bloco: um pedido nunca fica gravado pela metade.

Segurança: os valores nunca entram no SQL com f-string. Uso %s no lugar e passo os valores numa tupla à parte, e o psycopg trata o texto. Senão um texto malicioso digitado pelo usuário viraria comando (SQL injection). O INSERT do cabeçalho usa RETURNING id, que devolve o id gerado; com .fetchone() pego a linha (uma tupla) e [0] é o id, que uso como requisicao_id dos itens.

Decisões: a conexão vem de DATABASE_URL, lida de uma variável de ambiente com um valor padrão para o PC (postgresql://compras:compras_dev@localhost:5433/compras). No compose a variável apontará para o serviço db na porta 5432. Para o backend rodar no meu PC em desenvolvimento, abri a porta do banco no compose (ports: "5433:5432"); uso 5433 para não conflitar com um Postgres instalado no PC. Recriar só o db com docker compose up -d preservou os dados, porque o volume db_dados não foi tocado (sem -v).

Testes reais: chamei salvar_requisicao com 2 itens e li de volta com JOIN (id 1, total 3200.84, os dois itens com preço e quantidade certos). Com um item sem a chave titulo houve KeyError e a tabela requisicoes ficou com o mesmo número de linhas antes e depois, o que prova o rollback. Depois liguei a função ao POST /chat: uma chamada HTTP devolveu 200 com "requisição 3", a linha apareceu na tabela requisicoes, e sem o campo mensagem o Pydantic devolveu 422 antes de gravar qualquer coisa. Apaguei só as linhas de teste. O banco devolve os valores de dinheiro como Decimal (o NUMERIC exato) e o Pydantic converte para float na resposta. O id não volta a ser reutilizado: o Postgres só incrementa, então o primeiro pedido real não será necessariamente o 1.

Erros que passaram por mim: o psycopg não estava instalado no venv do backend e o requirements.txt não tinha a linha dele, o que quebraria o docker build do backend só mais tarde; e apareceu no banco.py a linha from banco import salvar_requisicao (provavelmente um auto-import do editor), que fazia o arquivo importar a si mesmo. O resultado foi um import circular (ImportError: cannot import name ... most likely due to a circular import), o uvicorn nem subia e o teste HTTP voltou sem resposta. Lição: um arquivo nunca importa de si mesmo, e uma sugestão automática do editor não deve ser aceita sem ler.

Ainda não feito: o /chat grava [] e 0.0 porque o agente que monta os itens ainda não existe (depende do LLM, esperando a chave nova da empresa), e o backend ainda não está no docker compose, onde DATABASE_URL terá de apontar para db:5432.

Trecho pedido: o banco.py, as mudanças no main.py (import e chamada de salvar_requisicao), a linha do psycopg no requirements.txt e a porta do banco no docker-compose.yml foram escritos pelo Claude a meu pedido e entram na lista "trechos pedidos prontos" do README. Esta seção também foi escrita pelo Claude a meu pedido.

## Front-end em React e as 4 peças no docker compose

O front-end é uma tela de chat em React com TypeScript, montada com o Vite. React divide a tela em componentes (peças reutilizáveis: a caixa de texto, a mensagem, a tabela de itens) e usa estado (useState) como memória da tela: quando a lista de mensagens muda, a tela se redesenha sozinha. O fetch envia o POST para o backend, e o TypeScript descreve o formato do JSON em src/types.ts, espelhando as fichas do Pydantic (PedidoChat, ItemResposta, RespostaChat): o contrato está escrito nos dois lados. A tela mostra a mensagem do usuário, um indicador de "pensando", a resposta digitada aos poucos, a tabela com itens, quantidade, preço e total, e erros em vermelho.

Decisão: o React sempre chama o endereço relativo /api/chat. Em desenvolvimento, o Vite (vite.config.ts) repassa /api para o backend em localhost:8001 e remove o prefixo; no compose, o nginx faz o mesmo. Assim o navegador fala com uma origem só e não existe problema de CORS, e o mesmo código serve nos dois ambientes. Trade-off: o nginx precisa saber o nome do backend, mas isso fica em um arquivo (nginx.conf).

O Dockerfile do front tem duas etapas: a primeira (node:24-alpine) instala as dependências com npm ci e compila o React; a segunda (nginx:alpine) só recebe os arquivos prontos e serve. A imagem final não leva o Node nem o node_modules (94 MB). O nginx usa resolver 127.0.0.11 (o DNS interno do Docker) e o nome backend:8000, e rotas desconhecidas voltam ao index.html, como um app de página única precisa. O backend ganhou um Dockerfile parecido com o do mcp-server, com a diferença de que sobe o uvicorn com --host 0.0.0.0 --port 8000 (sem o host 0.0.0.0 só aceitaria conexões de dentro da própria caixa, o mesmo motivo do FastMCP).

O compose agora tem as 4 peças: db, mcp-server, backend e frontend. O backend recebe DATABASE_URL apontando para db:5432 (dentro do compose o banco é achado pelo nome do serviço, não por localhost) e depende do db; o frontend depende do backend. Portas no PC: 3000 (a tela), 8001 (backend, porque a 8000 é do mcp-server), 8000 (mcp-server) e 5433 (banco, só para desenvolvimento).

Testes reais com docker compose up -d --build: os 4 serviços ficaram Up; http://localhost:3000 devolveu a página; POST /api/chat pelo nginx devolveu 200 com "requisição 6" e a linha apareceu em requisicoes (percurso completo: nginx, backend, Postgres); sem mensagem devolveu 422; e o cliente MCP ainda listou buscar_produtos e detalhar_produto. Apaguei as linhas de teste do banco. No Chrome, na versão de desenvolvimento, testei o envio e o erro com o backend desligado (a mensagem ficou em vermelho).

Ainda não feito: o backend ainda não fala com o servidor MCP nem com o LLM (a resposta é falsa, itens vazios e total 0.0), então a tabela de itens da tela ainda não foi vista com dados reais; a chave da OpenRouter da empresa chegou com o teto de US$ 20 esgotado e depende de uma nova. Também falta o README com a lista de trechos pedidos, o teste de fogo (clonar do zero e rodar docker compose up) e o .zip com a pasta .git.

Trecho pedido: a tela em React (tudo em frontend/), o Dockerfile e o nginx.conf do front, o Dockerfile e o .dockerignore do backend e a edição do docker-compose.yml foram escritos pelo Claude a meu pedido (no front, eu deleguei o front-end inteiro) e entram na lista "trechos pedidos prontos" do README. Esta seção também foi escrita pelo Claude a meu pedido.
## LangGraph: o agente com ator falso e o servidor MCP

O LangGraph desenha o agente como um mapa: nós (caixinhas que fazem uma tarefa) ligados por arestas (setas). O meu mapa tem dois nós, o "ator" (quem pensa) e as "ferramentas" (quem executa o que o ator pediu). Depois de cada ferramenta a seta volta ao ator, e uma função chamada tools_condition decide o caminho: se o ator pediu uma ferramenta, vai para as ferramentas; se não, o grafo termina. O langchain-mcp-adapters é o tradutor que transforma as ferramentas do servidor MCP no formato que o LangGraph entende (MultiServerMCPClient, com get_tools()), e o langchain-openai é o telefone para o LLM, que também serve para a OpenRouter. Versões instaladas no venv do backend: langgraph 1.2.19, langchain-mcp-adapters 0.3.2 e langchain-openai 1.7.3, as mesmas que o Claude testou antes num venv descartável.

Decisão: como a chave da OpenRouter está esgotada, o nó "ator" é um dublê, o ator_falso. Na primeira vez ele pede a ferramenta buscar_produtos com o termo "laptop"; quando já existe a resposta da ferramenta, ele dá uma resposta final fixa. Assim eu provo que a tubulação toda funciona (grafo, MCP, rota) sem gastar nenhuma chamada ao LLM. A função montar_agente recebe o ator como parâmetro, então trocar o dublê pelo ChatOpenAI depois não muda o resto do grafo. O endereço do MCP vem da variável MCP_URL (padrão http://localhost:8000/mcp; no compose é http://mcp-server:8000/mcp). Por enquanto o grafo é montado de novo a cada pedido: é simples e funciona, e otimizar fica para depois, se sobrar tempo.

A rota /chat virou async def, porque falar com o MCP e com o LLM são esperas de rede: com await, o servidor atende outras requisições enquanto espera, como um garçom que não fica parado na cozinha. Ela monta o agente, chama ainvoke com a mensagem do pedido, pega o .content da última mensagem e grava a requisição no Postgres. Os campos itens e total continuam [] e 0.0, porque converter o resultado das ferramentas em itens e total é a próxima etapa.

Para o compose, o backend ganhou MCP_URL, env_file apontando para o .env (assim a chave entra no contêiner sem ir para o git) e depends_on também do mcp-server. O Claude avisou, antes do build, que o Dockerfile do backend copiava só main.py e banco.py: sem acrescentar o agente.py o contêiner cairia com ModuleNotFoundError. Anotei um cuidado para o README: o env_file faz o compose falhar se o .env não existir, e num clone limpo ele não existe (está no .gitignore), então o README precisa mandar copiar o .env.example antes do docker compose up.

Testes reais: primeiro rodei o teste_agente.py contra o servidor MCP local e a saída foi human, ai (pedido de ferramenta), tool (o MacBook Pro 14 Inch, id 78, US$ 1999.99, com os cinco campos) e ai (resposta final do ator falso). Depois, com docker compose up -d --build, os 4 serviços ficaram Up e o POST /api/chat pelo nginx devolveu a resposta do ator falso com "requisição 9", itens vazios e total 0. A linha apareceu em requisicoes, e o log do mcp-server mostrou um CallToolRequest, o que prova que o agente chamou a ferramenta de verdade. Apaguei as 3 linhas de teste que sobraram no banco (conferi: requisicoes e itens_requisicao ficaram com 0 linhas). Observação aberta: o log do MCP mostra um traceback "Error in standalone SSE writer / ClosedResourceError" logo depois de cada DELETE /mcp. A leitura do Claude é que o cliente fecha a sessão enquanto o servidor ainda tinha um canal de eventos aberto, mas isso é uma interpretação, não um fato provado; as respostas deram 200, então não bloqueia, e fica para olhar depois.

Erros que cometi: instalei os três pacotes no venv errado. O prompt mostrava (.venv), mas era o venv do mcp-server, que eu tinha ativado antes e continuou ativo quando entrei na pasta backend; o pip só denunciou isso nas linhas "Requirement already satisfied ... mcp-server\.venv". Lição: o (.venv) do prompt não diz qual venv é; conferir com python -c "import sys; print(sys.prefix)". Também digitei o caminho backend\.venv\Scripts\python estando dentro de backend, e fiz git add com o caminho backend/... estando dentro de backend, de novo. E o curl.exe falhou no PowerShell 5.1 com "JSON decode error": o PowerShell remove as aspas duplas ao passar o texto para o programa, e o backend recebeu {mensagem:preciso de laptops}. A solução foi usar o Invoke-RestMethod com um dicionário e ConvertTo-Json.

Ainda não feito: trocar o ator falso pelo ChatOpenAI (depende da chave nova), converter o resultado das ferramentas em itens e total, e ver a tabela do front com dados reais.

Trecho pedido: requirements.txt (três linhas do LangChain), agente.py, teste_agente.py, a rota /chat com o agente no main.py, a linha do COPY no backend/Dockerfile e os ajustes do backend no docker-compose.yml foram escritos pelo Claude a meu pedido e entram na lista "trechos pedidos prontos" do README. Esta seção também foi escrita pelo Claude a meu pedido.

## O LLM de verdade: ator, saída estruturada e falhas

A chave da empresa continuou esgotada e o recrutador ainda não respondeu, então criei uma chave própria na OpenRouter (com um pouco de crédito) e a coloquei no .env, sem colar a chave em nenhum chat e sem commitar. O teste_llm.py fez 1 chamada: status 200, o modelo openai/gpt-4o-mini respondeu "Olá! Como você está hoje?" e a chamada custou US$ 0,00000645. A partir daí, a regra de no máximo 10 chamadas por rodada de teste passou a valer de verdade, porque agora cada chamada gasta dinheiro meu.

O ator falso foi trocado por um ator real dentro de montar_agente. O ChatOpenAI aponta para a OpenRouter (base_url https://openrouter.ai/api/v1) e recebe .bind_tools(ferramentas), que entrega ao modelo o "cardápio" das ferramentas MCP (nome, descrição e parâmetros, tirados da docstring e dos type hints do server.py). O LLM não executa a ferramenta: ele devolve um bilhete ("chame buscar_produtos com laptop") e o ToolNode executa. Antes de cada pedido o modelo lê uma INSTRUCAO com as regras: responder em português, buscar com UMA palavra no singular (a DummyJSON não aceita plural, descoberta minha), nunca inventar produto, preço, estoque ou id, respeitar quantidade e orçamento, e dizer o que falta quando nada atende. Usei temperature=0 porque preço e quantidade não pedem criatividade.

Texto livre não serve para a tabela do front, então fiz uma segunda chamada com saída estruturada (with_structured_output): o modelo preenche uma ficha Pydantic (Escolhas, com a resposta e uma lista de Escolha com produto_id e quantidade). A divisão é a regra do "não inventar": o modelo só escolhe id e quantidade; o código acha título e preço no dicionário que produtos_das_ferramentas montou com o que o MCP devolveu, e calcula o total. Decisão minha: se o modelo citar um id que as ferramentas nunca devolveram, o item é descartado (e quantidade menor que 1 também) e o resto segue, em vez de recusar o pedido inteiro. Mesmo que o modelo erre a conta ou invente um preço, isso não chega à resposta.

Testes reais. Sem gastar LLM, troquei o modelo por um dublê e conferi a lógica: com 2×1399.99 + 1×1099.99 o total deu 3899.97; um id inventado (999) foi descartado; "nada atende" deu itens vazios e total 0; quantidade 0 foi descartada. Com o modelo real, "2 laptops de até US$ 1.500 cada" fez o agente buscar os laptops, pedir os detalhes dos ids 80, 81 e 82, e a extração escolheu o Huawei Matebook X Pro e o Lenovo Yoga 920 (1 de cada, total 2499.98, que bate com 1399.99 + 1099.99). Os dois laptops acima de US$ 1.500 (ids 78 e 79) ficaram de fora. Observei que o modelo repete chamadas (pede os detalhes de produtos que a busca já trouxe), o que custa um pouco mais; deixei assim. Também notei que o modelo chegou a escrever "quantidade disponível" (o estoque) em vez da quantidade pedida, e por isso a instrução da extração diz que quantidade é a PEDIDA. Interpretei "2 laptops de até US$ 1.500 cada" como 2 laptops no total, um de cada modelo; outra leitura seria 2 unidades do mesmo modelo, e a resposta diz o que foi escolhido.

No Docker (docker compose up -d --build), os 4 serviços ficaram Up e o contêiner enxergou as 4 variáveis (conferi só se estavam definidas, sem imprimir valores). O POST /api/chat pelo nginx devolveu os dois itens e o total 2499.98, e no banco a requisição 10 tinha total 2499.98 e 2 linhas em itens_requisicao, ligadas pela chave estrangeira. O pedido "Quero 5 mouses para o escritório" devolveu "Não encontrei nenhum mouse disponível no catálogo", itens vazios e total 0.0; no banco, a requisição 11 ficou com 0 itens. Esse é o caso mais importante do "não pode inventar": três travas (a instrução, o preço só vir das ferramentas e o total calculado pelo código).

Falhas. Se o LLM ou o MCP falham (chave sem crédito, rede), a rota /chat devolvia um 500 sem explicação. Agora o agente e o banco ficam em blocos try separados: a resposta é um 500 com uma mensagem clara em detail, e o erro técnico vai só para o log (logger.exception). Usei 500 de propósito, porque o front trata 502, 503 e 504 como "o backend está fora do ar"; o api.ts agora lê o detail e mostra a mensagem. Testei com dublês: tudo certo deu 200; agente quebrando deu 500 com "Não consegui consultar o agente de compras agora"; banco quebrando deu 500 com "Encontrei os itens, mas não consegui salvar a requisição no banco".

Erros que passaram: o curl.exe no PowerShell 5.1 falhou com "JSON decode error" porque o PowerShell remove as aspas duplas, e depois o Invoke-RestMethod falhou com "There was an error parsing the body" quando o pedido tinha acento ("até"): o PowerShell 5.1 manda o texto em uma codificação que não é UTF-8. Provei isso sem gastar LLM, mandando um corpo com acento e sem o campo mensagem: o texto direto deu 400 e os bytes UTF-8 deram 422. A solução é mandar o corpo em bytes UTF-8 (e os acentos "Ã§Ã£" que aparecem na minha tela são só o PowerShell exibindo errado; no banco e no navegador estão certos). O navegador envia UTF-8, então o front não tem esse problema.

Ainda não feito: ver a tabela do front com dados reais no navegador, e uma suíte automatizada de testes para o backend (hoje são scripts e testes manuais).

Trecho pedido: o atualizado agente.py (ator real, criar_modelo, Escolha, Escolhas, INSTRUCAO_EXTRACAO e extrair_itens), a rota /chat com o agente e o tratamento de falhas, a mudança no api.ts e esta seção foram escritos pelo Claude a meu pedido e entram na lista "trechos pedidos prontos" do README. Esta seção também foi escrita pelo Claude a meu pedido.
