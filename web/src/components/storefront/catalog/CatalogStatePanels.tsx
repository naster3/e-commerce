type CatalogLoadingGridProps = {
  items?: number;
};

export const CatalogLoadingGrid = ({ items = 8 }: CatalogLoadingGridProps) => (
  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
    {Array.from({ length: items }).map((_, index) => (
      <div key={index} className="h-[360px] animate-pulse rounded-[2rem] bg-slate-200" />
    ))}
  </div>
);

type CatalogMessageStateProps = {
  message: string;
  actionLabel?: string;
  onAction?: () => void;
};

export const CatalogMessageState = ({ message, actionLabel, onAction }: CatalogMessageStateProps) => (
  <div className="hero-panel p-8 text-center">
    <p className="text-lg text-slate-600">{message}</p>
    {actionLabel && onAction ? (
      <button type="button" className="btn btn-secondary mt-5" onClick={onAction}>
        {actionLabel}
      </button>
    ) : null}
  </div>
);
