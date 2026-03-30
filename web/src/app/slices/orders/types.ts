export type OrderStatusCatalog = {
  statuses: string[];
  loaded: boolean;
  loading: boolean;
  error: unknown | null;
};

export type OrdersFilters = {
  status: string;
  customerEmail: string;
  page: number;
  pageSize: number;
};

export type OrdersPagination = {
  total: number;
  totalPages: number;
};

export type OrdersState = {
  orders: any[];
  selectedOrder: any;
  timeline: any;
  statusCatalog: OrderStatusCatalog;
  filters: OrdersFilters;
  pagination: OrdersPagination;
  status: string;
  error: unknown | null;
};

export type OrdersListPayload = {
  orders?: any[];
  total?: number;
  totalPages?: number;
};
