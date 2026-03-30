import { formatOrderMoney } from '../../../shared/utils';

export type OrderItemModel = {
  name: string;
  sku: string;
  qty: number;
  unitPrice: number;
  subtotal: number;
};

type OrderItemsTableProps = {
  items: OrderItemModel[];
  currency: string;
};

const OrderItemsTable = ({ items, currency }: OrderItemsTableProps) => {
  return (
    <div className="surface overflow-hidden p-0">
      <div className="border-b border-line px-6 py-5">
        <p className="eyebrow">Items</p>
        <h3 className="mt-2 text-xl font-semibold text-ink">Resumen de productos.</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-[#ece4d8]">
          <thead className="bg-[#fbf7f0]">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-semibold uppercase tracking-[0.18em] text-[#7d7064]">
                Producto
              </th>
              <th className="px-3 py-4 text-left text-xs font-semibold uppercase tracking-[0.18em] text-[#7d7064]">
                SKU
              </th>
              <th className="px-3 py-4 text-right text-xs font-semibold uppercase tracking-[0.18em] text-[#7d7064]">
                Cantidad
              </th>
              <th className="px-3 py-4 text-right text-xs font-semibold uppercase tracking-[0.18em] text-[#7d7064]">
                Precio unit.
              </th>
              <th className="px-6 py-4 text-right text-xs font-semibold uppercase tracking-[0.18em] text-[#7d7064]">
                Subtotal
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#f0e8dc] bg-white">
            {items.map((item, idx) => (
              <tr key={`${item.sku}-${idx}`}>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-ink">
                  {item.name}
                </td>
                <td className="px-3 py-4 whitespace-nowrap text-sm text-slate-500">{item.sku}</td>
                <td className="px-3 py-4 whitespace-nowrap text-right text-sm text-slate-500">
                  {item.qty}
                </td>
                <td className="px-3 py-4 whitespace-nowrap text-right text-sm text-slate-500">
                  {formatOrderMoney(item.unitPrice, currency)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium text-ink">
                  {formatOrderMoney(item.subtotal, currency)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default OrderItemsTable;
