import type { RootState } from '../../store';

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
