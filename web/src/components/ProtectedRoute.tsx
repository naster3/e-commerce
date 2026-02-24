import type { ReactNode } from 'react';
import { Navigate } from 'react-router-dom';
import { hasAccessToken } from '../shared/authStorage';

type ProtectedRouteProps = {
  children: ReactNode;
};

const ProtectedRoute = ({ children }: ProtectedRouteProps) => {
  const token = hasAccessToken();
  
  // Si no hay token, redirigir al login
  if (!token) {
    return <Navigate to="/commerce/login" replace />;
  }
  
  // Si hay token, mostrar el componente
  return children;
};

export default ProtectedRoute;
