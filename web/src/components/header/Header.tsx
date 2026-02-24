import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Menu, ShoppingBag } from 'lucide-react';
import HeaderLogo from './HeaderLogo';
import HeaderNav from './HeaderNav';
import HeaderSearch from './HeaderSearch';
import { useCart } from '../../app/hooks/useCart';
import { useUIStore } from '../../app/state/uiStore';

type HeaderProps = {
  searchTerm?: string;
  setSearchTerm?: (value: string) => void;
};

const Header = ({ searchTerm, setSearchTerm }: HeaderProps) => {
  const location = useLocation();
  const navigate = useNavigate();
  const { count } = useCart();
  const uiSearchTerm = useUIStore((state) => state.searchTerm);
  const uiSetSearchTerm = useUIStore((state) => state.setSearchTerm);
  const mobileMenuOpen = useUIStore((state) => state.mobileMenuOpen);
  const toggleMobileMenu = useUIStore((state) => state.toggleMobileMenu);
  const closeMobileMenu = useUIStore((state) => state.closeMobileMenu);

  const activeSearchTerm = typeof searchTerm === 'string' ? searchTerm : uiSearchTerm;

  const handleSearchChange = (value: string) => {
    if (setSearchTerm) {
      setSearchTerm(value);
    } else {
      uiSetSearchTerm(value);
    }
    if (location.pathname !== '/catalogo') {
      navigate('/catalogo', { replace: true });
    }
    closeMobileMenu();
  };

  return (
    <header className="sticky top-0 z-30 border-b border-line bg-sand/95 backdrop-blur">
      <div className="container-shell py-4">
        <div className="flex items-center justify-between gap-3">
          <button
            type="button"
            onClick={toggleMobileMenu}
            className="inline-flex h-11 w-11 items-center justify-center rounded-xl border border-line bg-surface md:hidden"
            aria-label="Abrir menu"
            aria-expanded={mobileMenuOpen}
          >
            <Menu className="h-5 w-5 text-ink" />
          </button>
          <HeaderLogo />
          <HeaderNav />
          <Link
            to="/cart"
            className="relative inline-flex h-11 w-11 items-center justify-center rounded-xl border border-line bg-surface text-ink"
            aria-label="Carrito"
          >
            <ShoppingBag className="h-5 w-5" />
            {count > 0 && (
              <span className="absolute -right-1 -top-1 inline-flex min-h-5 min-w-5 items-center justify-center rounded-full bg-primary-500 px-1 text-xs font-semibold text-white">
                {count > 99 ? '99+' : count}
              </span>
            )}
          </Link>
        </div>
        <div className="mt-4">
          <HeaderSearch value={activeSearchTerm} onChange={handleSearchChange} />
        </div>
        {mobileMenuOpen && (
          <div className="mt-4 space-y-2 rounded-xl border border-line bg-surface p-3 md:hidden">
            <Link to="/catalogo" className="block rounded-lg px-3 py-2 text-sm font-medium text-ink" onClick={closeMobileMenu}>
              Shop
            </Link>
            <Link to="/catalogo?category=Mujer" className="block rounded-lg px-3 py-2 text-sm font-medium text-ink" onClick={closeMobileMenu}>
              Mujer
            </Link>
            <Link to="/catalogo?category=Hombre" className="block rounded-lg px-3 py-2 text-sm font-medium text-ink" onClick={closeMobileMenu}>
              Hombre
            </Link>
            <Link to="/catalogo?sort=price-desc" className="block rounded-lg px-3 py-2 text-sm font-medium text-ink" onClick={closeMobileMenu}>
              Ofertas
            </Link>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;
