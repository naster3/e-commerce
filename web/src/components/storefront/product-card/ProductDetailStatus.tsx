type ProductDetailStatusProps = {
  status: 'loading' | 'error' | 'not-found';
  onRetry: () => void;
};

const ProductDetailStatus = ({ status, onRetry }: ProductDetailStatusProps) => {
  if (status === 'loading') {
    return (
      <div className="grid gap-6 lg:grid-cols-[1.05fr_0.95fr]">
        <div className="h-[560px] animate-pulse rounded-[2rem] bg-slate-200" />
        <div className="hero-panel flex flex-col justify-center p-8 md:p-10">
          <p className="eyebrow">Cargando producto</p>
          <h1 className="mt-4 font-serif text-5xl leading-none text-ink">
            Estamos preparando la ficha completa.
          </h1>
          <p className="mt-5 max-w-xl text-base leading-7 text-slate-600">
            Las imagenes, tallas, colores y detalles de compra apareceran en unos segundos.
          </p>
          <div className="mt-8 grid gap-3 md:grid-cols-2">
            <div className="h-16 animate-pulse rounded-[1.25rem] bg-slate-200" />
            <div className="h-16 animate-pulse rounded-[1.25rem] bg-slate-200" />
          </div>
        </div>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="hero-panel p-8 text-center">
        <p className="text-lg text-slate-600">No pudimos cargar este producto.</p>
        <button type="button" className="btn btn-secondary mt-5" onClick={onRetry}>
          Reintentar
        </button>
      </div>
    );
  }

  return (
    <div className="hero-panel p-8 text-center">
      <p className="text-lg text-slate-600">Producto no disponible en este momento.</p>
    </div>
  );
};

export default ProductDetailStatus;
