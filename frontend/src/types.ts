// Contrato com o backend (espelha as fichas Pydantic de backend/main.py)

export interface PedidoChat {
  mensagem: string
}

export interface ItemResposta {
  produto_id: number
  titulo: string
  preco: number
  quantidade: number
}

export interface RespostaChat {
  resposta: string
  itens: ItemResposta[]
  total: number
}

// Modelo usado só na tela
export type Papel = 'usuario' | 'assistente'

export interface Mensagem {
  id: string
  papel: Papel
  texto: string
  itens?: ItemResposta[]
  total?: number
  erro?: boolean
  animar?: boolean
}
