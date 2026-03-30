/**
 * Redux Toolkit intenta advertir cuando una acción o un payload contienen
 * datos no serializables. En esta app algunos thunks dependen de respuestas o
 * errores provenientes de librerías externas y esos objetos pueden incluir
 * referencias que disparan warnings ruidosos en desarrollo.
 *
 * Centralizamos la lista aquí para evitar dos problemas:
 * 1. dejar strings "sueltos" dentro de `store/index.ts`,
 * 2. crear ciclos de tipos si el store intenta importar los thunks, ya que los
 *    thunks dependen a su vez del tipo `RootState`.
 */
const CART_ASYNC_ACTIONS = [
  'cart/fetchCart',
  'cart/addItem',
  'cart/updateItem',
  'cart/removeItem',
  'cart/calculatePrices',
  'cart/checkout',
  'cart/clearCart',
] as const;

const ORDERS_ASYNC_ACTIONS = [
  'orders/fetchOrders',
  'orders/fetchStatuses',
  'orders/fetchOrder',
  'orders/fetchTimeline',
  'orders/createOrder',
  'orders/payOrder',
  'orders/shipOrder',
  'orders/cancelOrder',
] as const;

const PAYMENT_ASYNC_ACTIONS = ['payment/processPayment'] as const;

const ALL_ASYNC_ACTIONS = [
  ...CART_ASYNC_ACTIONS,
  ...ORDERS_ASYNC_ACTIONS,
  ...PAYMENT_ASYNC_ACTIONS,
] as const;

export const SERIALIZABLE_IGNORED_ACTIONS = ALL_ASYNC_ACTIONS.flatMap((type) => [
  `${type}/pending`,
  `${type}/fulfilled`,
  `${type}/rejected`,
]);
