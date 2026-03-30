import AnimatedNumber from '../../../shared/ui/AnimatedNumber';
import Reveal from '../../../shared/ui/Reveal';
import SectionHeading from '../../SectionHeading';
import type { CatalogStatus } from './types';

type CatalogHeroProps = {
  status: CatalogStatus;
  productsCount: number;
  categoriesCount: number;
};

const CatalogHero = ({ status, productsCount, categoriesCount }: CatalogHeroProps) => (
  <Reveal as="section" variant="fade" className="hero-panel p-6 md:p-10">
    <div className="grid gap-8 lg:grid-cols-[1fr_0.8fr]">
      <SectionHeading
        eyebrow="Catalogo"
        title="Explora la tienda como una coleccion curada, no como un listado frio."
        description="Filtros utiles, orden claro y mejores senales visuales para encontrar piezas que si convierten."
      />
      <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
        <p className="eyebrow text-white/55">Activos del catalogo</p>
        <div className="mt-5 grid grid-cols-2 gap-3">
          <div className="rounded-[1.25rem] bg-white/6 p-4">
            <p className="text-2xl font-semibold">
              {status === 'ready' ? <AnimatedNumber value={productsCount} delayMs={120} /> : '...'}
            </p>
            <p className="mt-1 text-xs uppercase tracking-[0.18em] text-white/60">Productos</p>
          </div>
          <div className="rounded-[1.25rem] bg-white/6 p-4">
            <p className="text-2xl font-semibold">
              {status === 'ready' ? <AnimatedNumber value={categoriesCount} delayMs={220} /> : '...'}
            </p>
            <p className="mt-1 text-xs uppercase tracking-[0.18em] text-white/60">Categorias</p>
          </div>
        </div>
      </div>
    </div>
  </Reveal>
);

export default CatalogHero;

