export type Money = {
  amount: string;
  currency: string;
};

export type CartItem = Record<string, any>;

export type CartPayload = {
  id?: string | null;
  items?: CartItem[];
  subtotal?: Money;
  discount_total?: Money;
  tax_total?: Money;
  shipping_total?: Money;
  grand_total?: Money;
  status?: string;
  items_count?: number;
};

export type CartState = {
  cartId: string | null;
  items: CartItem[];
  subtotal: Money;
  discountTotal: Money;
  taxTotal: Money;
  shippingTotal: Money;
  grandTotal: Money;
  status: string;
  itemsCount: number;
  error: unknown | null;
};
