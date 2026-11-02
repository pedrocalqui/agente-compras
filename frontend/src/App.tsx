import { useCallback, useEffect, useRef, useState } from 'react'
import './App.css'
import { enviarMensagem } from './api'
import { CaixaDeTexto } from './components/CaixaDeTexto'
import { MensagemBolha, Pensando } from './components/MensagemBolha'
import type { Mensagem } from './types'

const SUGESTOES = [
  '3 laptops para o time de vendas, até US$ 2.000 cada',
  'Preciso de 2 smartphones por até US$ 800 cada',
  'Quero 5 mouses para o escritório',
]

function novoId() {
  return crypto.randomUUID()
}

export default function App() {
  const [mensagens, setMensagens] = useState<Mensagem[]>([])
  const [carregando, setCarregando] = useState(false)
  const fimRef = useRef<HTMLDivElement>(null)

  const rolarParaOFim = useCallback(() => {
    fimRef.current?.scrollIntoView({ block: 'end' })
  }, [])

  useEffect(() => {
    rolarParaOFim()
  }, [mensagens, carregando, rolarParaOFim])

  async function enviar(texto: string) {
    setMensagens((atuais) => [
      ...atuais,
      { id: novoId(), papel: 'usuario', texto },
    ])
    setCarregando(true)

    try {
      const resposta = await enviarMensagem(texto)
      setMensagens((atuais) => [
        ...atuais,
        {
          id: novoId(),
          papel: 'assistente',
          texto: resposta.resposta,
          itens: resposta.itens,
          total: resposta.total,
          animar: true,
        },
      ])
    } catch (erro) {
      const detalhe =
        erro instanceof TypeError
          ? 'Não consegui falar com o servidor. Confira se o backend está no ar.'
          : erro instanceof Error
            ? erro.message
            : 'Algo deu errado.'
      setMensagens((atuais) => [
        ...atuais,
        {
          id: novoId(),
          papel: 'assistente',
          texto: detalhe,
          erro: true,
          animar: true,
        },
      ])
    } finally {
      setCarregando(false)
    }
  }

  function novaConversa() {
    if (carregando) return
    setMensagens([])
  }

  const vazio = mensagens.length === 0 && !carregando

  return (
    <div className="app">
      <aside className="lateral">
        <div className="marca">
          <span className="marca-logo">AC</span>
          <span>Agente de Compras</span>
        </div>
        <button
          type="button"
          className="botao-nova"
          onClick={novaConversa}
          disabled={carregando}
        >
          + Nova conversa
        </button>
        <p className="lateral-rodape">Catálogo de produtos: DummyJSON</p>
      </aside>

      <main className="principal">
        <header className="topo">
          <span className="marca-logo">AC</span>
          <span>Agente de Compras</span>
          <button
            type="button"
            className="botao-nova botao-nova-topo"
            onClick={novaConversa}
            disabled={carregando}
          >
            Nova
          </button>
        </header>

        <div className="rolagem">
          <div className="coluna" aria-live="polite">
            {vazio ? (
              <section className="vazio">
                <div className="vazio-logo">AC</div>
                <h1>Como posso ajudar nas suas compras?</h1>
                <p>
                  Descreva o que você precisa e eu busco no catálogo, com itens,
                  quantidade, preço e total.
                </p>
                <div className="sugestoes">
                  {SUGESTOES.map((sugestao) => (
                    <button
                      key={sugestao}
                      type="button"
                      className="sugestao"
                      onClick={() => enviar(sugestao)}
                    >
                      {sugestao}
                    </button>
                  ))}
                </div>
              </section>
            ) : (
              <>
                {mensagens.map((mensagem) => (
                  <MensagemBolha
                    key={mensagem.id}
                    mensagem={mensagem}
                    aoCrescer={rolarParaOFim}
                  />
                ))}
                {carregando && <Pensando />}
              </>
            )}
            <div ref={fimRef} />
          </div>
        </div>

        <div className="rodape">
          <div className="coluna">
            <CaixaDeTexto desabilitado={carregando} aoEnviar={enviar} />
            <p className="aviso">
              O agente só usa produtos do catálogo. Confira os valores antes de
              fechar a compra.
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}
