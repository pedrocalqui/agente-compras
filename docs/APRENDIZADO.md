# Aprendizado .gitignore e .env.example

Um segredo no histórico é perigoso pois qualquer um que tenha acesso ao .zip pode ver o histórico e aquela Chave API que já foi commitada, o jeito seria reescrever o histórico do repositório, para remover o .env de todos os commits em que aquela Chave API apareceu. O papel do .gitignore é prevenir, impedindo que o .env entre no commit.

.env.example é o molde, com mesmos nomes de variáveis, com valores falsos e vai para o git. Já o .env guarda segredos, como a chave API, se ele for commitado, a chave fica pública para sempre no histórico, mesmo que vc apague depois. Por isso .env entra no .gitignore.