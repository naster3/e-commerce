import { Link } from 'react-router-dom';

const HeaderNav = () => {
  return (
    <nav className="hidden items-center gap-6 md:flex">
      <Link to="/catalogo" className="text-base font-medium text-ink transition hover:text-primary-600">
        Shop
      </Link>
      <Link to="/catalogo?category=Mujer" className="text-base font-medium text-ink transition hover:text-primary-600">
        Mujer
      </Link>
      <Link to="/catalogo?category=Hombre" className="text-base font-medium text-ink transition hover:text-primary-600">
        Hombre
      </Link>
      <Link to="/catalogo?sort=price-desc" className="text-base font-medium text-ink transition hover:text-primary-600">
        Ofertas
      </Link>
    </nav>
  );
};

export default HeaderNav;
