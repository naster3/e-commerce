export const TAX_ENABLED = true;
export const TAX_RATE = 0.18;

const currencyFormatter = new Intl.NumberFormat('es-DO', {
  style: 'currency',
  currency: 'DOP',
  maximumFractionDigits: 0,
});

export const formatCurrency = (value: number | null | undefined): string =>
  currencyFormatter.format(value || 0);

type CartMoneyItem = {
  price: number;
  qty: number;
};

export const calculateTotals = (items: CartMoneyItem[]) => {
  const subtotal = items.reduce((sum, item) => sum + item.price * item.qty, 0);
  const tax = TAX_ENABLED ? Math.round(subtotal * TAX_RATE) : 0;
  const total = subtotal + tax;
  return { subtotal, tax, total };
};
