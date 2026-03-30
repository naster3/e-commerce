import type { Draft } from '@reduxjs/toolkit';
import type { OrdersFilters, OrdersListPayload, OrdersState } from './types';

export const createDefaultOrdersFilters = (): OrdersFilters => ({
  status: '',
  customerEmail: '',
  page: 1,
  pageSize: 20,
});

export const createOrdersInitialState = (): OrdersState => ({
  orders: [],
  selectedOrder: null,
  timeline: null,
  statusCatalog: {
    statuses: [],
    loaded: false,
    loading: false,
    error: null,
  },
  filters: createDefaultOrdersFilters(),
  pagination: {
    total: 0,
    totalPages: 0,
  },
  status: 'idle',
  error: null,
});

export const parseOrdersError = (error: unknown): unknown => {
  const maybeAxiosError = error as { response?: { data?: unknown }; message?: string };
  return maybeAxiosError.response?.data || maybeAxiosError.message || 'Unexpected error';
};

export const applyOrdersListPayload = (
  state: Draft<OrdersState>,
  payload: OrdersListPayload | any[]
): void => {
  const normalized: OrdersListPayload = Array.isArray(payload) ? { orders: payload } : payload;
  state.orders = normalized.orders || [];
  state.pagination = {
    total: normalized.total || 0,
    totalPages: normalized.totalPages || 1,
  };
  state.status = 'succeeded';
  state.error = null;
};
