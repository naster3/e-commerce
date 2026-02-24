/**
 * hooks/index.js
 */

export * from './useProducts';
export { useCart } from './useCart';
export { useOrders } from './useOrders';
export { useOrder } from './useOrder';
// Si decides usar Zustand para ordenes, puedes exportarlo aquí también 
// o mantenerlo separado según tu preferencia.
// export { default as useOrders } from '../store/useOrdersStore';
