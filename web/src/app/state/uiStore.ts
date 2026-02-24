import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';

export type UIToastType = 'info' | 'success' | 'error';

export type UIToast = {
  id: string;
  message: string;
  type: UIToastType;
  createdAt: number;
};

type UIState = {
  searchTerm: string;
  mobileMenuOpen: boolean;
  toasts: UIToast[];
  setSearchTerm: (value: string) => void;
  resetSearchTerm: () => void;
  openMobileMenu: () => void;
  closeMobileMenu: () => void;
  toggleMobileMenu: () => void;
  pushToast: (message: string, type?: UIToastType) => string;
  removeToast: (id: string) => void;
  clearToasts: () => void;
};

type UIPersistedState = Pick<UIState, 'searchTerm'>;

const createToastId = () => `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;

const safeStorage = createJSONStorage<UIPersistedState>(() => {
  if (typeof window !== 'undefined') {
    return window.localStorage;
  }
  return {
    getItem: () => null,
    setItem: () => undefined,
    removeItem: () => undefined,
  };
});

export const useUIStore = create<UIState>()(
  persist(
    (set) => ({
      searchTerm: '',
      mobileMenuOpen: false,
      toasts: [],

      setSearchTerm: (value) => set({ searchTerm: value }),
      resetSearchTerm: () => set({ searchTerm: '' }),

      openMobileMenu: () => set({ mobileMenuOpen: true }),
      closeMobileMenu: () => set({ mobileMenuOpen: false }),
      toggleMobileMenu: () => set((state) => ({ mobileMenuOpen: !state.mobileMenuOpen })),

      pushToast: (message, type = 'info') => {
        const id = createToastId();
        set((state) => ({
          toasts: [...state.toasts, { id, message, type, createdAt: Date.now() }],
        }));
        return id;
      },
      removeToast: (id) =>
        set((state) => ({
          toasts: state.toasts.filter((toast) => toast.id !== id),
        })),
      clearToasts: () => set({ toasts: [] }),
    }),
    {
      name: 'naster-ui-state',
      partialize: (state) => ({ searchTerm: state.searchTerm }),
      storage: safeStorage,
    }
  )
);

export const pushGlobalToast = (message: string, type: UIToastType = 'info') =>
  useUIStore.getState().pushToast(message, type);
