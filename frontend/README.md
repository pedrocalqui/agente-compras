# Frontend: chat do agente de compras

Tela de chat em React + TypeScript (Vite), no estilo dos chats de IA.
Envia o pedido do usuário para `POST /api/chat` e mostra a resposta com itens,
quantidade, preço e total.

## Estrutura

| Arquivo | Função |
|---|---|
| `src/types.ts` | contrato com o backend (espelha as fichas Pydantic) |
| `src/api.ts` | chamada `fetch` para `/api/chat` |
| `src/App.tsx` | tela, estado da conversa e envio |
| `src/components/CaixaDeTexto.tsx` | campo de texto (Enter envia, Shift+Enter quebra a linha) |
| `src/components/MensagemBolha.tsx` | mensagem, efeito de digitação e indicador "pensando" |
| `src/components/ItensTabela.tsx` | tabela de itens e total |

## Rodar em desenvolvimento

```
npm install
npm run dev
```

Abre em `http://localhost:5173`. O Vite repassa `/api/...` para o backend em
`http://localhost:8001` (ver `vite.config.ts`), então não há CORS.

## Em produção (docker compose)

O `Dockerfile` compila o React e o `nginx.conf` serve os arquivos, repassando
`/api/` para o serviço `backend` na rede do compose.

## Verificações

```
npm run lint
npm run build
```
