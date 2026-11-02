import type { ItemResposta } from '../types'

const dinheiro = new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
})

interface Props {
  itens: ItemResposta[]
  total: number
}

export function ItensTabela({ itens, total }: Props) {
  return (
    <div className="tabela-wrap">
      <table className="tabela">
        <thead>
          <tr>
            <th>Produto</th>
            <th className="num">Qtd.</th>
            <th className="num">Preço</th>
            <th className="num">Subtotal</th>
          </tr>
        </thead>
        <tbody>
          {itens.map((item) => (
            <tr key={item.produto_id}>
              <td>{item.titulo}</td>
              <td className="num">{item.quantidade}</td>
              <td className="num">{dinheiro.format(item.preco)}</td>
              <td className="num">
                {dinheiro.format(item.preco * item.quantidade)}
              </td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <td colSpan={3}>Total</td>
            <td className="num">{dinheiro.format(total)}</td>
          </tr>
        </tfoot>
      </table>
    </div>
  )
}
