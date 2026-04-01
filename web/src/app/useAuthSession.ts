import { useSyncExternalStore } from 'react';
import {
  getAccessToken,
  getStoredUser,
  subscribeToAuthSession,
} from '../shared/authStorage';

/**
 * Snapshot mínimo de autenticación consumible por la capa `app/`.
 *
 * La idea de este hook no es sustituir una futura solución de auth más rica,
 * sino resolver de forma correcta la lectura reactiva de la sesión local
 * mientras el proyecto sigue apoyándose en `localStorage`.
 */
type AuthSessionSnapshot = {
  isAuthenticated: boolean;
  user: Record<string, unknown> | null;
};

let lastAccessToken: string | null = null;
let lastUserKey = 'null';
let lastSnapshot: AuthSessionSnapshot = {
  isAuthenticated: false,
  user: null,
};

function getAuthSessionSnapshot(): AuthSessionSnapshot {
  /**
   * Reuse the previous snapshot object when neither token nor user changed.
   *
   * `useSyncExternalStore` works best when equal external state can return the
   * same object reference; otherwise React consumers would re-render on every
   * subscription ping even if the auth session is unchanged.
   */
  const accessToken = getAccessToken();
  const user = getStoredUser();
  const userKey = user ? JSON.stringify(user) : 'null';

  if (accessToken === lastAccessToken && userKey === lastUserKey) {
    return lastSnapshot;
  }

  lastAccessToken = accessToken;
  lastUserKey = userKey;
  lastSnapshot = {
    isAuthenticated: Boolean(accessToken),
    user,
  };

  return lastSnapshot;
}

/**
 * Conecta la sesión persistida en navegador con React mediante
 * `useSyncExternalStore`.
 *
 * Esto evita patrones frágiles como leer `localStorage` directamente durante el
 * render y esperar que la UI se actualice sola. Con este hook, cualquier cambio
 * de login/logout en la misma pestaña o en otra pestaña vuelve a renderizar a
 * los consumidores correctamente.
 */
export function useAuthSession(): AuthSessionSnapshot {
  return useSyncExternalStore(
    subscribeToAuthSession,
    getAuthSessionSnapshot,
    getAuthSessionSnapshot
  );
}

export default useAuthSession;
