import { clampQty, safeNumber } from './cart/guestCartUtils';
import type { GuestCartItem } from './cart/guestCartTypes';

export type { GuestCartItem, Money } from './cart/guestCartTypes';

/**
 * Dependencias externas del merge.
 *
 * Esta función se diseñó como operación pura-orquestadora: no sabe nada de
 * Redux, Zustand, React Query ni APIs concretas. En vez de acoplarse a una
 * implementación específica, recibe callbacks para:
 * - agregar items en el carrito remoto,
 * - refrescar el carrito del backend,
 * - limpiar el storage local del invitado,
 * - notificar que el carrito temporal cambió,
 * - y reaccionar ante éxito o error.
 *
 * Esa separación hace que el helper sea más fácil de probar y de reutilizar
 * en distintos flujos de autenticación.
 */
type MergeGuestCartDeps = {
  guestItems: GuestCartItem[];
  addBackendItem: (payload: {
    sku: string;
    name: string;
    qty: number;
    unitPrice: number;
    metadata?: Record<string, unknown>;
  }) => Promise<void>;
  refreshBackendCart: () => Promise<void>;
  clearGuestCartStorage: () => void;
  notifyGuestCartUpdated: () => void;
  onSuccess?: () => void;
  onError?: () => void;
};

/**
 * Migra el carrito local de invitado al carrito persistido del backend.
 *
 * Flujo completo:
 * 1. Si no hay items invitados, sale temprano y no hace trabajo innecesario.
 * 2. Recorre cada item y lo reenvía al backend con datos ya saneados.
 * 3. Si todo sale bien:
 *    - limpia el storage local del carrito invitado,
 *    - dispara una notificación para que otras capas reaccionen,
 *    - refresca el carrito remoto para que la UI vea el estado real,
 *    - ejecuta el callback de éxito si existe.
 * 4. Si cualquier inserción falla:
 *    - no borra el carrito local,
 *    - no intenta "medio completar" el proceso,
 *    - y delega la reacción al callback de error.
 *
 * La función está pensada como un punto de convergencia después del login:
 * el usuario trae productos desde un contexto anónimo y, una vez autenticado,
 * esos productos pasan a vivir en su carrito real sin perder continuidad.
 */
export async function mergeGuestCartIntoBackend({
  guestItems,
  addBackendItem,
  refreshBackendCart,
  clearGuestCartStorage,
  notifyGuestCartUpdated,
  onSuccess,
  onError,
}: MergeGuestCartDeps): Promise<void> {
  /**
   * Salida temprana:
   * si el usuario no tenía carrito temporal, no hay nada que migrar ni que
   * refrescar en backend.
   */
  if (guestItems.length === 0) {
    return;
  }

  try {
    /**
     * Se insertan los items uno por uno para mantener control fino del saneado
     * y para que un fallo en un item corte el flujo completo antes de limpiar
     * el storage local.
     *
     * El payload enviado al backend usa fallback defensivo:
     * - `sku`: intenta el SKU real, luego el `id`, y por último un literal.
     * - `name`: intenta el nombre real, luego el SKU y al final un genérico.
     *
     * Esto reduce el riesgo de que un dato parcialmente corrupto bloquee todo
     * el merge.
     */
    for (const item of guestItems) {
      const unitPrice = safeNumber(item.unit_price?.amount);
      await addBackendItem({
        sku: String(item.sku || item.id || 'ITEM'),
        name: String(item.name || item.sku || 'Item'),
        qty: clampQty(item.qty),
        unitPrice,
        metadata: item.metadata,
      });
    }

    /**
     * Una vez que todos los items ya fueron aceptados por el backend, sí es
     * seguro descartar el carrito invitado y sincronizar el estado local.
     */
    clearGuestCartStorage();
    notifyGuestCartUpdated();

    /**
     * Se refresca el carrito del backend después de limpiar el guest cart para
     * que la UI quede alineada con la fuente de verdad remota.
     */
    await refreshBackendCart();
    onSuccess?.();
  } catch {
    /**
     * Ante cualquier error preferimos fallar de forma conservadora:
     * - no borramos el carrito local,
     * - no notificamos éxito parcial,
     * - y dejamos que la capa consumidora decida cómo comunicar el problema.
     */
    onError?.();
  }
}
