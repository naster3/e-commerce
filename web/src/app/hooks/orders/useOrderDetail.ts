import { useEffect, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../../store';
import {
  fetchOrder,
  fetchOrderTimeline,
  createOrder,
  payOrder,
  shipOrder,
  cancelOrder,
  clearSelectedOrder,
  selectSelectedOrder,
  selectTimeline,
  selectOrdersStatus,
  selectOrdersError,
} from '../../slices/ordersSlice';

/**
 * Payload genérico para creación de órdenes.
 *
 * En este punto del frontend el hook no impone una forma rígida porque la
 * estructura real puede variar según el flujo que construya la orden:
 * checkout público, flujo commerce interno, integraciones futuras, etc.
 *
 * La validación fuerte del contrato queda más abajo, en el slice y sobre todo
 * en el backend.
 */
type OrderPayload = Record<string, unknown>;

/**
 * Hook especializado para trabajar con una sola orden seleccionada.
 *
 * Su objetivo es concentrar en una sola interfaz:
 * - la carga de una orden concreta,
 * - la carga de su timeline,
 * - y las acciones principales que alteran su estado (pagar, enviar, cancelar).
 *
 * Esto evita que cada pantalla de detalle tenga que importar directamente el
 * slice y repetir la misma lógica de guardas, dispatches y limpieza.
 */
export const useOrderDetail = (orderId: string | null) => {
  const dispatch = useDispatch<AppDispatch>();

  /**
   * Estado derivado desde Redux:
   * - `order`: la orden actualmente seleccionada,
   * - `timeline`: historial cronológico asociado a esa orden,
   * - `status`: estado global de las operaciones del slice,
   * - `error`: último error relevante expuesto por la capa de órdenes.
   */
  const order = useSelector(selectSelectedOrder);
  const timeline = useSelector(selectTimeline);
  const status = useSelector(selectOrdersStatus);
  const error = useSelector(selectOrdersError);

  /**
   * Conveniencia para la UI.
   * Muchas vistas solo necesitan saber si deben mostrar skeleton, disabled
   * states o spinners; exponer este boolean evita repetir comparaciones contra
   * el string `loading` por toda la app.
   */
  const isLoading = status === 'loading';

  /**
   * Carga automática de la orden seleccionada.
   *
   * Comportamiento:
   * - si llega un `orderId`, dispara la consulta correspondiente;
   * - cuando el componente que usa este hook se desmonta, limpia la orden
   *   seleccionada del store.
   *
   * Esa limpieza es importante para que un detalle anterior no se quede visible
   * por un instante cuando el usuario navega hacia otra orden o sale de la
   * pantalla.
   */
  useEffect(() => {
    if (orderId) {
      void dispatch(fetchOrder(orderId));
    }
    return () => {
      dispatch(clearSelectedOrder());
    };
  }, [orderId, dispatch]);

  /**
   * Carga explícita del timeline de la orden.
   *
   * No se hace automáticamente en el `useEffect` inicial porque no todas las
   * pantallas necesitan el historial completo en el primer render. Mantenerlo
   * bajo demanda ayuda a controlar mejor el costo de la consulta y la UX.
   */
  const loadTimeline = useCallback(() => {
    if (!orderId) {
      return Promise.resolve(undefined);
    }
    return dispatch(fetchOrderTimeline(orderId)).unwrap();
  }, [orderId, dispatch]);

  /**
   * Crea una nueva orden.
   *
   * El hook simplemente expone la acción del slice en una forma más cómoda para
   * componentes. `unwrap()` se usa para que el consumidor reciba una promesa
   * "real" que resuelva con el payload exitoso o lance error, en vez de tener
   * que inspeccionar acciones Redux manualmente.
   */
  const create = useCallback(
    (orderData: OrderPayload) => dispatch(createOrder(orderData)).unwrap(),
    [dispatch]
  );

  /**
   * Marca la orden actual como pagada.
   *
   * Si no existe `orderId`, devolvemos una promesa resuelta para que el
   * consumidor no tenga que proteger cada llamada con `if (orderId)`.
   */
  const pay = useCallback(() => {
    if (!orderId) {
      return Promise.resolve(undefined);
    }
    return dispatch(payOrder(orderId)).unwrap();
  }, [orderId, dispatch]);

  /**
   * Marca la orden como enviada.
   *
   * `carrier` tiene un valor por defecto porque en varios flujos internos basta
   * con usar el transportista principal sin forzar una selección manual cada
   * vez.
   */
  const ship = useCallback(
    (carrier: string = 'DHL') => {
      if (!orderId) {
        return Promise.resolve(undefined);
      }
      return dispatch(shipOrder({ orderId, carrier })).unwrap();
    },
    [orderId, dispatch]
  );

  /**
   * Cancela la orden actual.
   *
   * Se incluye una razón por defecto para no dejar cancelaciones sin contexto
   * cuando la acción se dispara desde una interfaz simple. Aun así, el hook
   * permite sobreescribir ese texto si una pantalla necesita una causa más
   * específica.
   */
  const cancel = useCallback(
    (reason: string = 'Cancelado por el usuario') => {
      if (!orderId) {
        return Promise.resolve(undefined);
      }
      return dispatch(cancelOrder({ orderId, reason })).unwrap();
    },
    [orderId, dispatch]
  );

  /**
   * Recarga la orden actual desde backend/store.
   *
   * Útil después de acciones que puedan cambiar su estado pero donde la vista
   * quiera forzar una sincronización explícita.
   */
  const refresh = useCallback(() => {
    if (!orderId) {
      return Promise.resolve(undefined);
    }
    return dispatch(fetchOrder(orderId)).unwrap();
  }, [orderId, dispatch]);

  /**
   * API pública del hook.
   *
   * La idea es que una pantalla de detalle o gestión de órdenes solo necesite
   * consumir este objeto y no conocer la implementación interna del slice.
   */
  return {
    order,
    timeline,
    isLoading,
    error,
    status,
    loadTimeline,
    create,
    pay,
    ship,
    cancel,
    refresh,
  };
};
