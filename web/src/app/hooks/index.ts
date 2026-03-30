/**
 * Punto único de exportación para los hooks públicos del frontend.
 *
 * La idea de este barrel es que otras capas de la app puedan importar desde
 * `app/hooks` sin necesitar conocer la estructura interna por dominio
 * (`cart/`, `orders/`, `payment/`, etc.).
 *
 * Aquí solo se reexportan hooks y utilidades que forman parte de la superficie
 * pública estable del frontend. Los módulos internos extraídos para
 * modularización se mantienen fuera de este archivo para no acoplar a la UI a
 * detalles de implementación.
 */
export * from './useProducts';
export { useCart } from './useCart';
export { default as useCartPage } from './useCartPage';
export { useCatalog } from './useCatalog';
export { default as useCheckout } from './useCheckout';
export { default as useCommerceCheckout } from './useCommerceCheckout';
export { default as useHeader } from './useHeader';
export { useHeaderBadgeAnimation } from './useHeaderBadgeAnimation';
export { useHeroMetricsProgress } from './useHeroMetricsProgress';
export { useOrder } from './useOrder';
export { default as useOrderDetailPage } from './useOrderDetailPage';
export { useOrders } from './useOrders';
export { default as useOrdersPage } from './useOrdersPage';
export { usePayment, usePaymentValidation } from './usePayment';
export { useProductCard } from './useProductCard';
export { useProductDetailData } from './useProductDetailData';
export { useProductDetailPage } from './useProductDetailPage';
export { useWishlist, getWishlistKey } from './useWishlist';
