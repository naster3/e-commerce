import type { ProductCardItem } from '../product-card';

export type WishlistProduct = ProductCardItem & { _id: string };

export type WishlistStatus = 'loading' | 'ready' | 'error';
