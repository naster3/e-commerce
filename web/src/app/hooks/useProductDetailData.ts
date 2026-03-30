import { useCallback, useEffect, useMemo, useState } from 'react';
import { getProductImages } from '../../components/storefront/product-card/helpers';
import type {
  ProductDetailItem,
  ProductDetailLoadStatus,
} from '../../components/storefront/product-card/types';
import productService from '../../shared/services/productService';

export function useProductDetailData(slug?: string) {
  const [product, setProduct] = useState<ProductDetailItem | null>(null);
  const [related, setRelated] = useState<ProductDetailItem[]>([]);
  const [status, setStatus] = useState<ProductDetailLoadStatus>('loading');

  const loadData = useCallback(async () => {
    try {
      setStatus('loading');
      const [item, allProducts] = await Promise.all([
        slug ? productService.getProductBySlug(slug) : Promise.resolve(null),
        productService.getProducts({ limit: 200 }),
      ]);

      if (!item) {
        setProduct(null);
        setRelated([]);
        setStatus('not-found');
        return;
      }

      const normalized = item as ProductDetailItem;
      setProduct(normalized);
      setStatus('ready');

      const pool = Array.isArray(allProducts) ? (allProducts as ProductDetailItem[]) : [];
      setRelated(pool.filter((candidate) => candidate.slug !== slug).slice(0, 4));
    } catch {
      setStatus('error');
    }
  }, [slug]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const images = useMemo(() => getProductImages(product), [product]);

  return {
    product,
    related,
    status,
    images,
    loadData,
  };
}
