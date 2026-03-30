const DEFAULT_MONOLITH_URL = 'http://127.0.0.1:5000';
const DEFAULT_WHATSAPP_NUMBER = '18295550123';

const isProduction = import.meta.env.PROD;
const configuredMonolithUrl = (import.meta.env.VITE_MONOLITH_URL || '').trim();
const browserHostname =
  typeof window !== 'undefined' ? window.location.hostname.toLowerCase() : '';
const isLocalBrowser =
  browserHostname === 'localhost' || browserHostname === '127.0.0.1';

if (isProduction && !configuredMonolithUrl && !isLocalBrowser) {
  throw new Error(
    'Missing VITE_MONOLITH_URL in production. Define it in the frontend environment.'
  );
}

export const MONOLITH_BASE_URL = (configuredMonolithUrl || DEFAULT_MONOLITH_URL).replace(
  /\/+$/,
  ''
);

export const AUTH_BASE_URL = `${MONOLITH_BASE_URL}/auth`;
export const WHATSAPP_NUMBER = (import.meta.env.VITE_WHATSAPP_NUMBER || DEFAULT_WHATSAPP_NUMBER)
  .replace(/[^\d]/g, '');
export const WHATSAPP_BASE_URL = `https://wa.me/${WHATSAPP_NUMBER}`;

export const buildWhatsAppUrl = (message: string) =>
  `${WHATSAPP_BASE_URL}?text=${encodeURIComponent(message)}`;

export const buildWhatsAppProductUrl = (productName: string, slug?: string) => {
  const productUrl =
    typeof window !== 'undefined' && slug
      ? `${window.location.origin}/product/${slug}`
      : '';

  const message = [
    `Hola, quiero pedir mas informacion sobre ${productName}.`,
    productUrl ? `Producto: ${productUrl}` : '',
  ]
    .filter(Boolean)
    .join(' ');

  return buildWhatsAppUrl(message);
};

export const SANITY_PROJECT_ID = import.meta.env.VITE_SANITY_PROJECT_ID;
export const SANITY_DATASET = import.meta.env.VITE_SANITY_DATASET;
export const HAS_SANITY_CONFIG = Boolean(SANITY_PROJECT_ID && SANITY_DATASET);
