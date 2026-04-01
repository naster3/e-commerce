import { Heart, Search, ShoppingBag, UserRound, X } from 'lucide-react';
import { Link } from 'react-router-dom';
import useAuthSession from '../../../app/useAuthSession';
import HeaderSearchPanel from './HeaderSearchPanel';
import { HEADER_ACCOUNT_BUTTON_CLASS, HEADER_ICON_BUTTON_CLASS } from './header.config';

type HeaderActionsProps = {
  activeSearchTerm: string;
  cartBadgeRef: React.RefObject<HTMLSpanElement | null>;
  count: number;
  isDesktopSearchLayout: boolean;
  onCloseSearch: () => void;
  onSearchChange: (value: string) => void;
  onToggleSearch: () => void;
  renderSearchPanel: boolean;
  searchOpen: boolean;
  searchPanelMobileTop: number;
  searchPanelRef: React.RefObject<HTMLDivElement | null>;
  searchRootRef: React.RefObject<HTMLDivElement | null>;
  wishlistBadgeRef: React.RefObject<HTMLSpanElement | null>;
  wishlistCount: number;
};

const formatCount = (count: number) => (count > 99 ? '99+' : count);

const HeaderActions = ({
  activeSearchTerm,
  cartBadgeRef,
  count,
  isDesktopSearchLayout,
  onCloseSearch,
  onSearchChange,
  onToggleSearch,
  renderSearchPanel,
  searchOpen,
  searchPanelMobileTop,
  searchPanelRef,
  searchRootRef,
  wishlistBadgeRef,
  wishlistCount,
}: HeaderActionsProps) => {
  const { isAuthenticated } = useAuthSession();
  const accountHref = isAuthenticated ? '/commerce/profile' : '/commerce/login';

  return (
    <div className="flex items-center gap-2">
      <div className="hidden items-center gap-2 lg:flex">
        {isAuthenticated ? (
          <Link to={accountHref} className={HEADER_ACCOUNT_BUTTON_CLASS}>
            Mi cuenta
          </Link>
        ) : (
          <>
            <Link to="/commerce/login" className={HEADER_ACCOUNT_BUTTON_CLASS}>
              Entrar
            </Link>
            <Link to="/commerce/login?mode=register" className={HEADER_ACCOUNT_BUTTON_CLASS}>
              Crear cuenta
            </Link>
          </>
        )}
      </div>

      <div ref={searchRootRef} className="relative">
        <button
          type="button"
          className={HEADER_ICON_BUTTON_CLASS}
          aria-label={searchOpen ? 'Cerrar buscador' : 'Abrir buscador'}
          aria-expanded={searchOpen}
          onClick={onToggleSearch}
        >
          {searchOpen ? <X className="h-5 w-5" /> : <Search className="h-5 w-5" />}
        </button>

        {renderSearchPanel ? (
          <HeaderSearchPanel
            panelRef={searchPanelRef}
            isDesktopLayout={isDesktopSearchLayout}
            mobileTop={searchPanelMobileTop}
            activeSearchTerm={activeSearchTerm}
            onSearchChange={onSearchChange}
            onClose={onCloseSearch}
          />
        ) : null}
      </div>

      <Link to="/favoritos" className={HEADER_ICON_BUTTON_CLASS} aria-label="Favoritos">
        <Heart className="h-5 w-5" />
        {wishlistCount > 0 ? (
          <span ref={wishlistBadgeRef} className="header-count-badge">
            {formatCount(wishlistCount)}
          </span>
        ) : null}
      </Link>

      <Link to="/cart" className={HEADER_ICON_BUTTON_CLASS} aria-label="Carrito">
        <ShoppingBag className="h-5 w-5" />
        {count > 0 ? (
          <span ref={cartBadgeRef} className="header-count-badge">
            {formatCount(count)}
          </span>
        ) : null}
      </Link>

      <Link to={accountHref} className={HEADER_ICON_BUTTON_CLASS} aria-label="Cuenta">
        <UserRound className="h-5 w-5" />
      </Link>
    </div>
  );
};

export default HeaderActions;
