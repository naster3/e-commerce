
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Minus, Plus, Star, Truck } from 'lucide-react';
import ProductCard from '../components/ProductCard';
import { sanityClient } from '../lib/sanity.client';
import { getProductBySlugQuery, getProductsQuery } from '../lib/sanity.queries';
import { formatCurrency } from '../lib/money';
import { useCart } from '../app/hooks/useCart';

type ProductDetailItem = {
  _id: string;
  name?: string;
  brand?: string;
  slug?: string;
  image?: string;
  images?: Array<{ asset?: { url?: string }; url?: string }>;
  sizes?: string[];
  colors?: string[];
  price?: number | string;
  stock?: number;
  description?: string;
};

const INFO_ACCORDIONS = [
  {
    key: 'shipping',
    title: 'Envio estimado',
    content: 'Recibelo entre 24 y 72 horas en RD. Envio gratis en compras desde RD$3,500.',
  },
  {
    key: 'returns',
    title: 'Devoluciones',
    content: 'Tienes hasta 30 dias para cambios o devoluciones sin costo adicional.',
  },
  {
    key: 'materials',
    title: 'Materiales',
    content: 'Fabricado con mezclas premium y acabados de alta durabilidad.',
  },
];

const REVIEWS = [
  {
    id: '1',
    author: 'Camila R.',
    rating: 5,
    text: 'Me encanto el fit. La tela se siente premium y llego rapidisimo.',
  },
  {
    id: '2',
    author: 'Leo M.',
    rating: 4,
    text: 'Buena calidad y color exacto al de la foto. Volvere a comprar.',
  },
];

const ProductDetail = () => {
  const { slug } = useParams();
  const { addItem } = useCart();

  const [product, setProduct] = useState<ProductDetailItem | null>(null);
  const [related, setRelated] = useState<ProductDetailItem[]>([]);
  const [status, setStatus] = useState('loading');
  const [activeImage, setActiveImage] = useState('');
  const [selectedSize, setSelectedSize] = useState('');
  const [selectedColor, setSelectedColor] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [zoomEnabled, setZoomEnabled] = useState(false);
  const [activeTab, setActiveTab] = useState('description');
  const [openAccordion, setOpenAccordion] = useState('shipping');

  const loadData = useCallback(async () => {
    try {
      setStatus('loading');
      const [item, allProducts] = await Promise.all([
        sanityClient.fetch(getProductBySlugQuery, { slug }),
        sanityClient.fetch(getProductsQuery),
      ]);

      if (!item) {
        setStatus('not-found');
        return;
      }

      setProduct(item as ProductDetailItem);
      setStatus('ready');

      const pool = Array.isArray(allProducts) ? (allProducts as ProductDetailItem[]) : [];
      setRelated(pool.filter((candidate) => candidate.slug !== slug).slice(0, 4));
    } catch (error) {
      console.error(error);
      setStatus('error');
    }
  }, [slug]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const images = useMemo(() => {
    if (!product?.images) return [];
    return product.images
      .map((image) => image?.asset?.url || image?.url || '')
      .filter(Boolean);
  }, [product]);

  useEffect(() => {
    if (!product) return;
    if (images.length > 0) setActiveImage(images[0]);
    if (Array.isArray(product.sizes) && product.sizes.length > 0) setSelectedSize(String(product.sizes[0]));
    if (Array.isArray(product.colors) && product.colors.length > 0) setSelectedColor(String(product.colors[0]));
  }, [images, product]);

  const handleAdd = () => {
    if (!product) return;
    if (Array.isArray(product.sizes) && product.sizes.length > 0 && !selectedSize) {
      return;
    }
    const normalizedProduct = {
      id: product._id,
      _id: product._id,
      slug: product.slug,
      name: product.name,
      price: Number(product.price || 0),
      image: activeImage || product.image,
      images,
      sizes: product.sizes,
      colors: product.colors,
    };
    addItem(normalizedProduct, {
      size: selectedSize || product.sizes?.[0],
      color: selectedColor || product.colors?.[0],
      qty: quantity,
    });
  };

  const stockText = product?.stock && product.stock <= 3 ? `Quedan ${product.stock} unidades` : 'En stock';

  return (
    <div className="container-shell space-y-6 py-8 md:space-y-8">
      <nav className="text-sm text-slate-500">
        <Link to="/" className="hover:text-primary-600">
          Inicio
        </Link>{' '}
        /{' '}
        <Link to="/catalogo" className="hover:text-primary-600">
          Catalogo
        </Link>{' '}
        / <span className="text-ink">Detalle</span>
      </nav>

      {status === 'loading' && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="h-[420px] animate-pulse rounded-2xl bg-slate-200" />
          <div className="h-[420px] animate-pulse rounded-2xl bg-slate-200" />
        </div>
      )}

      {status === 'error' && (
        <div className="surface p-6">
          <p className="text-danger">No pudimos cargar este producto.</p>
          <button type="button" className="btn btn-secondary mt-3" onClick={loadData}>
            Reintentar
          </button>
        </div>
      )}

      {status === 'not-found' && (
        <div className="surface p-6 text-slate-600">Producto no disponible en este momento.</div>
      )}

      {status === 'ready' && product && (
        <>
          <section className="grid gap-8 lg:grid-cols-[1fr_1fr]">
            <div className="space-y-3">
              <div className="surface overflow-hidden p-2">
                <button
                  type="button"
                  onClick={() => setZoomEnabled((value) => !value)}
                  className="group relative block h-[420px] w-full overflow-hidden rounded-xl bg-slate-100"
                  aria-label="Zoom imagen"
                >
                  <img
                    src={activeImage || '/placeholder.svg'}
                    alt={product.name}
                    className={`h-full w-full object-cover transition duration-300 ${
                      zoomEnabled ? 'scale-125' : 'scale-100 group-hover:scale-105'
                    }`}
                  />
                </button>
              </div>
              <div className="flex gap-3 overflow-x-auto pb-1">
                {images.map((image: string) => (
                  <button
                    key={image}
                    type="button"
                    onClick={() => setActiveImage(image)}
                    className={`h-20 w-20 shrink-0 overflow-hidden rounded-xl border-2 ${
                      activeImage === image ? 'border-primary-500' : 'border-line'
                    }`}
                  >
                    <img src={image} alt="Miniatura" className="h-full w-full object-cover" />
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-5">
              <p className="caption">{product.brand || 'NOVA'}</p>
              <h1 className="page-title">{product.name}</h1>

              <div className="flex items-center gap-2 text-sm text-slate-600">
                <div className="flex items-center text-amber-500">
                  {Array.from({ length: 5 }).map((_, index) => (
                    <Star key={index} className="h-4 w-4" fill="currentColor" />
                  ))}
                </div>
                <span>4.9 (128 reseñas)</span>
              </div>

              <div className="flex items-end gap-3">
                <p className="text-3xl font-bold text-ink">{formatCurrency(Number(product.price || 0))}</p>
                <p className="text-sm text-slate-400 line-through">
                  {formatCurrency(Math.round(Number(product.price || 0) * 1.15))}
                </p>
              </div>

              <p className="text-sm font-semibold text-success">{stockText}</p>

              {Array.isArray(product.colors) && product.colors.length > 0 && (
                <div className="space-y-2">
                  <p className="text-sm font-semibold text-ink">Color</p>
                  <div className="flex flex-wrap gap-2">
                    {product.colors.map((color) => (
                      <button
                        key={String(color)}
                        type="button"
                        onClick={() => setSelectedColor(String(color))}
                        className={`rounded-full border px-4 py-2 text-sm ${
                          selectedColor === String(color)
                            ? 'border-primary-500 bg-primary-50 text-primary-700'
                            : 'border-line bg-white text-ink'
                        }`}
                      >
                        {String(color)}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {Array.isArray(product.sizes) && product.sizes.length > 0 && (
                <div className="space-y-2">
                  <p className="text-sm font-semibold text-ink">Talla</p>
                  <div className="flex flex-wrap gap-2">
                    {product.sizes.map((size) => (
                      <button
                        key={String(size)}
                        type="button"
                        onClick={() => setSelectedSize(String(size))}
                        className={`rounded-full border px-4 py-2 text-sm ${
                          selectedSize === String(size)
                            ? 'border-primary-500 bg-primary-50 text-primary-700'
                            : 'border-line bg-white text-ink'
                        }`}
                      >
                        {String(size)}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex items-center gap-4">
                <div className="inline-flex items-center rounded-xl border border-line bg-white">
                  <button
                    type="button"
                    className="p-3"
                    onClick={() => setQuantity((value) => Math.max(1, value - 1))}
                    aria-label="Reducir cantidad"
                  >
                    <Minus className="h-4 w-4" />
                  </button>
                  <span className="min-w-9 text-center text-base font-semibold">{quantity}</span>
                  <button
                    type="button"
                    className="p-3"
                    onClick={() => setQuantity((value) => Math.min(10, value + 1))}
                    aria-label="Aumentar cantidad"
                  >
                    <Plus className="h-4 w-4" />
                  </button>
                </div>
                <button type="button" onClick={handleAdd} className="btn btn-primary flex-1">
                  Agregar al carrito
                </button>
              </div>

              <div className="rounded-xl border border-line bg-white p-4">
                <div className="flex items-start gap-3">
                  <Truck className="mt-0.5 h-4 w-4 text-primary-600" />
                  <div>
                    <p className="text-sm font-semibold text-ink">Envío estimado</p>
                    <p className="text-sm text-slate-500">Llega entre 24 y 72 horas en RD.</p>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section className="surface p-4 md:p-6">
            <div className="flex flex-wrap gap-2 border-b border-line pb-3">
              <button
                type="button"
                onClick={() => setActiveTab('description')}
                className={`rounded-full px-4 py-2 text-sm font-semibold ${
                  activeTab === 'description' ? 'bg-primary-50 text-primary-700' : 'text-slate-600'
                }`}
              >
                Descripcion
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('reviews')}
                className={`rounded-full px-4 py-2 text-sm font-semibold ${
                  activeTab === 'reviews' ? 'bg-primary-50 text-primary-700' : 'text-slate-600'
                }`}
              >
                Reseñas
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('size-guide')}
                className={`rounded-full px-4 py-2 text-sm font-semibold ${
                  activeTab === 'size-guide' ? 'bg-primary-50 text-primary-700' : 'text-slate-600'
                }`}
              >
                Guia de tallas
              </button>
            </div>

            {activeTab === 'description' && (
              <p className="mt-4 text-slate-600">
                {product.description ||
                  'Diseño versatil con acabado premium. Ideal para uso diario y combinaciones modernas.'}
              </p>
            )}

            {activeTab === 'reviews' && (
              <div className="mt-4 space-y-3">
                {REVIEWS.map((review) => (
                  <article key={review.id} className="rounded-xl border border-line p-4">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-semibold text-ink">{review.author}</p>
                      <p className="text-sm text-amber-500">{'★'.repeat(review.rating)}</p>
                    </div>
                    <p className="mt-2 text-sm text-slate-600">{review.text}</p>
                  </article>
                ))}
              </div>
            )}

            {activeTab === 'size-guide' && (
              <div className="mt-4 text-sm text-slate-600">
                <p>Consulta tu talla ideal:</p>
                <ul className="mt-2 list-disc space-y-1 pl-5">
                  <li>S: pecho 88-94 cm</li>
                  <li>M: pecho 95-101 cm</li>
                  <li>L: pecho 102-108 cm</li>
                  <li>XL: pecho 109-115 cm</li>
                </ul>
              </div>
            )}

            <div className="mt-5 space-y-2 border-t border-line pt-4">
              {INFO_ACCORDIONS.map((section) => (
                <article key={section.key} className="rounded-xl border border-line">
                  <button
                    type="button"
                    onClick={() =>
                      setOpenAccordion((current) => (current === section.key ? '' : section.key))
                    }
                    className="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-semibold"
                  >
                    {section.title}
                    <span>{openAccordion === section.key ? '−' : '+'}</span>
                  </button>
                  {openAccordion === section.key && (
                    <p className="px-4 pb-4 text-sm text-slate-600">{section.content}</p>
                  )}
                </article>
              ))}
            </div>
          </section>

          {related.length > 0 && (
            <section className="space-y-4">
              <h2 className="section-title">Productos relacionados</h2>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {related.map((item: ProductDetailItem) => (
                  <ProductCard key={item._id} product={item} />
                ))}
              </div>
            </section>
          )}

          <div className="fixed inset-x-0 bottom-0 z-20 border-t border-line bg-white/95 p-3 backdrop-blur md:hidden">
            <div className="container-shell flex items-center gap-3 px-0">
              <div>
                <p className="text-xs text-slate-500">Total</p>
                <p className="text-lg font-bold text-ink">{formatCurrency(Number(product.price || 0) * quantity)}</p>
              </div>
              <button type="button" onClick={handleAdd} className="btn btn-primary ml-auto">
                Agregar al carrito
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default ProductDetail;
