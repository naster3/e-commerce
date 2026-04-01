import { lazy, Suspense, type ReactElement } from 'react';
import { Navigate, createBrowserRouter } from 'react-router-dom';
import ProtectedRoute from '../components/ProtectedRoute';
import RouteFallback from './RouteFallback';

const App = lazy(() => import('./App'));
const Home = lazy(() => import('../pages/storefront/HomePage'));
const Catalog = lazy(() => import('../pages/storefront/CatalogPage'));
const ProductDetail = lazy(() => import('../pages/storefront/ProductDetailPage'));
const WishlistPage = lazy(() => import('../pages/storefront/WishlistPage'));
const BrandContentPage = lazy(() => import('../pages/storefront/BrandContentPage'));
const MotionPreviewPage = lazy(() => import('../pages/MotionPreviewPage'));
const Cart = lazy(() => import('../pages/storefront/Cartpage'));
const Checkout = lazy(() => import('../pages/storefront/Checkout'));
const OrderSuccess = lazy(() => import('../components/commerces/order/OrderSuccess'));
const NotFound = lazy(() => import('../components/NotFound'));
const CommerceLayout = lazy(() => import('./CommerceLayout'));
const ShopPage = lazy(() => import('../pages/commerces/ShopPage'));
const OrdersPage = lazy(() => import('../pages/commerces/OrdersPage'));
const OrderDetailPage = lazy(() => import('../pages/commerces/OrderDetailPage'));
const CommerceCheckoutPage = lazy(() => import('../pages/commerces/CheckoutPage'));
const LoginPage = lazy(() => import('../pages/auth/LoginPage'));
const UserProfile = lazy(() => import('../components/commerces/UserProfile'));

const withSuspense = (element: ReactElement) => (
  <Suspense fallback={<RouteFallback />}>{element}</Suspense>
);

// React Router 6.30 warns about the v7 transition behavior but its public
// TypeScript types do not expose this future flag yet.
const routerFutureConfig = {
  future: {
    v7_startTransition: true,
  },
} as any;

const router = createBrowserRouter(
  [
    {
      path: '/',
      element: withSuspense(<App />),
      errorElement: withSuspense(<NotFound />),
      children: [
        { index: true, element: withSuspense(<Home />) },
        { path: 'catalogo', element: withSuspense(<Catalog />) },
        { path: 'product/:slug', element: withSuspense(<ProductDetail />) },
        { path: 'favoritos', element: withSuspense(<WishlistPage />) },
        { path: 'motion-preview', element: withSuspense(<MotionPreviewPage />) },
        { path: 'nosotros', element: withSuspense(<BrandContentPage page="/nosotros" />) },
        { path: 'faq', element: withSuspense(<BrandContentPage page="/faq" />) },
        { path: 'contacto', element: withSuspense(<BrandContentPage page="/contacto" />) },
        { path: 'guia-de-tallas', element: withSuspense(<BrandContentPage page="/guia-de-tallas" />) },
        { path: 'envios', element: withSuspense(<BrandContentPage page="/envios" />) },
        {
          path: 'cambios-y-devoluciones',
          element: withSuspense(<BrandContentPage page="/cambios-y-devoluciones" />),
        },
        { path: 'privacidad', element: withSuspense(<BrandContentPage page="/privacidad" />) },
        { path: 'terminos', element: withSuspense(<BrandContentPage page="/terminos" />) },
        { path: 'cart', element: withSuspense(<Cart />) },
        { path: 'checkout', element: withSuspense(<Checkout />) },
        { path: 'order-success/:orderId', element: withSuspense(<OrderSuccess />) },
        { path: '*', element: withSuspense(<NotFound />) },
      ],
    },
    {
      path: '/commerce/login',
      element: withSuspense(<LoginPage />),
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
          element: withSuspense(<ShopPage />),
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
  ],
  routerFutureConfig,
);

export default router;
