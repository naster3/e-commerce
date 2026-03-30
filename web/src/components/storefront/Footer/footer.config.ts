export type FooterLinkItem = {
  label: string;
  href: string;
};

export const SHOP_LINKS: FooterLinkItem[] = [
  { label: 'Catalogo', href: '/catalogo' },
  { label: 'Novedades', href: '/catalogo?sort=newest' },
  { label: 'Favoritos', href: '/favoritos' },
  { label: 'Guia de tallas', href: '/guia-de-tallas' },
];

export const HELP_LINKS: FooterLinkItem[] = [
  { label: 'FAQ', href: '/faq' },
  { label: 'Contacto', href: '/contacto' },
  { label: 'Envios', href: '/envios' },
  { label: 'Cambios y devoluciones', href: '/cambios-y-devoluciones' },
];

export const LEGAL_LINKS: FooterLinkItem[] = [
  { label: 'Privacidad', href: '/privacidad' },
  { label: 'Terminos', href: '/terminos' },
  { label: 'Nosotros', href: '/nosotros' },
];
