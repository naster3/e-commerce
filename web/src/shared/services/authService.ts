import apiClient from '../apiClient';
import { setAuthSession } from '../authStorage';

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
