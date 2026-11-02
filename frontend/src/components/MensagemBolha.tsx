import { useEffect, useState } from 'react'
import type { Mensagem } from '../types'
import { ItensTabela } from './ItensTabela'

// Efeito de "digitando", como nos chats de IA: revela o texto aos poucos.
function useDigitacao(texto: string, ativo: boolean) {
  const [quantos, setQuantos] = useState(ativo ? 0 : texto.length)

  useEffect(() => {
    if (!ativo) return
    const id = setInterval(() => {
      setQuantos((atual) => {
        if (atual >= texto.length) {
          clearInterval(id)
          return atual
        }
        return atual + 2
      })
    }, 18)
    return () => clearInterval(id)
  }, [texto, ativo])

  return {
    visivel: texto.slice(0, quantos),
    concluido: quantos >= texto.length,
  }
}

interface Props {
  mensagem: Mensagem
  aoCrescer: () => void
}

export function MensagemBolha({ mensagem, aoCrescer }: Props) {
  const ehUsuario = mensagem.papel === 'usuario'
  const { visivel, concluido } = useDigitacao(
    mensagem.texto,
    Boolean(mensagem.animar),
  )

  useEffect(() => {
    aoCrescer()
  }, [visivel, concluido, aoCrescer])

  if (ehUsuario) {
    return (
      <div className="linha linha-usuario">
        <div className="bolha-usuario">{mensagem.texto}</div>
      </div>
    )
  }

  const temItens = Boolean(mensagem.itens && mensagem.itens.length > 0)

  return (
    <div className="linha linha-assistente">
      <div className="avatar" aria-hidden="true">
        AC
      </div>
      <div className="conteudo">
        <p className={mensagem.erro ? 'texto texto-erro' : 'texto'}>
          {visivel}
          {!concluido && <span className="cursor" aria-hidden="true" />}
        </p>
        {concluido && temItens && (
          <ItensTabela itens={mensagem.itens!} total={mensagem.total ?? 0} />
        )}
      </div>
    </div>
  )
}

export function Pensando() {
  return (
    <div className="linha linha-assistente" role="status" aria-label="Pensando">
      <div className="avatar" aria-hidden="true">
        AC
      </div>
      <div className="conteudo">
        <div className="pontos" aria-hidden="true">
          <span />
          <span />
          <span />
        </div>
      </div>
    </div>
  )
}
