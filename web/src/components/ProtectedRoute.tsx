import type { ReactNode } from 'react';
import { Navigate } from 'react-router-dom';
import { useAuthSession } from '../app/useAuthSession';

type ProtectedRouteProps = {
  children: ReactNode;
};

const ProtectedRoute = ({ children }: ProtectedRouteProps) => {
  const { isAuthenticated } = useAuthSession();

  // Si no hay sesión local, redirigir al login.
  if (!isAuthenticated) {
    return <Navigate to="/commerce/login" replace />;
  }

  // Si la sesión existe, dejamos pasar el contenido protegido.
  return children;
};

export default ProtectedRoute;
