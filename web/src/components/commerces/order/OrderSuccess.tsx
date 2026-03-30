import { Link, useLocation, useParams } from 'react-router-dom';
import { CheckCircle2, PackageCheck, Truck } from 'lucide-react';
import { formatCurrency } from '../../../shared/utils';

const OrderSuccess = () => {
  const { orderId } = useParams();
  const location = useLocation();
  const data = location.state || {};

  const finalOrderId = orderId || data.orderId || 'NV-000000';

  return (
    <div className="container-shell py-10">
      <section className="surface mx-auto max-w-3xl p-6 md:p-8">
        <div className="flex items-center gap-3">
          <CheckCircle2 className="h-8 w-8 text-success" />
          <div>
            <h1 className="page-title">¡Pedido confirmado!</h1>
            <p className="text-slate-500">Te enviamos la confirmación a tu correo.</p>
          </div>
        </div>

        <div className="mt-6 grid gap-4 rounded-xl border border-line bg-slate-50 p-4 md:grid-cols-2">
          <div>
            <p className="text-sm text-slate-500">Número de orden</p>
            <p className="text-lg font-semibold text-ink">#{finalOrderId}</p>
          </div>
          <div>
            <p className="text-sm text-slate-500">Total pagado</p>
            <p className="text-lg font-semibold text-ink">
              {formatCurrency(data.totals?.grandTotal || data.totals?.total || 0)}
            </p>
          </div>
          <div>
            <p className="text-sm text-slate-500">Cliente</p>
            <p className="text-lg font-semibold text-ink">{data.customerName || 'Cliente NOVA'}</p>
          </div>
          <div>
            <p className="text-sm text-slate-500">Pago</p>
            <p className="text-lg font-semibold text-ink">{data.paymentMethod || 'Tarjeta'}</p>
          </div>
        </div>

        <div className="mt-6 space-y-3">
          <h2 className="text-xl font-semibold">Seguimiento</h2>
          <div className="space-y-3">
            <article className="flex items-start gap-3 rounded-xl border border-line p-4">
              <PackageCheck className="mt-0.5 h-5 w-5 text-primary-600" />
              <div>
                <p className="text-sm font-semibold text-ink">Pedido recibido</p>
                <p className="text-sm text-slate-500">Estamos preparando tu orden.</p>
              </div>
            </article>
            <article className="flex items-start gap-3 rounded-xl border border-line p-4">
              <Truck className="mt-0.5 h-5 w-5 text-primary-600" />
              <div>
                <p className="text-sm font-semibold text-ink">Envío estimado</p>
                <p className="text-sm text-slate-500">Entrega en 2 a 4 días hábiles.</p>
              </div>
            </article>
          </div>
        </div>

        <div className="mt-8 flex flex-wrap gap-3">
          <Link to="/catalogo" className="btn btn-primary">
            Seguir comprando
          </Link>
          <Link to="/" className="btn btn-secondary">
            Ir al inicio
          </Link>
        </div>
      </section>
    </div>
  );
};

export default OrderSuccess;

