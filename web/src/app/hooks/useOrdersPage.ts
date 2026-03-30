import { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useOrders } from './useOrders';

const useOrdersPage = () => {
  const navigate = useNavigate();
  const {
    orders,
    filters,
    pagination,
    isLoading,
    error,
    orderStatuses,
    updateFilters,
    updatePage,
    resetFilters,
    refresh,
  } = useOrders();
  const hasHydratedRef = useRef(false);

  useEffect(() => {
    if (!hasHydratedRef.current) {
      hasHydratedRef.current = true;
      return;
    }

    void refresh();
  }, [filters, refresh]);

  const handleFiltersChange = (newFilters: Record<string, unknown>) => {
    updateFilters(newFilters);
  };

  const handleCreateOrder = () => {
    navigate('/commerce/checkout');
  };

  return {
    error,
    filters,
    handleCreateOrder,
    handleFiltersChange,
    isLoading,
    navigate,
    orderStatuses,
    orders,
    pagination,
    refresh,
    resetFilters,
    updatePage,
  };
};

export default useOrdersPage;
