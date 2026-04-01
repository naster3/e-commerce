export const DESKTOP_NAV_ITEMS = [
  { label: 'Novedades', href: '/catalogo?sort=newest' },
  { label: 'Mujer', href: '/catalogo?category=Mujer' },
  { label: 'Hombre', href: '/catalogo?category=Hombre' },
  { label: 'Best sellers', href: '/catalogo?sort=price-desc' },
  { label: 'Nosotros', href: '/nosotros' },
] as const;

export const MOBILE_NAV_ITEMS = [
  ...DESKTOP_NAV_ITEMS,
  { label: 'Favoritos', href: '/favoritos' },
  { label: 'FAQ', href: '/faq' },
] as const;

export const SEARCH_QUICK_TERMS = ['Vestidos', 'Sneakers', 'Outerwear', 'Bolsos'] as const;

export const TOP_UTILITY_MESSAGES = [
  'Envios rapidos en todo RD y cambios faciles en 30 dias',
  'Compra segura',
  'Soporte por WhatsApp',
] as const;

export const PROMO_UTILITY_MESSAGES = [
  'Curated drops semanales',
  'Looks listos para salir hoy',
  'Pagos seguros y entrega confiable',
] as const;

export const HEADER_ICON_BUTTON_CLASS =
  'icon-button header-icon-button relative inline-flex h-11 w-11 items-center justify-center rounded-full border border-[#d8cdc0] bg-white text-ink shadow-sm';

export const HEADER_ACCOUNT_BUTTON_CLASS =
  'inline-flex h-11 items-center justify-center rounded-full border border-[#d8cdc0] bg-white px-4 text-sm font-medium text-ink shadow-sm transition hover:border-[#c9b8a2] hover:bg-[#fff9f1]';
