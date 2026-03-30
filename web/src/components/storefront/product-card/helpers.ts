import type { ProductCardItem, ProductDetailItem } from './types';

export const PRODUCT_CARD_DESCRIPTION =
  'Pieza versatil con presencia limpia, fit actual y compra lista para repetir.';

export function getProductImages(product: Pick<ProductCardItem, 'images'> | null | undefined): string[] {
  return (product?.images || [])
    .map((image) => (typeof image === 'string' ? image : image?.asset?.url || image?.url || ''))
    .filter(Boolean);
}

export function getCompareAtPrice(price?: number | string) {
  return Math.round(Number(price || 0) * 1.16);
}

export function getStockText(product: ProductDetailItem | null) {
  return product?.stock && product.stock <= 3
    ? `Quedan ${product.stock} unidades`
    : 'Disponible para envio inmediato';
}

type BuildAddToCartPayloadOptions = {
  image?: string;
  images?: string[];
};

export function buildAddToCartPayload(
  product: ProductCardItem,
  options?: BuildAddToCartPayloadOptions
) {
  const images = options?.images || getProductImages(product);

  return {
    id: product.id || product._id,
    _id: product._id || product.id,
    slug: product.slug,
    name: product.name,
    price: Number(product.price || 0),
    image: options?.image || product.image,
    images,
    sizes: product.sizes,
    colors: product.colors,
  };
}

export function buildProductHref(slug?: string) {
  return `/product/${slug}`;
}
