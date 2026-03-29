const DEFAULT_MONOLITH_URL = 'http://127.0.0.1:5000';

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

export const SANITY_PROJECT_ID = import.meta.env.VITE_SANITY_PROJECT_ID;
export const SANITY_DATASET = import.meta.env.VITE_SANITY_DATASET;
export const HAS_SANITY_CONFIG = Boolean(SANITY_PROJECT_ID && SANITY_DATASET);
