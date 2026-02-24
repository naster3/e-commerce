// MIT License - Shopping Cart Service
/**
 * Configuración del cliente de TanStack Query
 */
import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutos
      gcTime: 1000 * 60 * 10, // 10 minutos
      refetchOnWindowFocus: true,
      retry: 1,
    },
  },
});

export default queryClient;
