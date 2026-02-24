import { createClient } from '@sanity/client';
import imageUrlBuilder from '@sanity/image-url';

const SANITY_CONFIG_ERROR =
  'SANITY_CONFIG_MISSING: define VITE_SANITY_PROJECT_ID y VITE_SANITY_DATASET en web/.env';

type SanityFetch = <T = unknown>(
  query: string,
  params?: Record<string, unknown>
) => Promise<T>;

type SanityClientLike = {
  fetch: SanityFetch;
};

const config = {
  projectId: import.meta.env.VITE_SANITY_PROJECT_ID,
  dataset: import.meta.env.VITE_SANITY_DATASET,
  apiVersion: import.meta.env.VITE_SANITY_API_VERSION || '2024-01-01',
  useCdn: true,
  token: import.meta.env.VITE_SANITY_TOKEN || undefined,
};

const hasConfig = Boolean(config.projectId && config.dataset);

if (!hasConfig) {
  console.error(SANITY_CONFIG_ERROR);
}

const projectDetails = {
  projectId: String(config.projectId || ''),
  dataset: String(config.dataset || ''),
};

export const sanityClient: SanityClientLike = hasConfig
  ? (createClient(config) as unknown as SanityClientLike)
  : {
      fetch: async () => {
        throw new Error(SANITY_CONFIG_ERROR);
      },
    };

const builder = hasConfig ? imageUrlBuilder(projectDetails) : null;

export const urlFor = (source: unknown) => (builder ? builder.image(source as any) : null);
