import ProductCard from './ProductCard';
import SectionHeading from '../../SectionHeading';
import type { ProductDetailItem } from './types';

type RelatedProductsSectionProps = {
  related: ProductDetailItem[];
};

const RelatedProductsSection = ({ related }: RelatedProductsSectionProps) => {
  if (related.length === 0) return null;

  return (
    <section className="space-y-5">
      <SectionHeading
        eyebrow="Completa el look"
        title="Relacionados para aumentar ticket medio sin romper la experiencia."
        description="Cross sell visible y elegante para aprovechar la intencion de compra cuando el usuario ya esta convencido."
      />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {related.map((item, index) => (
          <ProductCard key={item._id} product={item} delayMs={index * 80} />
        ))}
      </div>
    </section>
  );
};

export default RelatedProductsSection;

