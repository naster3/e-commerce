import { createAsyncThunk } from '@reduxjs/toolkit';
import type { RootState } from '../../store';
import orderService from '../../../shared/services/orderService';
import { parseOrdersError } from './helpers';

type RejectOnlyThunkApi = {
  rejectWithValue: (value: unknown) => unknown;
};

type OrdersListThunkApi = RejectOnlyThunkApi & {
  getState: () => RootState;
};

export const fetchOrders = createAsyncThunk(
  'orders/fetchOrders',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as OrdersListThunkApi;
    try {
      const { filters } = getState().orders;
      return await orderService.listOrders(filters);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const fetchOrderStatuses = createAsyncThunk(
  'orders/fetchStatuses',
  async (_: void, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.getStatuses();
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const fetchOrder = createAsyncThunk(
  'orders/fetchOrder',
  async (orderId: string, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.getOrder(orderId);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const fetchOrderTimeline = createAsyncThunk(
  'orders/fetchTimeline',
  async (orderId: string, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.getOrderTimeline(orderId);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const createOrder = createAsyncThunk(
  'orders/create',
  async (orderData: Record<string, unknown>, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.createOrder(orderData);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const payOrder = createAsyncThunk(
  'orders/pay',
  async (orderId: string, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.payOrder(orderId);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const shipOrder = createAsyncThunk(
  'orders/ship',
  async ({ orderId, carrier }: { orderId: string; carrier: string }, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.shipOrder(orderId, carrier);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);

export const cancelOrder = createAsyncThunk(
  'orders/cancel',
  async ({ orderId, reason }: { orderId: string; reason: string }, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as RejectOnlyThunkApi;
    try {
      return await orderService.cancelOrder(orderId, reason);
    } catch (error: unknown) {
      return rejectWithValue(parseOrdersError(error));
    }
  }
);
