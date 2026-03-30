import { useProductDetailPage } from '../../../app/hooks';
import ProductDetailBreadcrumbs from './ProductDetailBreadcrumbs';
import ProductDetailStatus from './ProductDetailStatus';
import ProductDetailView from './ProductDetailView';

const ProductDetailPage = () => {
  const {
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
    decreaseQuantity,
    increaseQuantity,
    toggleWishlist,
    handleAdd,
  } = useProductDetailPage();

  if (status !== 'ready' || !product) {
    return (
      <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-12">
        <ProductDetailBreadcrumbs />
        <ProductDetailStatus status={fallbackStatus} onRetry={loadData} />
      </div>
    );
  }

  return (
    <ProductDetailView
      product={product}
      related={related}
      images={images}
      activeImage={activeImage}
      selectedSize={selectedSize}
      selectedColor={selectedColor}
      quantity={quantity}
      activeTab={activeTab}
      renderedTab={renderedTab}
      isSaved={isSaved}
      onSelectImage={setActiveImage}
      onToggleWishlist={toggleWishlist}
      onSelectColor={setSelectedColor}
      onSelectSize={setSelectedSize}
      onDecreaseQty={decreaseQuantity}
      onIncreaseQty={increaseQuantity}
      onChangeTab={setActiveTab}
      onAdd={handleAdd}
    />
  );
};

export default ProductDetailPage;

