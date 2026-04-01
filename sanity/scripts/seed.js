import { createReadStream } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { createClient } from '@sanity/client';
import products from '../seed/seed-data.js';

const loadEnvFile = async () => {
  try {
    const envUrl = new URL('../.env', import.meta.url);
    const envPath = fileURLToPath(envUrl);
    const content = await readFile(envPath, 'utf8');
    content.split(/\r?\n/).forEach((line) => {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith('#') || !trimmed.includes('=')) return;
      const [key, ...rest] = trimmed.split('=');
      if (!process.env[key]) {
        process.env[key] = rest.join('=').trim();
      }
    });
  } catch (error) {
    // Ignore if .env doesn't exist.
  }
};

await loadEnvFile();

const projectId = process.env.SANITY_STUDIO_PROJECT_ID;
const dataset = process.env.SANITY_STUDIO_DATASET;
const apiVersion = process.env.SANITY_STUDIO_API_VERSION || '2024-01-01';
const token = process.env.SANITY_SEED_TOKEN;

if (!projectId || !dataset) {
  console.error('Missing SANITY_STUDIO_PROJECT_ID or SANITY_STUDIO_DATASET');
  process.exit(1);
}

if (!token) {
  console.error('Missing SANITY_SEED_TOKEN (needs write access)');
  process.exit(1);
}

const endpoint = `https://${projectId}.api.sanity.io/v${apiVersion}/data/mutate/${dataset}`;
const client = createClient({
  projectId,
  dataset,
  apiVersion,
  token,
  useCdn: false,
});
const assetCache = new Map();

const uploadLocalImage = async (relativePath) => {
  if (!relativePath) {
    return null;
  }

  if (assetCache.has(relativePath)) {
    return assetCache.get(relativePath);
  }

  const fileUrl = new URL(relativePath, import.meta.url);
  const filename = fileURLToPath(fileUrl).split(/[/\\]/).pop() || 'fashion-image.jpg';
  const asset = await client.assets.upload('image', createReadStream(fileURLToPath(fileUrl)), {
    filename,
  });
  assetCache.set(relativePath, asset);
  return asset;
};

const buildProductDocument = async (product) => {
  const imageRefs = await Promise.all(
    (product.localImages || []).map(async (relativePath, index) => {
      const asset = await uploadLocalImage(relativePath);
      return asset
        ? {
            _key: `${product._id}-${index + 1}`,
            _type: 'image',
            asset: {
              _type: 'reference',
              _ref: asset._id,
            },
          }
        : null;
    }),
  );

  return {
    ...product,
    images: imageRefs.filter(Boolean),
  };
};

const run = async () => {
  console.log(`Seeding ${products.length} products into ${projectId}/${dataset}...`);
  const productDocuments = await Promise.all(products.map((product) => buildProductDocument(product)));
  const mutations = productDocuments.map(({ localImages, ...product }) => ({ createOrReplace: product }));
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ mutations }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Seed failed: ${response.status} ${text}`);
  }

  const result = await response.json();
  result?.results?.forEach((item, index) => {
    const source = productDocuments[index];
    const name = source?.name || item?.document?.name || item?.id || `product-${index + 1}`;
    const action = item?.operation || 'processed';
    console.log(`- ${action}: ${name}`);
  });

  console.log('Done.');
};

run().catch((error) => {
  console.error(error);
  process.exit(1);
});
