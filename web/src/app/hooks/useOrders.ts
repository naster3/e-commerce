
import { useEffect, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../store';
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
} from '../slices/ordersSlice';

export const useOrders = () => {
  const dispatch = useDispatch<AppDispatch>();

  const orders = useSelector(selectOrders);
  const filters = useSelector(selectFilters);
  const pagination = useSelector(selectPagination);
  const status = useSelector(selectOrdersStatus);
  const error = useSelector(selectOrdersError);
  const orderStatuses = useSelector(selectOrderStatuses);
  const orderStatusesLoaded = useSelector(selectOrderStatusesLoaded);

  const isLoading = status === 'loading';

  useEffect(() => {
    if (status === 'idle') {
      dispatch(fetchOrders());
    }
  }, [status, dispatch]);

  useEffect(() => {
    if (!orderStatusesLoaded) {
      dispatch(fetchOrderStatuses());
    }
  }, [orderStatusesLoaded, dispatch]);

  const updateFilters = useCallback((newFilters: Record<string, unknown>) => {
    dispatch(setFilters(newFilters));
  }, [dispatch]);

  const updatePage = useCallback((page: number) => {
    dispatch(setPage(page));
  }, [dispatch]);

  const resetFilters = useCallback(() => {
    dispatch(clearFilters());
  }, [dispatch]);

  const refresh = useCallback(() => {
    return dispatch(fetchOrders()).unwrap();
  }, [dispatch]);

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
