import axios, { AxiosHeaders, type InternalAxiosRequestConfig } from 'axios';
import { MONOLITH_BASE_URL } from './config';
import {
  clearAuthSession,
  getAccessToken,
  getRefreshToken,
  setAuthSession,
} from './authStorage';
import { pushGlobalToast } from '../app/state/uiStore';

const PRODUCT_BASE_URL = `${MONOLITH_BASE_URL}/catalog`;
const ORDER_BASE_URL = `${MONOLITH_BASE_URL}/orders/api/v1`;
const CART_BASE_URL = `${MONOLITH_BASE_URL}/cart/api/v1`;
const PAYMENT_BASE_URL = `${MONOLITH_BASE_URL}/payments/api`;
const AUTH_BASE_URL = `${MONOLITH_BASE_URL}/auth`;
const DEFAULT_BASE_URL = MONOLITH_BASE_URL;

export const apiClient = axios.create({
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

export const authRefreshClient = axios.create({
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

type ApiError = Error & { code?: string };

type RequestConfigWithIdempotency = InternalAxiosRequestConfig & {
  authRetryAttempted?: boolean;
  idempotencyKey?: string;
  originalPath?: string;
  skipAuthRefresh?: boolean;
};

type RefreshSessionResponse = {
  access_token: string;
  refresh_token: string;
  token_type: string;
};

function isProtectedApi(url: string = '') {
  if (url.startsWith('/auth')) {
    return (
      url.startsWith('/auth/me') ||
      url.startsWith('/auth/logout') ||
      url.startsWith('/auth/change-password')
    );
  }

  return (
    url.startsWith('/orders') ||
    url.startsWith('/carts') ||
    url.startsWith('/payments')
  );
}

function buildAuthRequiredError(url: string): ApiError {
  const error = new Error(
    `AUTH_REQUIRED: missing session for protected endpoint ${url}`
  ) as ApiError;
  error.code = 'AUTH_REQUIRED';
  return error;
}

function isRefreshEndpoint(url: string = '') {
  return url.startsWith('/auth/refresh');
}

let refreshSessionPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  /**
   * The refresh token is the only credential allowed to mint a new access
   * token. If it is missing, there is no valid recovery path, so the local
   * session is cleared immediately.
   */
  const refreshToken = getRefreshToken();
  if (!refreshToken) {
    clearAuthSession();
    return null;
  }

  if (!refreshSessionPromise) {
    /**
     * Coordinate concurrent 401 responses through one shared promise.
     *
     * Without this guard, several protected requests failing at the same time
     * would all hit `/auth/refresh`, racing to rotate the same refresh token
     * and causing avoidable logout behavior.
     */
    refreshSessionPromise = authRefreshClient
      .post<RefreshSessionResponse>('/refresh', undefined, {
        baseURL: AUTH_BASE_URL,
        headers: {
          Authorization: `Bearer ${refreshToken}`,
        },
      })
      .then((response) => {
        setAuthSession({
          accessToken: response.data.access_token,
          refreshToken: response.data.refresh_token,
        });
        return response.data.access_token;
      })
      .catch(() => {
        clearAuthSession();
        return null;
      })
      .finally(() => {
        refreshSessionPromise = null;
      });
  }

  return refreshSessionPromise;
}

apiClient.interceptors.request.use(
  (config: RequestConfigWithIdempotency) => {
    const url = config.url || '';
    config.originalPath = config.originalPath || url;
    const headers = AxiosHeaders.from(config.headers || {});

    /**
     * Route-relative paths are rewritten to the correct backend service here so
     * components can keep using short, domain-oriented paths like `/auth/me`
     * or `/orders`.
     */
    if (!/^https?:\/\//i.test(url)) {
      if (url.startsWith('/auth')) {
        config.baseURL = AUTH_BASE_URL;
        config.url = url.replace(/^\/auth(?=\/|$)/, '') || '/';
      } else if (url.startsWith('/orders')) {
        config.baseURL = ORDER_BASE_URL;
      } else if (url.startsWith('/carts')) {
        config.baseURL = CART_BASE_URL;
      } else if (url.startsWith('/api/products')) {
        config.baseURL = PRODUCT_BASE_URL;
      } else if (url.startsWith('/payments')) {
        config.baseURL = PAYMENT_BASE_URL;
      } else {
        config.baseURL = DEFAULT_BASE_URL;
      }
    }

    headers.set(
      'X-Correlation-ID',
      `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`
    );

    const token = getAccessToken();
    if (isProtectedApi(url) && !token) {
      return Promise.reject(buildAuthRequiredError(url));
    }
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }

    if (config.idempotencyKey) {
      headers.set('Idempotency-Key', config.idempotencyKey);
    }
    config.headers = headers;

    if (import.meta.env.DEV) {
      console.log(
        'API request:',
        config.method?.toUpperCase(),
        `${config.baseURL || ''}${config.url || ''}`
      );
    }

    return config;
  },
  (error: unknown) => Promise.reject(error)
);

apiClient.interceptors.response.use(
  (response) => response,
  async (error: any) => {
    const status = Number(error?.response?.status || 0);
    const errorMsg = error.response?.data || error.message;
    const config = error?.config as RequestConfigWithIdempotency | undefined;
    const originalPath = config?.originalPath || config?.url || '';

    /**
     * Retry protected requests once after a successful token refresh.
     *
     * The retry is intentionally single-shot. If the refreshed access token
     * still cannot authorize the request, the error should surface instead of
     * entering a refresh loop.
     */
    if (
      status === 401 &&
      config &&
      !config.authRetryAttempted &&
      !config.skipAuthRefresh &&
      isProtectedApi(originalPath) &&
      !isRefreshEndpoint(originalPath)
    ) {
      config.authRetryAttempted = true;
      const refreshedAccessToken = await refreshAccessToken();
      if (refreshedAccessToken) {
        const headers = AxiosHeaders.from(config.headers || {});
        headers.set('Authorization', `Bearer ${refreshedAccessToken}`);
        config.headers = headers;
        return apiClient.request(config);
      }
    }

    console.error('API error:', errorMsg);

    if (status >= 500) {
      pushGlobalToast('Error temporal del servidor. Intenta nuevamente.', 'error');
    } else if (status === 401) {
      pushGlobalToast('Necesitas iniciar sesion para continuar.', 'info');
    }

    return Promise.reject(error);
  }
);

export default apiClient;
