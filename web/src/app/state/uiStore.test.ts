import { beforeEach, describe, expect, it } from 'vitest';
import { useUIStore } from './uiStore';

describe('uiStore (zustand)', () => {
  beforeEach(() => {
    useUIStore.setState({
      mobileMenuOpen: false,
      toasts: [],
    });
  });

  it('toggles mobile menu state', () => {
    useUIStore.getState().toggleMobileMenu();
    expect(useUIStore.getState().mobileMenuOpen).toBe(true);

    useUIStore.getState().closeMobileMenu();
    expect(useUIStore.getState().mobileMenuOpen).toBe(false);
  });

  it('pushes and removes toasts', () => {
    const id = useUIStore.getState().pushToast('Operacion completada', 'success');
    expect(useUIStore.getState().toasts).toHaveLength(1);
    expect(useUIStore.getState().toasts[0].id).toBe(id);

    useUIStore.getState().removeToast(id);
    expect(useUIStore.getState().toasts).toHaveLength(0);
  });
});
