
type QuantityControlProps = {
  value: number;
  onIncrease: () => void;
  onDecrease: () => void;
};

const QuantityControl = ({ value, onIncrease, onDecrease }: QuantityControlProps) => (
  <div className="inline-flex items-center gap-3 rounded-full border border-slate-200 px-3 py-1">
    <button
      type="button"
      onClick={onDecrease}
      className="text-lg text-ink"
      aria-label="Disminuir cantidad"
    >
      -
    </button>
    <span className="text-sm font-semibold">{value}</span>
    <button
      type="button"
      onClick={onIncrease}
      className="text-lg text-ink"
      aria-label="Aumentar cantidad"
    >
      +
    </button>
  </div>
);

export default QuantityControl;
