import { useEffect, useCallback, useMemo, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../store';
import {
  fetchCart,
  addToCart,
  updateCartItem,
  removeCartItem,
  calculateCartPrices,
  checkoutCart,
  clearCartData,
  selectCart,
  selectCartItems,
  selectCartTotal,
  selectItemsCount,
  selectCartStatus,
  selectCartError,
  selectCartId,
} from '../slices/cart.slice';
import { getAccessToken } from '../../shared/authStorage';
import { useAuthSession } from '../useAuthSession';
import { buildGuestCart, clampQty, safeNumber, toMoney } from './cart/guestCartUtils';
import {
  clearGuestItemsStorage,
  publishGuestCartUpdate,
  readGuestItems,
  writeGuestItems,
} from './cart/guestCartStorage';
import type { GuestCartItem } from './cart/guestCartTypes';
import { useGuestCartMerge } from './cart/useGuestCartMerge';
import { useGuestCartSync } from './cart/useGuestCartSync';

/**
 * Shape flexible de producto para operaciones de carrito.
 *
 * Este hook recibe productos desde distintas superficies de la tienda:
 * - cards del catálogo,
 * - detalle del producto,
 * - experiencias commerce internas,
 * - e incluso posibles respuestas parciales del CMS o del backend.
 *
 * Por eso el tipo acepta varias claves equivalentes (`id`, `_id`, `sku`,
 * `unit_price`, `unitPrice`, `price`). La idea no es promover ambigüedad, sino
 * absorberla aquí y normalizarla antes de tocar el carrito.
 */
type CartProductInput = {
  sku?: string;
  id?: string;
  _id?: string;
  slug?: string;
  name?: string;
  unit_price?: number | string;
  unitPrice?: number | string;
  price?: number | string;
  image?: string;
  images?: string[];
  sizes?: string[];
  colors?: string[];
  metadata?: Record<string, unknown>;
};

/**
 * Opciones adicionales al momento de agregar una línea al carrito.
 *
 * `qty`, `size` y `color` son decisiones típicas de compra. `metadata` permite
 * transportar contexto extra sin tener que ensanchar el contrato principal
 * cada vez que aparece un nuevo atributo comercial.
 */
type AddItemOptions = {
  qty?: number;
  size?: string;
  color?: string;
  metadata?: Record<string, unknown>;
};

/**
 * Conveniencia para la API del hook:
 * - `addItem(producto)` usa cantidad implícita 1,
 * - `addItem(producto, 2)` permite el caso rápido,
 * - `addItem(producto, { qty, size, color })` cubre el flujo completo.
 */
type AddItemInput = number | AddItemOptions | undefined;

/**
 * Genera un SKU estable aunque el producto venga incompleto.
 *
 * El carrito necesita un identificador relativamente consistente para:
 * - agrupar líneas iguales,
 * - persistir items de invitado,
 * - y construir ids derivados por talla/color.
 *
 * La función prioriza `sku`, pero si no existe usa otras claves disponibles y
 * finalmente sanitiza el resultado para evitar caracteres raros en storage.
 */
function normalizeSku(product: CartProductInput): string {
  return String(
    product.sku || product.id || product._id || product.slug || product.name || 'ITEM'
  )
    .trim()
    .replace(/\s+/g, '-')
    .replace(/[^A-Za-z0-9-_]/g, '')
    .toUpperCase();
}

/**
 * Obtiene el precio unitario desde cualquiera de las variantes de input que
 * maneja el frontend.
 *
 * Este helper evita repetir la misma cascada de `unit_price || unitPrice ||
 * price` en cada operación de carrito.
 */
function productUnitPrice(product: CartProductInput): number {
  return safeNumber(product.unit_price ?? product.unitPrice ?? product.price ?? 0);
}

/**
 * Hook principal del carrito.
 *
 * Su responsabilidad es esconder la complejidad de dos mundos distintos:
 * - usuario autenticado: el backend es la fuente de verdad;
 * - usuario invitado: `localStorage` actúa como carrito temporal.
 *
 * El objetivo de este hook es que la UI consuma una sola API (`addItem`,
 * `removeItem`, `checkout`, `items`, `total`, etc.) sin importar cuál de esos
 * dos modos está activo.
 */
export const useCart = () => {
  const dispatch = useDispatch<AppDispatch>();

  /**
   * El estado de autenticación se consulta de forma directa desde storage.
   * Aquí no dependemos de un contexto separado porque el carrito necesita saber
   * muy rápido si debe actuar sobre backend o sobre storage local.
   */
  const { isAuthenticated } = useAuthSession();
  const accessToken = getAccessToken();

  /**
   * `guestItems` es el espejo React del carrito persistido localmente.
   * Se inicializa leyendo storage para que el primer render ya tenga contenido
   * si el usuario venía navegando como invitado.
   */
  const [guestItems, setGuestItems] = useState<GuestCartItem[]>(() => readGuestItems());

  const cart = useSelector(selectCart);
  const items = useSelector(selectCartItems);
  const total = useSelector(selectCartTotal);
  const count = useSelector(selectItemsCount);
  const status = useSelector(selectCartStatus);
  const error = useSelector(selectCartError);
  const cartId = useSelector(selectCartId);

  const isLoading = status === 'loading';

  /**
   * Deriva un carrito completo a partir de los items del invitado para no
   * recalcular la estructura en cada acceso a la UI.
   */
  const guestCart = useMemo(() => buildGuestCart(guestItems), [guestItems]);

  /**
   * Si el usuario ya está autenticado y el slice todavía está en `idle`,
   * pedimos el carrito remoto una sola vez.
   */
  useEffect(() => {
    if (!isAuthenticated) {
      return;
    }
    if (status === 'idle') {
      dispatch(fetchCart());
    }
  }, [isAuthenticated, status, dispatch]);

  useGuestCartSync({ setGuestItems });

  useGuestCartMerge({
    accessToken,
    dispatch,
    guestItemsLength: guestItems.length,
    isAuthenticated,
  });

  /**
   * Agrega un producto al carrito.
   *
   * Este es uno de los puntos más importantes del hook porque maneja ambos
   * mundos:
   * - invitado: persiste en storage local,
   * - autenticado: delega al slice/backend.
   *
   * Además compacta variantes como talla, color e imágenes dentro de `metadata`
   * para que no se pierda contexto comercial durante el flujo de compra.
   */
  const addItem = useCallback((product: CartProductInput, qtyOrOptions: AddItemInput = 1) => {
    /**
     * Normaliza la firma flexible de entrada a una sola estructura.
     */
    const options: AddItemOptions =
      typeof qtyOrOptions === 'number' ? { qty: qtyOrOptions } : qtyOrOptions || {};

    /**
     * Fusiona metadata de producto y metadata contextual elegida por el usuario
     * (por ejemplo, talla o color). Esto mantiene el payload más expresivo sin
     * forzar una interfaz rígida por cada atributo.
     */
    const mergedMetadata = {
      ...(product.metadata || {}),
      ...(options.metadata || {}),
      ...(options.size ? { size: options.size } : {}),
      ...(options.color ? { color: options.color } : {}),
      ...(product.image ? { image: product.image } : {}),
      ...(Array.isArray(product.images) && product.images.length > 0
        ? { images: product.images }
        : {}),
      ...(Array.isArray(product.sizes) && product.sizes.length > 0
        ? { available_sizes: product.sizes }
        : {}),
      ...(Array.isArray(product.colors) && product.colors.length > 0
        ? { available_colors: product.colors }
        : {}),
    };
    const metadata = Object.keys(mergedMetadata).length > 0 ? mergedMetadata : undefined;

    if (!isAuthenticated) {
      /**
       * Modo invitado:
       * - usamos un `itemId` derivado de SKU + talla + color para que dos
       *   variantes del mismo producto no colisionen,
       * - si la línea ya existe, acumulamos cantidad,
       * - si no existe, la creamos desde cero.
       */
      const sku = normalizeSku(product);
      const qty = clampQty(options.qty || 1);
      const unitPrice = productUnitPrice(product);
      const size = options.size || 'nosize';
      const color = options.color || 'nocolor';
      const itemId = `${sku}__${size}__${color}`;
      const current = readGuestItems();
      const existingIndex = current.findIndex((item) => item.id === itemId);
      let next: GuestCartItem[];

      if (existingIndex >= 0) {
        next = [...current];
        const existing = next[existingIndex];
        const nextQty = clampQty(existing.qty + qty);
        const lineTotal = nextQty * unitPrice;
        next[existingIndex] = {
          ...existing,
          qty: nextQty,
          unit_price: toMoney(unitPrice),
          subtotal: toMoney(lineTotal),
          total: toMoney(lineTotal),
        };
      } else {
        const lineTotal = qty * unitPrice;
        next = [
          ...current,
          {
            id: itemId,
            sku,
            name: String(product.name || sku),
            qty,
            unit_price: toMoney(unitPrice),
            subtotal: toMoney(lineTotal),
            total: toMoney(lineTotal),
            metadata,
          },
        ];
      }

      writeGuestItems(next);
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart(next));
    }

    /**
     * Modo autenticado:
     * delegamos el alta al slice, que a su vez habla con el backend.
     */
    const fallbackSku = String(
      product.sku || product.id || product._id || product.slug || product.name || 'ITEM'
    );

    return dispatch(
      addToCart({
        sku: fallbackSku,
        name: product.name || fallbackSku,
        qty: Number(options.qty || 1),
        unitPrice: product.unit_price ?? product.unitPrice ?? product.price ?? 0,
        productId: product._id || product.id,
        metadata,
      })
    ).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * Actualiza cantidad de una línea.
   *
   * Regla importante:
   * - si la cantidad solicitada es 0 o menos en modo invitado, se interpreta
   *   como eliminación de la línea.
   */
  const updateQuantity = useCallback((itemId: string, qty: number) => {
    if (!isAuthenticated) {
      const current = readGuestItems();

      if (qty <= 0) {
        const next = current.filter((item) => item.id !== itemId);
        writeGuestItems(next);
        publishGuestCartUpdate();
        return Promise.resolve(buildGuestCart(next));
      }

      const safeQty = clampQty(qty);
      const next = current.map((item) => {
        if (item.id !== itemId) return item;
        const unitPrice = safeNumber(item.unit_price.amount);
        const lineTotal = safeQty * unitPrice;
        return {
          ...item,
          qty: safeQty,
          subtotal: toMoney(lineTotal),
          total: toMoney(lineTotal),
        };
      });

      writeGuestItems(next);
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart(next));
    }

    return dispatch(updateCartItem({ itemId, qty })).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * Elimina una línea completa del carrito.
   */
  const removeItem = useCallback((itemId: string) => {
    if (!isAuthenticated) {
      const current = readGuestItems();
      const next = current.filter((item) => item.id !== itemId);
      writeGuestItems(next);
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart(next));
    }

    return dispatch(removeCartItem(itemId)).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * Refresca el carrito desde su fuente de verdad actual.
   * - invitado: reconstruye desde storage,
   * - autenticado: vuelve a consultar al backend.
   */
  const refreshCart = useCallback(() => {
    if (!isAuthenticated) {
      return Promise.resolve(buildGuestCart(readGuestItems()));
    }
    return dispatch(fetchCart()).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * Recalcula totales.
   *
   * En invitado solo devuelve un snapshot actualizado porque no hay motor
   * remoto de precios. En autenticado sí delega al backend/slice.
   */
  const calculatePrices = useCallback(() => {
    if (!isAuthenticated) {
      return Promise.resolve(buildGuestCart(readGuestItems()));
    }
    return dispatch(calculateCartPrices()).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * Checkout.
   *
   * Para invitado se devuelve una respuesta simulada mínima, suficiente para
   * que la UI no se rompa si alguien recorre el flujo sin autenticarse.
   * Para usuario autenticado se usa el checkout real del backend.
   */
  const checkout = useCallback(() => {
    if (!isAuthenticated) {
      return Promise.resolve({
        ...buildGuestCart(readGuestItems()),
        id: `GUEST-${Date.now()}`,
        status: 'checked_out',
      });
    }
    return dispatch(checkoutCart()).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * Vacía el carrito actual.
   */
  const clearCart = useCallback(() => {
    if (!isAuthenticated) {
      clearGuestItemsStorage();
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart([]));
    }
    return dispatch(clearCartData()).unwrap();
  }, [dispatch, isAuthenticated]);

  /**
   * A partir de aquí resolvemos una sola interfaz pública para la UI.
   *
   * La pantalla que consume `useCart()` no debería tener que preguntar:
   * "¿estoy en guest o en authenticated?"
   *
   * En vez de eso, el hook entrega una versión ya resuelta de cada dato.
   */
  const resolvedCart = isAuthenticated ? cart : guestCart;
  const resolvedItems = isAuthenticated ? items : guestCart.items;
  const resolvedTotal = isAuthenticated ? total : guestCart.grand_total;
  const resolvedCount = isAuthenticated ? count : guestCart.items_count;
  const resolvedStatus = isAuthenticated ? status : 'guest';
  const resolvedError = isAuthenticated ? error : null;
  const resolvedCartId = isAuthenticated ? cartId : 'guest';
  const resolvedLoading = isAuthenticated ? isLoading : false;

  /**
   * API final consumida por componentes y páginas.
   *
   * Incluye alias (`updateQty`, `clear`) para mantener compatibilidad con usos
   * anteriores del proyecto sin obligar a refactors más grandes.
   */
  return {
    cart: resolvedCart,
    cartId: resolvedCartId,
    items: resolvedItems,
    total: resolvedTotal,
    count: resolvedCount,
    isLoading: resolvedLoading,
    error: resolvedError,
    status: resolvedStatus,
    addItem,
    updateQuantity,
    updateQty: updateQuantity,
    removeItem,
    refreshCart,
    calculatePrices,
    checkout,
    clearCart,
    clear: clearCart,
  };
};
