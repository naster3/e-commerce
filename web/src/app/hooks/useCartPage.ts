import { useMemo } from 'react';
import { useLocation } from 'react-router-dom';
import type { CartApiItem, DisplayCartItem, MoneyLike } from '../../components/cart/types';
import { calculateTotals } from '../../shared/utils';
import { useCart } from './useCart';

const SHIPPING_FEE = 250;
const FREE_SHIPPING_THRESHOLD = 3500;

const moneyAmount = (value: MoneyLike) => {
  const candidate =
    value && typeof value === 'object' && 'amount' in value ? value.amount : value;
  const num = Number(candidate);
  return Number.isFinite(num) ? num : 0;
};

const upsell = {
  _id: 'upsell-jacket',
  slug: 'nova-light-jacket',
  name: 'NOVA Light Jacket',
  price: 2190,
  image: '/placeholder.svg',
};

const useCartPage = () => {
  const location = useLocation();
  const { items, updateQuantity, removeItem, clearCart, addItem } = useCart();
  const isCommerceRoute = location.pathname.startsWith('/commerce');
  const shopPath = isCommerceRoute ? '/commerce/shop' : '/catalogo';
  const checkoutPath = isCommerceRoute ? '/commerce/checkout' : '/checkout';

  const displayItems = useMemo<DisplayCartItem[]>(() => {
    const source = (Array.isArray(items) ? items : []) as CartApiItem[];
    return source.map((item, index) => {
      const metadata = item.metadata || {};
      const size = typeof metadata.size === 'string' ? metadata.size : null;
      const color = typeof metadata.color === 'string' ? metadata.color : null;
      const image = typeof metadata.image === 'string' ? metadata.image : '/placeholder.svg';
      const id = String(item.id || item.sku || `item-${index}`);
      return {
        key: id,
        id,
        name: String(item.name || item.sku || 'Producto'),
        qty: Math.max(1, Number(item.qty || 1)),
        price: moneyAmount(item.unit_price),
        image,
        size,
        color,
      };
    });
  }, [items]);

  const totals = useMemo(() => {
    const base = calculateTotals(displayItems);
    const shipping =
      base.subtotal >= FREE_SHIPPING_THRESHOLD || base.subtotal === 0 ? 0 : SHIPPING_FEE;
    return {
      ...base,
      shipping,
      grandTotal: base.total + shipping,
      missingForFreeShipping: Math.max(0, FREE_SHIPPING_THRESHOLD - base.subtotal),
    };
  }, [displayItems]);

  return {
    addItem,
    checkoutPath,
    clearCart,
    displayItems,
    removeItem,
    shopPath,
    totals,
    updateQuantity,
    upsell,
  };
};

export default useCartPage;
