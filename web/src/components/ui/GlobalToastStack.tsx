import { useEffect } from 'react';
import { useUIStore } from '../../app/state/uiStore';

const TOAST_LIFETIME_MS = 4500;

const toastClassByType = {
  info: 'border-slate-200 bg-white text-slate-700',
  success: 'border-emerald-300 bg-emerald-50 text-emerald-800',
  error: 'border-red-300 bg-red-50 text-red-800',
} as const;

const GlobalToastStack = () => {
  const toasts = useUIStore((state) => state.toasts);
  const removeToast = useUIStore((state) => state.removeToast);

  useEffect(() => {
    if (toasts.length === 0) return undefined;

    const timers = toasts.map((toast) =>
      window.setTimeout(() => removeToast(toast.id), TOAST_LIFETIME_MS)
    );

    return () => {
      timers.forEach((timerId) => window.clearTimeout(timerId));
    };
  }, [toasts, removeToast]);

  if (toasts.length === 0) {
    return null;
  }

  return (
    <div className="pointer-events-none fixed bottom-4 right-4 z-[100] flex w-[min(92vw,360px)] flex-col gap-2">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`pointer-events-auto rounded-xl border px-4 py-3 shadow-card ${toastClassByType[toast.type]}`}
          role="status"
          aria-live="polite"
        >
          <div className="flex items-start justify-between gap-3">
            <p className="text-sm font-medium">{toast.message}</p>
            <button
              type="button"
              onClick={() => removeToast(toast.id)}
              className="text-xs font-semibold opacity-70 hover:opacity-100"
              aria-label="Cerrar notificacion"
            >
              Cerrar
            </button>
          </div>
        </div>
      ))}
    </div>
  );
};

export default GlobalToastStack;
