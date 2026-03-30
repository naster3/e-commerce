import { Menu } from 'lucide-react';
import { useHeader } from '../../../app/hooks';
import HeaderActions from './HeaderActions';
import HeaderLogo from './HeaderLogo';
import HeaderMobileMenu from './HeaderMobileMenu';
import HeaderNav from './HeaderNav';
import HeaderUtilityStrips from './HeaderUtilityStrips';
import { MOBILE_NAV_ITEMS } from './header.config';

const Header = () => {
  const {
    activeSearchTerm,
    cartBadgeRef,
    closeMobileMenu,
    closeSearch,
    count,
    headerRef,
    handleSearchChange,
    isDesktopSearchLayout,
    mobileMenuOpen,
    mobileMenuRef,
    renderMobileMenu,
    renderSearchPanel,
    searchOpen,
    searchPanelMobileTop,
    searchPanelRef,
    searchRootRef,
    toggleMobileMenu,
    toggleSearch,
    wishlistBadgeRef,
    wishlistCount,
  } = useHeader();

  return (
    <header
      ref={headerRef}
      className="sticky top-0 z-40 border-b border-[#eadfce] bg-[#f8f1e7]/95 backdrop-blur"
    >
      <HeaderUtilityStrips />

      <div className="container-shell py-4">
        <div className="relative flex items-center justify-between gap-3">
          <button
            type="button"
            onClick={toggleMobileMenu}
            className="icon-button inline-flex h-11 w-11 items-center justify-center rounded-full border border-[#d8cdc0] bg-white md:hidden"
            aria-label="Abrir menu"
            aria-expanded={mobileMenuOpen}
          >
            <Menu className="h-5 w-5 text-ink" />
          </button>

          <div className="flex min-w-0 flex-1 items-center gap-6">
            <HeaderLogo />
            <HeaderNav />
          </div>

          <HeaderActions
            activeSearchTerm={activeSearchTerm}
            cartBadgeRef={cartBadgeRef}
            count={count}
            isDesktopSearchLayout={isDesktopSearchLayout}
            onCloseSearch={closeSearch}
            onSearchChange={handleSearchChange}
            onToggleSearch={toggleSearch}
            renderSearchPanel={renderSearchPanel}
            searchOpen={searchOpen}
            searchPanelMobileTop={searchPanelMobileTop}
            searchPanelRef={searchPanelRef}
            searchRootRef={searchRootRef}
            wishlistBadgeRef={wishlistBadgeRef}
            wishlistCount={wishlistCount}
          />
        </div>

        {renderMobileMenu ? (
          <HeaderMobileMenu
            menuRef={mobileMenuRef}
            links={MOBILE_NAV_ITEMS}
            onNavigate={closeMobileMenu}
          />
        ) : null}
      </div>
    </header>
  );
};

export default Header;

