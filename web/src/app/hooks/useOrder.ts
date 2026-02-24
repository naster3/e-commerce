import { useEffect, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../store';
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
} from '../slices/ordersSlice';

type OrderPayload = Record<string, unknown>;

export const useOrder = (orderId: string | null) => {
  const dispatch = useDispatch<AppDispatch>();

  const order = useSelector(selectSelectedOrder);
  const timeline = useSelector(selectTimeline);
  const status = useSelector(selectOrdersStatus);
  const error = useSelector(selectOrdersError);

  const isLoading = status === 'loading';

  useEffect(() => {
    if (orderId) {
      void dispatch(fetchOrder(orderId));
    }
    return () => {
      dispatch(clearSelectedOrder());
    };
  }, [orderId, dispatch]);

  const loadTimeline = useCallback(() => {
    if (!orderId) {
      return Promise.resolve(undefined);
    }
    return dispatch(fetchOrderTimeline(orderId)).unwrap();
  }, [orderId, dispatch]);

  const create = useCallback(
    (orderData: OrderPayload) => dispatch(createOrder(orderData)).unwrap(),
    [dispatch]
  );

  const pay = useCallback(() => {
    if (!orderId) {
      return Promise.resolve(undefined);
    }
    return dispatch(payOrder(orderId)).unwrap();
  }, [orderId, dispatch]);

  const ship = useCallback(
    (carrier: string = 'DHL') => {
      if (!orderId) {
        return Promise.resolve(undefined);
      }
      return dispatch(shipOrder({ orderId, carrier })).unwrap();
    },
    [orderId, dispatch]
  );

  const cancel = useCallback(
    (reason: string = 'Cancelado por el usuario') => {
      if (!orderId) {
        return Promise.resolve(undefined);
      }
      return dispatch(cancelOrder({ orderId, reason })).unwrap();
    },
    [orderId, dispatch]
  );

  const refresh = useCallback(() => {
    if (!orderId) {
      return Promise.resolve(undefined);
    }
    return dispatch(fetchOrder(orderId)).unwrap();
  }, [orderId, dispatch]);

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
