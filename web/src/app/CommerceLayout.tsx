import {
  ArrowUpRight,
  LayoutGrid,
  PackageSearch,
  ShoppingBag,
  UserRound,
} from 'lucide-react';
import { NavLink, Outlet } from 'react-router-dom';
import { useCart } from './hooks/useCart';
import { useAuthSession } from './useAuthSession';

const navItemClass = ({ isActive }: { isActive: boolean }) =>
  [
    'inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm font-semibold transition-all',
    isActive
      ? 'border-[#171717] bg-[#171717] text-white shadow-[0_14px_28px_rgba(23,23,23,0.16)]'
      : 'border-[#d9cfbf] bg-white/80 text-[#49413a] hover:border-[#171717]/20 hover:bg-white',
  ].join(' ');

const commerceLinks = [
  { to: '/commerce/shop', label: 'Tienda', Icon: LayoutGrid },
  { to: '/commerce/orders', label: 'Ordenes', Icon: PackageSearch },
  { to: '/commerce/checkout', label: 'Checkout', Icon: ShoppingBag },
  { to: '/commerce/profile', label: 'Perfil', Icon: UserRound },
] as const;

const CommerceShell = () => {
  const { count } = useCart();
  const { isAuthenticated } = useAuthSession();

  return (
    <div className="min-h-screen bg-sand">
      <div className="sticky top-0 z-30 border-b border-[#eadfce] bg-[#f8f1e7]/92 backdrop-blur-xl">
        <div className="container-shell py-4 md:py-5">
          <div className="flex flex-col gap-5">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
              <div className="space-y-3">
                <p className="eyebrow">Commerce privado</p>
                <div className="flex flex-wrap items-center gap-3">
                  <NavLink
                    to="/commerce/shop"
                    className="font-serif text-3xl leading-none text-ink transition hover:text-black md:text-4xl"
                  >
                    Naster account
                  </NavLink>
                  <span className="rounded-full border border-[#d9cfbf] bg-white/70 px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-[#5d544b]">
                    Carrito {count}
                  </span>
                  <span className="rounded-full border border-[#d9cfbf] bg-white/55 px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-[#73665b]">
                    {isAuthenticated ? 'Sesion activa' : 'Sesion cerrada'}
                  </span>
                </div>
                <p className="max-w-2xl text-sm text-slate-600 md:text-base">
                  La misma tienda editorial, pero con seguimiento de ordenes, checkout rapido y
                  perfil privado para comprar sin salir del lenguaje de marca.
                </p>
              </div>

              <nav className="flex flex-wrap items-center gap-2">
                {commerceLinks.map(({ to, label, Icon }) => (
                  <NavLink key={to} to={to} className={navItemClass}>
                    <Icon className="h-4 w-4" />
                    {label}
                  </NavLink>
                ))}
              </nav>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#e5ddd2] pt-4 text-sm text-slate-600">
              <p className="max-w-2xl">
                Tus vistas privadas heredan la estetica de storefront y solo revelan lo operativo
                cuando entras con sesion.
              </p>
              <NavLink
                to="/catalogo"
                className="inline-flex items-center gap-2 font-semibold uppercase tracking-[0.16em] text-[#3f3a35] transition hover:text-black"
              >
                Volver a la tienda publica
                <ArrowUpRight className="h-4 w-4" />
              </NavLink>
            </div>
          </div>
        </div>
      </div>
      <Outlet />
    </div>
  );
};

const CommerceLayout = () => <CommerceShell />;

export default CommerceLayout;
