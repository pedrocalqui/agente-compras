import { useRef, useState } from 'react'
import type { FormEvent, KeyboardEvent } from 'react'

interface Props {
  desabilitado: boolean
  aoEnviar: (texto: string) => void
}

export function CaixaDeTexto({ desabilitado, aoEnviar }: Props) {
  const [texto, setTexto] = useState('')
  const campoRef = useRef<HTMLTextAreaElement>(null)

  function ajustarAltura() {
    const campo = campoRef.current
    if (!campo) return
    campo.style.height = 'auto'
    campo.style.height = `${Math.min(campo.scrollHeight, 200)}px`
  }

  function enviar() {
    const limpo = texto.trim()
    if (!limpo || desabilitado) return
    aoEnviar(limpo)
    setTexto('')
    requestAnimationFrame(() => {
      if (campoRef.current) campoRef.current.style.height = 'auto'
    })
  }

  function aoSubmeter(evento: FormEvent) {
    evento.preventDefault()
    enviar()
  }

  function aoTeclar(evento: KeyboardEvent<HTMLTextAreaElement>) {
    // Enter envia; Shift+Enter quebra a linha
    if (evento.key === 'Enter' && !evento.shiftKey) {
      evento.preventDefault()
      enviar()
    }
  }

  const podeEnviar = texto.trim().length > 0 && !desabilitado

  return (
    <form className="caixa" onSubmit={aoSubmeter}>
      <textarea
        ref={campoRef}
        className="campo"
        rows={1}
        value={texto}
        placeholder="Descreva o que você precisa comprar..."
        aria-label="Mensagem"
        onChange={(e) => {
          setTexto(e.target.value)
          ajustarAltura()
        }}
        onKeyDown={aoTeclar}
      />
      <button
        type="submit"
        className="botao-enviar"
        disabled={!podeEnviar}
        aria-label="Enviar mensagem"
      >
        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
          <path
            d="M12 19V5M12 5l-6 6M12 5l6 6"
            fill="none"
            stroke="currentColor"
            strokeWidth="2.2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>
    </form>
  )
}
