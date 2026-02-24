import { NavLink, Outlet } from 'react-router-dom';
import { useCart } from './hooks/useCart';
import { hasAccessToken } from '../shared/authStorage';

const navItemClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-full px-4 py-2 text-sm font-medium transition-colors ${isActive ? 'bg-primary-600 text-white' : 'text-slate-600 hover:bg-slate-100'
  }`;

const CommerceShell = () => {
  const { count } = useCart();
  const isAuthenticated = hasAccessToken();

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="sticky top-0 z-30">
        <div className="border-b border-slate-200 bg-white/95 backdrop-blur">
          <div className="mx-auto flex w-full max-w-7xl items-center justify-between gap-4 px-4 py-3">
            <div className="flex items-center gap-2">
              <NavLink to="/commerce/shop" className="text-base font-semibold text-slate-900">
                Commerce
              </NavLink>
              <span className="hidden text-xs text-slate-400 sm:inline">/ Monolito</span>
            </div>
            <nav className="flex flex-wrap items-center gap-2">
              <NavLink to="/commerce/shop" className={navItemClass}>
                Tienda
              </NavLink>
              <NavLink to="/commerce/cart" className={navItemClass}>
                Carrito ({count})
              </NavLink>
              <NavLink to="/commerce/orders" className={navItemClass}>
                Ordenes
              </NavLink>
              <NavLink to="/commerce/checkout" className={navItemClass}>
                Checkout
              </NavLink>
              {isAuthenticated ? (
                <NavLink to="/commerce/profile" className={navItemClass}>
                  Perfil
                </NavLink>
              ) : (
                <NavLink to="/commerce/login" className={navItemClass}>
                  Login
                </NavLink>
              )}
            </nav>
          </div>
        </div>
      </div>
      <Outlet />
    </div>
  );
};

const CommerceLayout = () => <CommerceShell />;

export default CommerceLayout;
