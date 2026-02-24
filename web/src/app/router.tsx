import { lazy, Suspense, type ReactElement } from 'react';
import { Navigate, createBrowserRouter } from 'react-router-dom';
import ProtectedRoute from '../components/ProtectedRoute';
import RouteFallback from './RouteFallback';

const App = lazy(() => import('./App'));
const Home = lazy(() => import('../pages/Home'));
const Catalog = lazy(() => import('../pages/Catalog'));
const ProductDetail = lazy(() => import('../pages/ProductDetail'));
const Cart = lazy(() => import('../pages/Cart'));
const Checkout = lazy(() => import('../pages/Checkout'));
const OrderSuccess = lazy(() => import('../pages/OrderSuccess'));
const NotFound = lazy(() => import('../pages/NotFound'));
const CommerceLayout = lazy(() => import('./CommerceLayout'));
const CommerceShopPage = lazy(() => import('../pages/CommerceShopPage'));
const OrdersPage = lazy(() => import('../pages/OrdersPage'));
const OrderDetailPage = lazy(() => import('../pages/OrderDetailPage'));
const CommerceCheckoutPage = lazy(() => import('../pages/CommerceCheckoutPage'));
const AuthSystem = lazy(() => import('./api/login/login'));
const UserProfile = lazy(() => import('../components/UserProfile'));

const withSuspense = (element: ReactElement) => (
  <Suspense fallback={<RouteFallback />}>{element}</Suspense>
);

const router = createBrowserRouter([
  {
    path: '/',
    element: withSuspense(<App />),
    errorElement: withSuspense(<NotFound />),
    children: [
      { index: true, element: withSuspense(<Home />) },
      { path: 'catalogo', element: withSuspense(<Catalog />) },
      { path: 'product/:slug', element: withSuspense(<ProductDetail />) },
      { path: 'cart', element: withSuspense(<Cart />) },
      { path: 'checkout', element: withSuspense(<Checkout />) },
      { path: 'order-success/:orderId', element: withSuspense(<OrderSuccess />) },
      { path: '*', element: withSuspense(<NotFound />) },
    ],
  },
  {
    path: '/commerce/login',
    element: withSuspense(<AuthSystem />),
    errorElement: withSuspense(<NotFound />),
  },
  {
    path: '/commerce',
    element: (
      <ProtectedRoute>
        {withSuspense(<CommerceLayout />)}
      </ProtectedRoute>
    ),
    errorElement: withSuspense(<NotFound />),
    children: [
      { index: true, element: <Navigate to="shop" replace /> },
      {
        path: 'shop',
        element: withSuspense(<CommerceShopPage />),
      },
      {
        path: 'cart',
        element: withSuspense(<Cart />),
      },
      {
        path: 'orders',
        element: withSuspense(<OrdersPage />),
      },
      {
        path: 'orders/:orderId',
        element: withSuspense(<OrderDetailPage />),
      },
      {
        path: 'checkout',
        element: withSuspense(<CommerceCheckoutPage />),
      },
      {
        path: 'profile',
        element: withSuspense(<UserProfile />),
      },
      { path: '*', element: withSuspense(<NotFound />) },
    ],
  },
]);

export default router;
