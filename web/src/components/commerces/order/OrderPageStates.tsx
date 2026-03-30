type OrdersErrorStateProps = {
  error: unknown;
  onRetry: () => void;
};

export const OrdersErrorState = ({ error, onRetry }: OrdersErrorStateProps) => (
  <section className="surface border-danger/20 bg-danger/5 p-6 md:p-8">
    <p className="eyebrow text-danger">Error</p>
    <h2 className="mt-3 text-2xl font-semibold text-ink">No pudimos cargar las ordenes.</h2>
    <p className="mt-2 max-w-2xl text-sm text-slate-600">{String(error)}</p>
    <div className="mt-5">
      <button onClick={onRetry} className="btn btn-secondary" type="button">
        Reintentar
      </button>
    </div>
  </section>
);

type OrdersEmptyStateProps = {
  onCreate: () => void;
};

export const OrdersEmptyState = ({ onCreate }: OrdersEmptyStateProps) => (
  <section className="hero-panel p-8 text-center md:p-10">
    <p className="eyebrow">Commerce / Ordenes</p>
    <h2 className="mt-3 font-serif text-4xl text-ink md:text-5xl">Todavia no hay pedidos.</h2>
    <p className="mx-auto mt-4 max-w-2xl text-sm text-slate-600 md:text-base">
      Cuando completes tu primera compra privada, este espacio se convertira en tu historial de
      ordenes, estados y seguimiento.
    </p>
    <div className="mt-6">
      <button onClick={onCreate} className="btn btn-primary" type="button">
        Crear primera orden
      </button>
    </div>
  </section>
);
