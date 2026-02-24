
import imageUrlBuilder from '@sanity/image-url';
import { HAS_SANITY_CONFIG, SANITY_DATASET, SANITY_PROJECT_ID } from './config';

type ProductLike = Record<string, any>;
type ImageOptions = {
  width?: number;
  height?: number;
  quality?: number;
  format?: 'jpg' | 'pjpg' | 'png' | 'webp' | 'avif';
  fit?: 'clip' | 'crop' | 'fill' | 'fillmax' | 'max' | 'scale' | 'min';
};

const builder = HAS_SANITY_CONFIG
  ? imageUrlBuilder({
      projectId: SANITY_PROJECT_ID,
      dataset: SANITY_DATASET,
    })
  : null;

export function urlFor(source: any) {
  return builder ? builder.image(source) : null;
}

export function getProductImageUrl(product: ProductLike, options: ImageOptions = {}) {
  const {
    width = 400,
    height = 400,
    quality = 80,
    format = 'webp',
    fit = 'crop',
  } = options;

  const placeholder =
    'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=400&fit=crop';

  try {
    if (builder && (product.image?.asset?._ref || product.image?.asset?._id)) {
      const imageBuilder = urlFor(product.image);
      if (!imageBuilder) return placeholder;
      return imageBuilder
        .width(width)
        .height(height)
        .quality(quality)
        .format(format as any)
        .fit(fit as any)
        .url();
    }

    if (product.image?.asset?.url) {
      return product.image.asset.url;
    }

    if (typeof product.image === 'string' && product.image.startsWith('http')) {
      return product.image;
    }

    if (builder && (product.mainImage?.asset?._ref || product.mainImage?.asset?._id)) {
      const imageBuilder = urlFor(product.mainImage);
      if (!imageBuilder) return placeholder;
      return imageBuilder
        .width(width)
        .height(height)
        .quality(quality)
        .format(format as any)
        .fit(fit as any)
        .url();
    }

    return placeholder;
  } catch (error) {
    console.error('Error construyendo URL de imagen:', error);
    return placeholder;
  }
}

export function getProductGalleryUrls(product: ProductLike, options: ImageOptions = {}) {
  const images = product.images || product.gallery || [];

  return images
    .map((image: any) => {
      try {
        if (builder && (image?.asset?._ref || image?.asset?._id)) {
          const imageBuilder = urlFor(image);
          if (!imageBuilder) return null;
          return imageBuilder
            .width(options.width ?? 800)
            .height(options.height ?? 800)
            .quality(options.quality ?? 90)
            .format((options.format ?? 'webp') as any)
            .url();
        }
        return image?.asset?.url || image;
      } catch (error) {
        console.error('Error construyendo URL de galeria:', error);
        return null;
      }
    })
    .filter(Boolean);
}

export function getThumbnailUrl(product: ProductLike) {
  return getProductImageUrl(product, {
    width: 100,
    height: 100,
    quality: 60,
    format: 'webp',
  });
}

export function getHighResUrl(product: ProductLike) {
  return getProductImageUrl(product, {
    width: 1200,
    height: 1200,
    quality: 95,
    format: 'jpg',
  });
}

export function preloadImage(url: string) {
  const link = document.createElement('link');
  link.rel = 'preload';
  link.as = 'image';
  link.href = url;
  document.head.appendChild(link);
}

export default {
  urlFor,
  getProductImageUrl,
  getProductGalleryUrls,
  getThumbnailUrl,
  getHighResUrl,
  preloadImage,
};
