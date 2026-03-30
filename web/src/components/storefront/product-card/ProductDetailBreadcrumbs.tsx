import { Link } from 'react-router-dom';

type ProductDetailBreadcrumbsProps = {
  productName?: string;
};

const ProductDetailBreadcrumbs = ({ productName = 'Producto' }: ProductDetailBreadcrumbsProps) => (
  <nav className="text-sm text-slate-500">
    <Link to="/" className="hover:text-black">
      Inicio
    </Link>{' '}
    /{' '}
    <Link to="/catalogo" className="hover:text-black">
      Catalogo
    </Link>{' '}
    / <span className="text-ink">{productName}</span>
  </nav>
);

export default ProductDetailBreadcrumbs;
