export type ProductCardItem = {
  id?: string;
  _id?: string;
  slug?: string;
  name?: string;
  brand?: string;
  category?: string;
  price?: number | string;
  image?: string;
  images?: Array<string | { asset?: { url?: string }; url?: string }>;
  sizes?: string[];
  colors?: string[];
};

export type ProductCardProps = {
  product: ProductCardItem;
  delayMs?: number;
};

export type ProductDetailItem = ProductCardItem & {
  _id: string;
  stock?: number;
  description?: string;
};

export type ProductTab = 'description' | 'reviews' | 'shipping';

export type ProductDetailLoadStatus = 'loading' | 'ready' | 'error' | 'not-found';
