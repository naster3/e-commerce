import ProductCard from '../product-card';
import type { CatalogProduct } from './types';

type CatalogResultsGridProps = {
  products: CatalogProduct[];
  canLoadMore: boolean;
  onLoadMore: () => void;
};

const CatalogResultsGrid = ({ products, canLoadMore, onLoadMore }: CatalogResultsGridProps) => (
  <section className="space-y-5">
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {products.map((product, index) => (
        <ProductCard key={product._id} product={product} delayMs={Math.min(index, 7) * 70} />
      ))}
    </div>
    {canLoadMore ? (
      <div className="flex justify-center">
        <button type="button" className="btn btn-secondary" onClick={onLoadMore}>
          Cargar mas
        </button>
      </div>
    ) : null}
  </section>
);

export default CatalogResultsGrid;
