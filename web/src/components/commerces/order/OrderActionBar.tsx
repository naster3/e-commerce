type OrderActionBarProps = {
  canPay: boolean;
  canShip: boolean;
  canCancel: boolean;
  isLoading: boolean;
  onPay: () => void;
  onShip: () => void;
  onCancel: () => void;
};

const OrderActionBar = ({
  canPay,
  canShip,
  canCancel,
  isLoading,
  onPay,
  onShip,
  onCancel,
}: OrderActionBarProps) => {
  return (
    <div className="surface p-6">
      <p className="eyebrow">Acciones</p>
      <h3 className="mt-2 text-xl font-semibold text-ink">Mueve la orden segun su estado.</h3>
      <p className="mt-1 text-sm text-slate-600">
        Paga, envia o cancela solo cuando la transicion tenga sentido dentro del flujo privado.
      </p>

      <div className="mt-5 flex flex-wrap gap-3">
        {canPay ? (
          <button
            onClick={onPay}
            disabled={isLoading}
            className="btn btn-primary disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isLoading ? 'Procesando...' : 'Procesar pago'}
          </button>
        ) : null}
        {canShip ? (
          <button
            onClick={onShip}
            disabled={isLoading}
            className="btn btn-secondary disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isLoading ? 'Enviando...' : 'Enviar orden'}
          </button>
        ) : null}
        {canCancel ? (
          <button
            onClick={onCancel}
            disabled={isLoading}
            className="btn btn-danger disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isLoading ? 'Cancelando...' : 'Cancelar orden'}
          </button>
        ) : null}
      </div>
    </div>
  );
};

export default OrderActionBar;
