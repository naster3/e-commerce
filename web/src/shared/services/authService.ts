import type { AxiosRequestConfig } from 'axios';
import apiClient from '../apiClient';
import {
  clearAuthSession,
  getRefreshToken,
  setAuthSession,
} from '../authStorage';

export type AuthUser = Record<string, unknown>;

export type LoginPayload = {
  email: string;
  password: string;
};

export type RegisterPayload = {
  email: string;
  password: string;
  username?: string;
  first_name?: string;
  last_name?: string;
};

export type LoginResponse = {
  access_token: string;
  refresh_token: string;
  user: AuthUser;
};

export type RefreshResponse = {
  access_token: string;
  refresh_token: string;
  token_type: string;
};

export type UserProfileData = {
  id?: string | number;
  username?: string;
  email?: string;
  first_name?: string;
  last_name?: string;
  is_active?: boolean;
  created_at?: string;
  last_login?: string;
};

export type MeResponse = {
  user?: UserProfileData;
};

const authService = {
  /**
   * Ejecuta el login contra el backend y persiste la sesión resultante.
   *
   * Responsabilidad de este método:
   * - hacer la llamada HTTP al endpoint de autenticación,
   * - recibir access token, refresh token y datos del usuario,
   * - guardar esa sesión localmente para que el resto de la app pueda usarla
   *   de inmediato sin tener que repetir la lógica en cada pantalla.
   *
   * Elegimos persistir la sesión aquí, en la capa de servicio, porque esta es
   * la frontera natural entre la UI y la infraestructura remota. Así el
   * componente de login no necesita saber detalles de almacenamiento.
   */
  async login(payload: LoginPayload): Promise<LoginResponse> {
    const response = await apiClient.post<LoginResponse>('/auth/login', payload);
    setAuthSession({
      accessToken: response.data.access_token,
      refreshToken: response.data.refresh_token,
      user: response.data.user,
    });
    return response.data;
  },

  async refreshSession(refreshToken: string): Promise<RefreshResponse> {
    /**
     * This method is intentionally explicit even though `apiClient` can refresh
     * sessions automatically. It gives the rest of the frontend one canonical
     * place to express "rotate my credentials now" without reimplementing the
     * auth contract.
     */
    const requestConfig = {
      headers: {
        Authorization: `Bearer ${refreshToken}`,
      },
      skipAuthRefresh: true,
    } as AxiosRequestConfig & { skipAuthRefresh: true };
    const response = await apiClient.post<RefreshResponse>('/auth/refresh', undefined, {
      ...requestConfig,
    });
    setAuthSession({
      accessToken: response.data.access_token,
      refreshToken: response.data.refresh_token,
    });
    return response.data;
  },

  async getCurrentUser(): Promise<UserProfileData | null> {
    /**
     * `/auth/me` is also treated as a storage synchronization point.
     *
     * If the backend returns updated profile data, we persist it immediately so
     * shells and protected layouts observe the same user snapshot.
     */
    const response = await apiClient.get<MeResponse>('/auth/me');
    const user = response.data.user || null;

    setAuthSession({ user });
    return user;
  },

  async logout(): Promise<void> {
    /**
     * Logout always clears local session state, even if the network call fails.
     *
     * The backend revocation is still attempted first so the active refresh
     * token can be invalidated, but the browser must never keep stale tokens
     * just because the final logout request was interrupted.
     */
    const refreshToken = getRefreshToken();

    try {
      await apiClient.post(
        '/auth/logout',
        refreshToken ? { refresh_token: refreshToken } : {},
        {
          skipAuthRefresh: true,
        } as AxiosRequestConfig & { skipAuthRefresh: true }
      );
    } finally {
      clearAuthSession();
    }
  },

  /**
   * Crea una cuenta nueva en el backend.
   *
   * A diferencia de `login`, este flujo no persiste automáticamente una
   * sesión. Eso mantiene el contrato claro:
   * - registrar = crear usuario,
   * - iniciar sesión = autenticar y guardar sesión.
   *
   * Esta separación simplifica la UI y evita asumir comportamientos que podrían
   * cambiar en el backend, como verificaciones adicionales o activación por
   * correo.
   */
  async register(payload: RegisterPayload): Promise<unknown> {
    const response = await apiClient.post('/auth/register', payload);
    return response.data;
  },
};

export default authService;
