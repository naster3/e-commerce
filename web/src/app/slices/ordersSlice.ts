import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import {
  applyOrdersListPayload,
  createDefaultOrdersFilters,
  createOrdersInitialState,
} from './orders/helpers';
import type { OrdersFilters, OrdersState } from './orders/types';
import {
  cancelOrder,
  createOrder,
  fetchOrder,
  fetchOrders,
  fetchOrderStatuses,
  fetchOrderTimeline,
  payOrder,
  shipOrder,
} from './orders/thunks';

const initialState: OrdersState = createOrdersInitialState();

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
      state.filters = createDefaultOrdersFilters();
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
        applyOrdersListPayload(state, action.payload as any);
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

export {
  fetchOrders,
  fetchOrderStatuses,
  fetchOrder,
  fetchOrderTimeline,
  createOrder,
  payOrder,
  shipOrder,
  cancelOrder,
} from './orders/thunks';

export {
  selectOrders,
  selectSelectedOrder,
  selectTimeline,
  selectFilters,
  selectPagination,
  selectOrdersStatus,
  selectOrdersError,
  selectOrderStatuses,
  selectOrderStatusesLoaded,
  selectOrderStatusesLoading,
  selectOrderStatusesError,
} from './orders/selectors';

export default ordersSlice.reducer;
