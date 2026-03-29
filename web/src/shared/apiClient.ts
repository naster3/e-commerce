import axios, { AxiosHeaders, type InternalAxiosRequestConfig } from 'axios';
import { MONOLITH_BASE_URL } from './config';
import { getAccessToken } from './authStorage';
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

type ApiError = Error & { code?: string };

type RequestConfigWithIdempotency = InternalAxiosRequestConfig & {
  idempotencyKey?: string;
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

apiClient.interceptors.request.use(
  (config: RequestConfigWithIdempotency) => {
    const url = config.url || '';
    const headers = AxiosHeaders.from(config.headers || {});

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
  (error: any) => {
    const status = Number(error?.response?.status || 0);
    const errorMsg = error.response?.data || error.message;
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
