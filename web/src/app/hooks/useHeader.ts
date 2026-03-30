import { animate } from 'animejs';
import { useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import useAnimatedPresence from '../../shared/motion/useAnimatedPresence';
import { useUIStore } from '../state/uiStore';
import { useCart } from './useCart';
import useHeaderBadgeAnimation from './useHeaderBadgeAnimation';
import { useWishlist } from './useWishlist';

const useHeader = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { count } = useCart();
  const { count: wishlistCount } = useWishlist();
  const [searchOpen, setSearchOpen] = useState(false);
  const [isDesktopSearchLayout, setIsDesktopSearchLayout] = useState(false);
  const [searchPanelMobileTop, setSearchPanelMobileTop] = useState(0);
  const headerRef = useRef<HTMLElement | null>(null);
  const searchRootRef = useRef<HTMLDivElement | null>(null);
  const searchPanelRef = useRef<HTMLDivElement | null>(null);
  const mobileMenuRef = useRef<HTMLDivElement | null>(null);
  const cartBadgeRef = useRef<HTMLSpanElement | null>(null);
  const wishlistBadgeRef = useRef<HTMLSpanElement | null>(null);
  const mobileMenuOpen = useUIStore((state) => state.mobileMenuOpen);
  const toggleMobileMenu = useUIStore((state) => state.toggleMobileMenu);
  const closeMobileMenu = useUIStore((state) => state.closeMobileMenu);
  const activeSearchTerm = location.pathname === '/catalogo' ? searchParams.get('q') || '' : '';

  const renderSearchPanel = useAnimatedPresence({
    open: searchOpen,
    nodeRef: searchPanelRef,
    enterDuration: 420,
    exitDuration: 260,
    enterOffsetY: -14,
    exitOffsetY: -10,
    exitScale: 0.98,
  });

  const renderMobileMenu = useAnimatedPresence({
    open: mobileMenuOpen,
    nodeRef: mobileMenuRef,
    enterDuration: 380,
    exitDuration: 260,
    enterOffsetY: -14,
    exitOffsetY: -10,
    exitScale: 0.985,
  });

  useHeaderBadgeAnimation(count, cartBadgeRef);
  useHeaderBadgeAnimation(wishlistCount, wishlistBadgeRef);

  useEffect(() => {
    const updateOffsets = () => {
      const headerHeight = headerRef.current?.offsetHeight ?? 0;
      setIsDesktopSearchLayout(window.innerWidth >= 768);
      setSearchPanelMobileTop(headerHeight + 12);
    };

    updateOffsets();
    window.addEventListener('resize', updateOffsets);

    return () => {
      window.removeEventListener('resize', updateOffsets);
    };
  }, []);

  useEffect(() => {
    const headerNode = headerRef.current;
    if (!headerNode || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      return;
    }

    headerNode.style.opacity = '0';
    headerNode.style.transform = 'translate3d(0, 12px, 0)';

    const animation = animate(headerNode, {
      opacity: [0, 1],
      y: [12, 0],
      duration: 560,
      ease: 'outExpo',
    });

    return () => {
      animation.cancel();
    };
  }, []);

  useEffect(() => {
    const handlePointerDown = (event: MouseEvent) => {
      if (!searchRootRef.current) return;
      if (!searchRootRef.current.contains(event.target as Node)) {
        setSearchOpen(false);
      }
    };

    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setSearchOpen(false);
      }
    };

    document.addEventListener('mousedown', handlePointerDown);
    document.addEventListener('keydown', handleEscape);

    return () => {
      document.removeEventListener('mousedown', handlePointerDown);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  const closeSearch = () => {
    setSearchOpen(false);
  };

  const toggleSearch = () => {
    setSearchOpen((value) => !value);
  };

  const handleSearchChange = (value: string) => {
    const normalizedValue = value.trim();
    const nextSearchParams = new URLSearchParams(
      location.pathname === '/catalogo' ? searchParams : undefined
    );

    if (normalizedValue) {
      nextSearchParams.set('q', normalizedValue);
    } else {
      nextSearchParams.delete('q');
    }

    const nextQuery = nextSearchParams.toString();
    navigate(
      {
        pathname: '/catalogo',
        search: nextQuery ? `?${nextQuery}` : '',
      },
      { replace: location.pathname === '/catalogo' }
    );
    closeMobileMenu();
  };

  return {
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
  };
};

export default useHeader;
