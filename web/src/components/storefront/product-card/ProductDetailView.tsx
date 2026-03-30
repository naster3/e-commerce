import ProductDetailBreadcrumbs from './ProductDetailBreadcrumbs';
import ProductGallery from './ProductGallery';
import ProductInfoSections from './ProductInfoSections';
import ProductPurchasePanel from './ProductPurchasePanel';
import ProductStickyBar from './ProductStickyBar';
import RelatedProductsSection from './RelatedProductsSection';
import type { ProductDetailItem, ProductTab } from './types';

type ProductDetailViewProps = {
  product: ProductDetailItem;
  related: ProductDetailItem[];
  images: string[];
  activeImage: string;
  selectedSize: string;
  selectedColor: string;
  quantity: number;
  activeTab: ProductTab;
  renderedTab: ProductTab;
  isSaved: boolean;
  onSelectImage: (image: string) => void;
  onToggleWishlist: () => void;
  onSelectColor: (value: string) => void;
  onSelectSize: (value: string) => void;
  onDecreaseQty: () => void;
  onIncreaseQty: () => void;
  onChangeTab: (tab: ProductTab) => void;
  onAdd: () => void;
};

const ProductDetailView = ({
  product,
  related,
  images,
  activeImage,
  selectedSize,
  selectedColor,
  quantity,
  activeTab,
  renderedTab,
  isSaved,
  onSelectImage,
  onToggleWishlist,
  onSelectColor,
  onSelectSize,
  onDecreaseQty,
  onIncreaseQty,
  onChangeTab,
  onAdd,
}: ProductDetailViewProps) => (
  <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-12">
    <ProductDetailBreadcrumbs productName={product.name || 'Producto'} />

    <section className="grid gap-8 lg:grid-cols-[1.05fr_0.95fr]">
      <ProductGallery
        productName={product.name}
        activeImage={activeImage}
        images={images}
        onSelectImage={onSelectImage}
      />
      <ProductPurchasePanel
        product={product}
        isSaved={isSaved}
        selectedColor={selectedColor}
        selectedSize={selectedSize}
        quantity={quantity}
        onToggleWishlist={onToggleWishlist}
        onSelectColor={onSelectColor}
        onSelectSize={onSelectSize}
        onDecreaseQty={onDecreaseQty}
        onIncreaseQty={onIncreaseQty}
        onAdd={onAdd}
      />
    </section>

    <ProductInfoSections
      product={product}
      activeTab={activeTab}
      renderedTab={renderedTab}
      onChangeTab={onChangeTab}
    />

    <RelatedProductsSection related={related} />

    <ProductStickyBar product={product} quantity={quantity} onAdd={onAdd} />
  </div>
);

export default ProductDetailView;
