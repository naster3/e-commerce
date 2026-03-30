import { buildAddToCartPayload } from '../../components/storefront/product-card/helpers';
import type { ProductCardItem } from '../../components/storefront/product-card/types';
import { useCart } from './useCart';
import { getWishlistKey, useWishlist } from './useWishlist';

export function useProductCard(product: ProductCardItem) {
  const { addItem } = useCart();
  const { has, toggle } = useWishlist();

  const isSaved = has(product);
  const wishlistKey = getWishlistKey(product);

  const handleAdd = () => {
    void addItem(buildAddToCartPayload(product), { qty: 1 });
  };

  const handleToggleWishlist = () => {
    toggle(product);
  };

  return {
    isSaved,
    wishlistKey,
    handleAdd,
    handleToggleWishlist,
  };
}

export default useProductCard;
