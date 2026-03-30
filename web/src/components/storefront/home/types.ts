import type { ProductCardItem } from '../product-card';

export type HomeProduct = ProductCardItem & { _id: string };

export type HomeStatus = 'loading' | 'ready' | 'error';

export type HomeCategorySpotlight = {
  title: string;
  description: string;
  href: string;
  image: string;
};

export type HomeTestimonial = {
  author: string;
  role: string;
  city: string;
  product: string;
  rating: number;
  quote: string;
};
