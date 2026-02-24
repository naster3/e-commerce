import { defineConfig } from 'sanity';
import { deskTool } from 'sanity/desk';
import { visionTool } from '@sanity/vision';
import { schemaTypes } from './schemaTypes/index.js';

const projectId =
  import.meta.env.SANITY_STUDIO_PROJECT_ID ?? process.env.SANITY_PROJECT_ID;
const dataset =
  import.meta.env.SANITY_STUDIO_DATASET ?? process.env.SANITY_DATASET;
const apiVersion =
  import.meta.env.SANITY_STUDIO_API_VERSION ??
  process.env.SANITY_API_VERSION ??
  '2024-01-01';

export default defineConfig({
  name: 'naster-shoes-studio',
  title: 'Naster Shoes Studio',
  projectId,
  dataset,
  apiVersion,
  plugins: [deskTool(), visionTool()],
  schema: {
    types: schemaTypes,
  },
});
