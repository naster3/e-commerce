import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useOrder } from './useOrder';

const useOrderDetailPage = () => {
  const navigate = useNavigate();
  const { orderId = '' } = useParams();
  const [activeTab, setActiveTab] = useState<'details' | 'timeline'>('details');
  const { order, timeline, isLoading, error, loadTimeline, pay, ship, cancel, refresh } =
    useOrder(orderId);

  useEffect(() => {
    if (activeTab === 'timeline' && !timeline) {
      loadTimeline();
    }
  }, [activeTab, timeline, loadTimeline]);

  const refreshOrderState = async () => {
    await refresh();
    if (timeline) {
      await loadTimeline();
    }
  };

  const handlePay = async () => {
    try {
      await pay();
      await refreshOrderState();
    } catch (caughtError) {
      console.error('Error al pagar:', caughtError);
    }
  };

  const handleShip = async () => {
    try {
      await ship('DHL');
      await refreshOrderState();
    } catch (caughtError) {
      console.error('Error al enviar:', caughtError);
    }
  };

  const handleCancel = async () => {
    if (window.confirm('Estas seguro de cancelar esta orden?')) {
      try {
        await cancel('Cancelada por el usuario');
        await refreshOrderState();
      } catch (caughtError) {
        console.error('Error al cancelar:', caughtError);
      }
    }
  };

  return {
    activeTab,
    canCancel: order ? !['SHIPPED', 'CANCELLED'].includes(order.status) : false,
    canPay: order?.status === 'PENDING_PAYMENT',
    canShip: order ? order.status === 'PAID' || order.status === 'FULFILLMENT_IN_PROGRESS' : false,
    error,
    handleCancel,
    handlePay,
    handleShip,
    isLoading,
    navigate,
    order,
    setActiveTab,
    timeline,
  };
};

export default useOrderDetailPage;
