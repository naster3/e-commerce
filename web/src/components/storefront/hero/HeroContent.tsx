import { Link } from 'react-router-dom';
import { HERO_PROOF_POINTS } from './hero.config';

const HeroContent = () => (
  <div className="space-y-7 2xl:pr-6">
    <div className="space-y-3">
      <p className="hero-kicker">NOVA / Fashion house</p>
      <p className="eyebrow">Spring drop 2026</p>
    </div>
    <h1 className="editorial-title">
      Ropa con actitud, estructura limpia y una experiencia que si vende.
    </h1>
    <p className="hero-support-copy max-w-xl text-lg leading-8">
      NOVA mezcla editorial de moda con compra simple: looks listos para salir, piezas
      versatiles y una tienda pensada para convertir sin perder estilo.
    </p>
    <div className="flex flex-wrap gap-3 pt-1">
      <Link to="/catalogo" className="btn btn-primary">
        Comprar coleccion
      </Link>
      <Link to="/catalogo?sort=newest" className="btn btn-secondary">
        Ver novedades
      </Link>
    </div>
    <div className="hero-inline-proof">
      {HERO_PROOF_POINTS.map((item) => (
        <span key={item}>{item}</span>
      ))}
    </div>
  </div>
);

export default HeroContent;
