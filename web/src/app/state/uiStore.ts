import { create } from 'zustand';
export type UIToastType = 'info' | 'success' | 'error';

export type UIToast = {
  // Identificador único del toast. Se usa para poder removerlo de forma precisa
  // cuando una vista o un temporizador necesita cerrarlo sin afectar otros mensajes.
  id: string;
  // Texto visible para el usuario. Aquí solo guardamos el contenido final a renderizar,
  // no una clave de traducción ni metadatos de presentación más complejos.
  message: string;
  // Tipo semántico del mensaje. Permite que la capa visual cambie color, iconografía
  // o prioridad visual sin tener que inferir la intención a partir del texto.
  type: UIToastType;
  // Marca temporal de creación. Sirve para ordenar mensajes, depurar la cola
  // y, si más adelante hace falta, implementar expiración automática.
  createdAt: number;
};

type UIState = {
  // Estado mínimo del menú móvil. Vive en un store global porque varias superficies
  // del header y de la navegación pueden abrirlo o cerrarlo sin compartir props.
  mobileMenuOpen: boolean;
  // Cola de notificaciones efímeras del UI. Este store no intenta modelar dominio,
  // solo mensajes transitorios de interacción y feedback visual.
  toasts: UIToast[];
  openMobileMenu: () => void;
  closeMobileMenu: () => void;
  toggleMobileMenu: () => void;
  pushToast: (message: string, type?: UIToastType) => string;
  removeToast: (id: string) => void;
  clearToasts: () => void;
};

// El id combina timestamp y un fragmento aleatorio para reducir colisiones incluso
// cuando se disparan varios toasts en la misma ventana de tiempo.
const createToastId = () => `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;

export const useUIStore = create<UIState>()((set) => ({
  // Este store debe mantenerse deliberadamente pequeño. La regla aquí es simple:
  // solo guardamos estado visual/transitorio que no pertenece al dominio del negocio.
  // Si algo representa datos del usuario, carrito, órdenes o catálogo, no debería vivir aquí.
  mobileMenuOpen: false,
  toasts: [],

  // Abrir el menú móvil de forma explícita evita que cada componente tenga que
  // conocer cómo mutar el estado internamente. Solo expresa la intención.
  openMobileMenu: () => set({ mobileMenuOpen: true }),

  // Cerrar el menú desde cualquier parte del árbol facilita escenarios comunes:
  // navegar a otra ruta, pulsar fuera del panel o completar una acción del header.
  closeMobileMenu: () => set({ mobileMenuOpen: false }),

  // Toggle sigue siendo útil para el botón hamburguesa porque concentra la lógica
  // de abrir/cerrar en un solo punto y evita duplicar comparaciones en los componentes.
  toggleMobileMenu: () => set((state) => ({ mobileMenuOpen: !state.mobileMenuOpen })),

  // Los toasts se agregan al final de la cola para preservar el orden natural
  // en que ocurrieron los eventos de UI. Devolvemos el id para que quien dispare
  // el mensaje pueda cancelarlo después si necesita control fino.
  pushToast: (message, type = 'info') => {
    const id = createToastId();
    set((state) => ({
      toasts: [...state.toasts, { id, message, type, createdAt: Date.now() }],
    }));
    return id;
  },

  // Eliminar por id es más seguro que eliminar por índice porque la cola puede cambiar
  // de orden o longitud entre el momento en que se crea el toast y el momento en que se cierra.
  removeToast: (id) =>
    set((state) => ({
      toasts: state.toasts.filter((toast) => toast.id !== id),
    })),

  // Limpieza completa de la cola. Útil para cambios de contexto grandes o para dejar
  // la interfaz en un estado limpio cuando una pantalla ya no quiere mostrar mensajes previos.
  clearToasts: () => set({ toasts: [] }),
}));

// Helper de conveniencia para disparar toasts fuera de componentes React o cuando
// no vale la pena consumir el hook completo. Lee el store actual y delega en pushToast.
export const pushGlobalToast = (message: string, type: UIToastType = 'info') =>
  useUIStore.getState().pushToast(message, type);
