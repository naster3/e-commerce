const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';
const AUTH_TOKEN_KEY = 'auth_token';
const USER_KEY = 'user';
const AUTH_SESSION_EVENT = 'nova:auth-session-change';

type StoredUser = Record<string, unknown>;

type AuthSessionInput = {
  accessToken?: string | null;
  refreshToken?: string | null;
  user?: StoredUser | null;
};

/**
 * Centraliza el acceso al almacenamiento del navegador.
 *
 * Este guard protege a la app de intentar tocar `window.localStorage` en
 * contextos donde `window` no existe, por ejemplo:
 * - rendering del lado servidor,
 * - tests aislados,
 * - herramientas que evalúan módulos sin DOM real.
 */
function getStorage(): Storage | null {
  if (typeof window === 'undefined') {
    return null;
  }
  return window.localStorage;
}

/**
 * Notifica a la app que la sesión local cambió.
 *
 * El evento custom cubre un hueco importante del navegador:
 * - `storage` solo se dispara de forma automática en otras pestañas,
 * - pero no en la misma pestaña que hace `setItem` o `removeItem`.
 *
 * Como buena parte del shell de la app necesita reaccionar inmediatamente al
 * login/logout sin depender de recargas o renders accidentales, emitimos un
 * evento propio cada vez que se persiste o limpia la sesión.
 */
function emitAuthSessionChange(): void {
  if (typeof window === 'undefined') {
    return;
  }

  window.dispatchEvent(new Event(AUTH_SESSION_EVENT));
}

/**
 * Obtiene el token principal de autenticación.
 *
 * Se mantiene compatibilidad con `auth_token` además de `access_token` porque
 * todavía puede haber sesiones creadas por versiones anteriores de la app.
 * Esto evita cortar la experiencia al usuario solo por cambiar el nombre de la
 * key local.
 */
export function getAccessToken(): string | null {
  const storage = getStorage();
  if (!storage) {
    return null;
  }
  return storage.getItem(ACCESS_TOKEN_KEY) || storage.getItem(AUTH_TOKEN_KEY);
}

/**
 * Devuelve el refresh token si existe.
 *
 * El refresh token se guarda por separado para mantener explícito qué token se
 * usa para acceso inmediato y cuál se reserva para renovación de sesión.
 */
export function getRefreshToken(): string | null {
  const storage = getStorage();
  if (!storage) {
    return null;
  }
  return storage.getItem(REFRESH_TOKEN_KEY);
}

/**
 * Responde de forma rápida si hay una sesión aparentemente activa.
 *
 * Aquí no validamos expiración ni firma; solo comprobamos la presencia de un
 * token local. La verificación real corresponde al backend o a una capa más
 * especializada.
 */
export function hasAccessToken(): boolean {
  return Boolean(getAccessToken());
}

/**
 * Recupera el usuario persistido en storage.
 *
 * El dato se serializa como JSON, así que este helper se encarga de:
 * - leer la cadena,
 * - convertirla de vuelta a objeto,
 * - devolver `null` si no existe o si el JSON quedó corrupto.
 *
 * Capturar el error aquí evita que un dato malformado rompa toda la app.
 */
export function getStoredUser(): StoredUser | null {
  const storage = getStorage();
  if (!storage) {
    return null;
  }

  const raw = storage.getItem(USER_KEY);
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw) as StoredUser;
  } catch {
    return null;
  }
}

/**
 * Persiste la sesión de autenticación en el navegador.
 *
 * El helper escribe solo los valores presentes, lo que permite reutilizarlo en
 * distintos escenarios:
 * - guardar login completo,
 * - refrescar solo access token,
 * - actualizar solo la información del usuario.
 *
 * Esta flexibilidad evita duplicar helpers más pequeños para cada caso.
 */
export function setAuthSession({ accessToken, refreshToken, user }: AuthSessionInput): void {
  const storage = getStorage();
  if (!storage) {
    return;
  }

  if (accessToken) {
    storage.setItem(ACCESS_TOKEN_KEY, accessToken);
  }
  if (refreshToken) {
    storage.setItem(REFRESH_TOKEN_KEY, refreshToken);
  }
  if (user !== undefined) {
    storage.setItem(USER_KEY, JSON.stringify(user));
  }

  emitAuthSessionChange();
}

/**
 * Elimina toda la sesión local.
 *
 * Se remueven tanto las claves actuales como la legacy para asegurarnos de que
 * el cierre de sesión realmente deje el navegador limpio y no sobreviva ningún
 * token de versiones anteriores.
 */
export function clearAuthSession() {
  const storage = getStorage();
  if (!storage) {
    return;
  }

  storage.removeItem(ACCESS_TOKEN_KEY);
  storage.removeItem(REFRESH_TOKEN_KEY);
  storage.removeItem(AUTH_TOKEN_KEY);
  storage.removeItem(USER_KEY);

  emitAuthSessionChange();
}

/**
 * Permite que componentes React se suscriban a cambios de sesión.
 *
 * Se escuchan dos fuentes:
 * - el evento `storage` para cambios hechos desde otra pestaña/ventana,
 * - el evento custom local para cambios hechos dentro de esta misma pestaña.
 *
 * Devolver la función de limpieza hace que el helper sea compatible con
 * `useSyncExternalStore`, que es justo el patrón correcto para conectar un
 * origen externo como `localStorage` con rendering React.
 */
export function subscribeToAuthSession(onStoreChange: () => void): () => void {
  if (typeof window === 'undefined') {
    return () => undefined;
  }

  const handleStorage = (event: StorageEvent) => {
    if (
      event.key === null ||
      [ACCESS_TOKEN_KEY, REFRESH_TOKEN_KEY, AUTH_TOKEN_KEY, USER_KEY].includes(event.key)
    ) {
      onStoreChange();
    }
  };

  window.addEventListener('storage', handleStorage);
  window.addEventListener(AUTH_SESSION_EVENT, onStoreChange);

  return () => {
    window.removeEventListener('storage', handleStorage);
    window.removeEventListener(AUTH_SESSION_EVENT, onStoreChange);
  };
}
