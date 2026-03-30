import { useEffect, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../../store';
import {
  fetchOrders,
  fetchOrderStatuses,
  setFilters,
  setPage,
  clearFilters,
  selectOrders,
  selectFilters,
  selectPagination,
  selectOrdersStatus,
  selectOrdersError,
  selectOrderStatuses,
  selectOrderStatusesLoaded,
} from '../../slices/ordersSlice';

/**
 * Hook de alto nivel para trabajar con el listado de órdenes.
 *
 * A diferencia de `useOrder`, que se enfoca en una sola orden seleccionada,
 * este hook se ocupa del contexto de colección:
 * - lista completa o filtrada,
 * - filtros activos,
 * - paginación,
 * - estados disponibles para filtros o badges,
 * - y recarga del dataset.
 *
 * La intención es que una pantalla de "Mis órdenes" o un panel interno de
 * gestión pueda consumir una API pequeña y no tener que conocer detalles del
 * slice Redux.
 */
export const useOrdersCollection = () => {
  const dispatch = useDispatch<AppDispatch>();

  /**
   * Estado derivado desde Redux.
   *
   * Cada selector representa una pieza concreta de la experiencia:
   * - `orders`: la colección visible de órdenes,
   * - `filters`: filtros actualmente aplicados,
   * - `pagination`: página actual, total y demás metadata de paginación,
   * - `status`: estado global del slice para requests en curso,
   * - `error`: último error expuesto por la capa de órdenes,
   * - `orderStatuses`: catálogo de estados válidos de orden,
   * - `orderStatusesLoaded`: flag para no recargar ese catálogo sin necesidad.
   */
  const orders = useSelector(selectOrders);
  const filters = useSelector(selectFilters);
  const pagination = useSelector(selectPagination);
  const status = useSelector(selectOrdersStatus);
  const error = useSelector(selectOrdersError);
  const orderStatuses = useSelector(selectOrderStatuses);
  const orderStatusesLoaded = useSelector(selectOrderStatusesLoaded);

  /**
   * Alias de conveniencia para la UI.
   *
   * Permite que las pantallas trabajen con un boolean más semántico en vez de
   * comparar manualmente contra el valor string del estado Redux.
   */
  const isLoading = status === 'loading';

  /**
   * Carga inicial del listado de órdenes.
   *
   * Solo se dispara cuando el slice está en `idle`, lo que evita repetir la
   * consulta en cada render del componente consumidor. La fuente de verdad
   * sobre cuándo pedir datos sigue siendo el store.
   */
  useEffect(() => {
    if (status === 'idle') {
      dispatch(fetchOrders());
    }
  }, [status, dispatch]);

  /**
   * Carga del catálogo de estados de órdenes.
   *
   * Este catálogo suele usarse para:
   * - filtros por estado,
   * - labels o badges visuales,
   * - y formularios administrativos.
   *
   * Se separa de la carga principal de órdenes para no suponer que ambos
   * recursos comparten exactamente el mismo ciclo de vida.
   */
  useEffect(() => {
    if (!orderStatusesLoaded) {
      dispatch(fetchOrderStatuses());
    }
  }, [orderStatusesLoaded, dispatch]);

  /**
   * Actualiza filtros en el store.
   *
   * El hook no interpreta el contenido específico de `newFilters`; solo actúa
   * como fachada para mantener a la UI desacoplada de la acción Redux real.
   */
  const updateFilters = useCallback((newFilters: Record<string, unknown>) => {
    dispatch(setFilters(newFilters));
  }, [dispatch]);

  /**
   * Cambia la página activa dentro de la paginación de órdenes.
   */
  const updatePage = useCallback((page: number) => {
    dispatch(setPage(page));
  }, [dispatch]);

  /**
   * Limpia todos los filtros aplicados y devuelve la vista al estado base.
   */
  const resetFilters = useCallback(() => {
    dispatch(clearFilters());
  }, [dispatch]);

  /**
   * Fuerza una recarga explícita del listado.
   *
   * A diferencia del `useEffect` inicial, este método está pensado para
   * acciones manuales del usuario o para revalidaciones después de cambios
   * relevantes.
   */
  const refresh = useCallback(() => {
    return dispatch(fetchOrders());
  }, [dispatch]);

  /**
   * API pública del hook.
   *
   * Se exponen tanto los datos de la colección como las acciones de control
   * necesarias para filtros, paginación y refresco.
   */
  return {
    orders,
    filters,
    pagination,
    isLoading,
    error,
    status,
    orderStatuses,
    updateFilters,
    updatePage,
    resetFilters,
    refresh,
  };
};
