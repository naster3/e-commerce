import { createSlice, createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import type { RootState } from '../store';
import orderService from '../../shared/services/orderService';

type OrderStatusCatalog = {
  statuses: string[];
  loaded: boolean;
  loading: boolean;
  error: unknown | null;
};

type OrdersFilters = {
  status: string;
  customerEmail: string;
  page: number;
  pageSize: number;
};

type OrdersPagination = {
  total: number;
  totalPages: number;
};

type OrdersState = {
  orders: any[];
  selectedOrder: any;
  timeline: any;
  statusCatalog: OrderStatusCatalog;
  filters: OrdersFilters;
  pagination: OrdersPagination;
  status: string;
  error: unknown | null;
};

const parseError = (error: unknown): unknown => {
  const maybeAxiosError = error as { response?: { data?: unknown }; message?: string };
  return maybeAxiosError.response?.data || maybeAxiosError.message || 'Unexpected error';
};

const initialState: OrdersState = {
  orders: [],
  selectedOrder: null,
  timeline: null,
  statusCatalog: {
    statuses: [],
    loaded: false,
    loading: false,
    error: null,
  },
  filters: {
    status: '',
    customerEmail: '',
    page: 1,
    pageSize: 20,
  },
  pagination: {
    total: 0,
    totalPages: 0,
  },
  status: 'idle',
  error: null,
};

export const fetchOrders = createAsyncThunk(
  'orders/fetchOrders',
  async (_: void, thunkApi: any) => {
    const { getState, rejectWithValue } = thunkApi as {
      getState: () => RootState;
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      const { filters } = getState().orders;
      return await orderService.listOrders(filters);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const fetchOrderStatuses = createAsyncThunk(
  'orders/fetchStatuses',
  async (_: void, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.getStatuses();
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const fetchOrder = createAsyncThunk(
  'orders/fetchOrder',
  async (orderId: string, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.getOrder(orderId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const fetchOrderTimeline = createAsyncThunk(
  'orders/fetchTimeline',
  async (orderId: string, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.getOrderTimeline(orderId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const createOrder = createAsyncThunk(
  'orders/create',
  async (orderData: Record<string, unknown>, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.createOrder(orderData);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const payOrder = createAsyncThunk(
  'orders/pay',
  async (orderId: string, thunkApi: any) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.payOrder(orderId);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const shipOrder = createAsyncThunk(
  'orders/ship',
  async (
    { orderId, carrier }: { orderId: string; carrier: string },
    thunkApi: any
  ) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.shipOrder(orderId, carrier);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

export const cancelOrder = createAsyncThunk(
  'orders/cancel',
  async (
    { orderId, reason }: { orderId: string; reason: string },
    thunkApi: any
  ) => {
    const { rejectWithValue } = thunkApi as {
      rejectWithValue: (value: unknown) => unknown;
    };
    try {
      return await orderService.cancelOrder(orderId, reason);
    } catch (error: unknown) {
      return rejectWithValue(parseError(error));
    }
  }
);

const ordersSlice = createSlice({
  name: 'orders',
  initialState,
  reducers: {
    setFilters: (state, action: PayloadAction<Partial<OrdersFilters>>) => {
      state.filters = { ...state.filters, ...action.payload, page: 1 };
    },
    setPage: (state, action: PayloadAction<number>) => {
      state.filters.page = action.payload;
    },
    clearFilters: (state) => {
      state.filters = {
        status: '',
        customerEmail: '',
        page: 1,
        pageSize: 20,
      };
    },
    clearSelectedOrder: (state) => {
      state.selectedOrder = null;
      state.timeline = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchOrders.pending, (state) => {
        state.status = 'loading';
        state.error = null;
      })
      .addCase(fetchOrders.fulfilled, (state, action) => {
        state.orders = action.payload.orders || action.payload;
        state.pagination = {
          total: action.payload.total || 0,
          totalPages: action.payload.totalPages || 1,
        };
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(fetchOrders.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(fetchOrderStatuses.pending, (state) => {
        state.statusCatalog.loading = true;
        state.statusCatalog.error = null;
      })
      .addCase(fetchOrderStatuses.fulfilled, (state, action) => {
        state.statusCatalog.statuses = action.payload?.statuses || [];
        state.statusCatalog.loading = false;
        state.statusCatalog.loaded = true;
        state.statusCatalog.error = null;
      })
      .addCase(fetchOrderStatuses.rejected, (state, action) => {
        state.statusCatalog.loading = false;
        state.statusCatalog.error = action.payload;
      })

      .addCase(fetchOrder.pending, (state) => {
        state.status = 'loading';
        state.error = null;
      })
      .addCase(fetchOrder.fulfilled, (state, action) => {
        state.selectedOrder = action.payload;
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(fetchOrder.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addCase(fetchOrderTimeline.pending, (state) => {
        state.error = null;
      })
      .addCase(fetchOrderTimeline.fulfilled, (state, action) => {
        state.timeline = action.payload;
        state.error = null;
      })
      .addCase(fetchOrderTimeline.rejected, (state, action) => {
        state.error = action.payload;
      })

      .addCase(createOrder.pending, (state) => {
        state.status = 'loading';
        state.error = null;
      })
      .addCase(createOrder.fulfilled, (state, action) => {
        state.selectedOrder = action.payload;
        state.status = 'succeeded';
        state.error = null;
      })
      .addCase(createOrder.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })

      .addMatcher(
        (action: { type: string }) =>
          [payOrder.fulfilled.type, shipOrder.fulfilled.type, cancelOrder.fulfilled.type].includes(
            action.type
          ),
        (state, action: PayloadAction<any>) => {
          state.selectedOrder = action.payload;
          state.status = 'succeeded';
          state.error = null;
        }
      )
      .addMatcher(
        (action: { type: string }) =>
          [payOrder.pending.type, shipOrder.pending.type, cancelOrder.pending.type].includes(
            action.type
          ),
        (state) => {
          state.status = 'loading';
        }
      )
      .addMatcher(
        (action: { type: string }) =>
          [payOrder.rejected.type, shipOrder.rejected.type, cancelOrder.rejected.type].includes(
            action.type
          ),
        (state, action: PayloadAction<unknown>) => {
          state.status = 'failed';
          state.error = action.payload;
        }
      );
  },
});

export const { setFilters, setPage, clearFilters, clearSelectedOrder } = ordersSlice.actions;

export const selectOrders = (state: RootState) => state.orders.orders;
export const selectSelectedOrder = (state: RootState) => state.orders.selectedOrder;
export const selectTimeline = (state: RootState) => state.orders.timeline;
export const selectFilters = (state: RootState) => state.orders.filters;
export const selectPagination = (state: RootState) => state.orders.pagination;
export const selectOrdersStatus = (state: RootState) => state.orders.status;
export const selectOrdersError = (state: RootState) => state.orders.error;
export const selectOrderStatuses = (state: RootState) => state.orders.statusCatalog.statuses;
export const selectOrderStatusesLoaded = (state: RootState) => state.orders.statusCatalog.loaded;
export const selectOrderStatusesLoading = (state: RootState) => state.orders.statusCatalog.loading;
export const selectOrderStatusesError = (state: RootState) => state.orders.statusCatalog.error;

export default ordersSlice.reducer;
