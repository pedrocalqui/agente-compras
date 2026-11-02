import type { PedidoChat, RespostaChat } from './types'

export async function enviarMensagem(mensagem: string): Promise<RespostaChat> {
  const pedido: PedidoChat = { mensagem }

  const resposta = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(pedido),
  })

  if (!resposta.ok) {
    // 502, 503 e 504: o servidor da frente não alcançou o backend
    if ([502, 503, 504].includes(resposta.status)) {
      throw new Error(
        'Não consegui falar com o servidor. Confira se o backend está no ar.',
      )
    }
    throw new Error(`O servidor respondeu com o status ${resposta.status}.`)
  }

  return (await resposta.json()) as RespostaChat
}
