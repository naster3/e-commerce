import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { buildAddToCartPayload } from '../../components/storefront/product-card/helpers';
import type { ProductTab } from '../../components/storefront/product-card/types';
import { useCart } from './useCart';
import { useProductDetailData } from './useProductDetailData';
import { useWishlist } from './useWishlist';

export function useProductDetailPage() {
  const { slug } = useParams();
  const { addItem } = useCart();
  const { has, toggle } = useWishlist();
  const { product, related, status, images, loadData } = useProductDetailData(slug);

  const [activeImage, setActiveImage] = useState('');
  const [selectedSize, setSelectedSize] = useState('');
  const [selectedColor, setSelectedColor] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [activeTab, setActiveTab] = useState<ProductTab>('description');
  const [renderedTab, setRenderedTab] = useState<ProductTab>('description');

  useEffect(() => {
    if (!product) return;
    setActiveImage(images[0] || product.image || '/placeholder.svg');
    if (Array.isArray(product.sizes) && product.sizes.length > 0) {
      setSelectedSize(String(product.sizes[0]));
    }
    if (Array.isArray(product.colors) && product.colors.length > 0) {
      setSelectedColor(String(product.colors[0]));
    }
  }, [images, product]);

  useEffect(() => {
    if (activeTab !== renderedTab) {
      const timeoutId = window.setTimeout(() => setRenderedTab(activeTab), 180);
      return () => window.clearTimeout(timeoutId);
    }
    return undefined;
  }, [activeTab, renderedTab]);

  const handleAdd = () => {
    if (!product) return;

    void addItem(buildAddToCartPayload(product, { image: activeImage, images }), {
      size: selectedSize || product.sizes?.[0],
      color: selectedColor || product.colors?.[0],
      qty: quantity,
    });
  };

  const fallbackStatus = status === 'ready' ? 'not-found' : status;
  const isSaved = product ? has(product) : false;

  return {
    product,
    related,
    status,
    fallbackStatus,
    images,
    loadData,
    activeImage,
    selectedSize,
    selectedColor,
    quantity,
    activeTab,
    renderedTab,
    isSaved,
    setActiveImage,
    setSelectedSize,
    setSelectedColor,
    setActiveTab,
    decreaseQuantity: () => setQuantity((value) => Math.max(1, value - 1)),
    increaseQuantity: () => setQuantity((value) => Math.min(10, value + 1)),
    toggleWishlist: () => {
      if (!product) return;
      toggle(product);
    },
    handleAdd,
  };
}

export default useProductDetailPage;
