import imageUrlBuilder from '@sanity/image-url';
import { MONOLITH_BASE_URL } from '../shared/config';
import { getProductBySlugQuery, getProductsQuery } from './sanity.queries';

const SANITY_CONFIG_ERROR =
  'SANITY_CONFIG_MISSING: define VITE_SANITY_PROJECT_ID y VITE_SANITY_DATASET en web/.env';

type SanityFetch = <T = unknown>(
  query: string,
  params?: Record<string, unknown>
) => Promise<T>;

type SanityClientLike = {
  fetch: SanityFetch;
};

type ApiEnvelope<T> = {
  success?: boolean;
  data?: T;
};

const config = {
  projectId: import.meta.env.VITE_SANITY_PROJECT_ID,
  dataset: import.meta.env.VITE_SANITY_DATASET,
};

const hasConfig = Boolean(config.projectId && config.dataset);

if (!hasConfig) {
  console.error(SANITY_CONFIG_ERROR);
}

const projectDetails = {
  projectId: String(config.projectId || ''),
  dataset: String(config.dataset || ''),
};

const extractPayload = <T>(payload: T | ApiEnvelope<T>): T => {
  if (
    payload &&
    typeof payload === 'object' &&
    'success' in (payload as Record<string, unknown>) &&
    'data' in (payload as Record<string, unknown>)
  ) {
    return (payload as ApiEnvelope<T>).data as T;
  }

  return payload as T;
};

const fetchJson = async <T>(input: string): Promise<T> => {
  const response = await fetch(input);
  if (!response.ok) {
    throw new Error(`Catalog request failed: ${response.status}`);
  }

  const payload = (await response.json()) as T | ApiEnvelope<T>;
  return extractPayload(payload);
};

const fetchProducts = async <T = unknown>(): Promise<T> => {
  const url = new URL(`${MONOLITH_BASE_URL}/catalog/api/products/`);
  url.searchParams.set('limit', '200');
  return fetchJson<T>(url.toString());
};

const fetchProductBySlug = async <T = unknown>(
  params?: Record<string, unknown>
): Promise<T | null> => {
  const slug = String(params?.slug || '').trim();
  if (!slug) {
    return null;
  }

  const products = await fetchProducts<Array<{ _id?: string; slug?: string }>>();
  const match =
    Array.isArray(products)
      ? products.find((product) => String(product.slug || '') === slug)
      : null;

  if (!match?._id) {
    return null;
  }

  return fetchJson<T>(`${MONOLITH_BASE_URL}/catalog/api/products/${match._id}`);
};

export const sanityClient: SanityClientLike = {
  fetch: async <T = unknown>(query: string, params?: Record<string, unknown>) => {
    if (query === getProductsQuery) {
      return fetchProducts<T>();
    }

    if (query === getProductBySlugQuery) {
      return fetchProductBySlug<T>(params) as Promise<T>;
    }

    throw new Error(`Unsupported catalog query for browser client: ${query.slice(0, 40)}`);
  },
};

const builder = hasConfig ? imageUrlBuilder(projectDetails) : null;

export const urlFor = (source: unknown) => (builder ? builder.image(source as never) : null);
