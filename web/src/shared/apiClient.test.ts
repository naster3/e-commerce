import {
  AxiosError,
  type AxiosResponse,
  type InternalAxiosRequestConfig,
} from 'axios';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { authRefreshClient, apiClient } from './apiClient';
import {
  clearAuthSession,
  getAccessToken,
  getRefreshToken,
  setAuthSession,
} from './authStorage';
import { pushGlobalToast } from '../app/state/uiStore';

vi.mock('../app/state/uiStore', () => ({
  pushGlobalToast: vi.fn(),
}));

function createLocalStorageMock() {
  const store = new Map<string, string>();

  return {
    getItem: (key: string) => store.get(key) ?? null,
    setItem: (key: string, value: string) => {
      store.set(key, value);
    },
    removeItem: (key: string) => {
      store.delete(key);
    },
    clear: () => {
      store.clear();
    },
  };
}

function installWindowMock() {
  const listeners = new Map<string, Set<(event: Event) => void>>();
  const localStorage = createLocalStorageMock();

  vi.stubGlobal('window', {
    localStorage,
    addEventListener: (type: string, listener: (event: Event) => void) => {
      const bucket = listeners.get(type) ?? new Set<(event: Event) => void>();
      bucket.add(listener);
      listeners.set(type, bucket);
    },
    removeEventListener: (type: string, listener: (event: Event) => void) => {
      listeners.get(type)?.delete(listener);
    },
    dispatchEvent: (event: Event) => {
      listeners.get(event.type)?.forEach((listener) => listener(event));
      return true;
    },
  });
}

function buildResponse<T>(
  config: InternalAxiosRequestConfig,
  status: number,
  data: T
): AxiosResponse<T> {
  return {
    config,
    data,
    headers: {},
    status,
    statusText: status >= 400 ? 'Error' : 'OK',
  };
}

function buildHttpError<T>(
  config: InternalAxiosRequestConfig,
  status: number,
  data: T
) {
  return new AxiosError(
    status >= 500 ? 'Server Error' : 'Unauthorized',
    'ERR_BAD_RESPONSE',
    config,
    undefined,
    buildResponse(config, status, data)
  );
}

describe('apiClient auth refresh flow', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    installWindowMock();
    clearAuthSession();
  });

  it('refreshes the session, persists rotated tokens, and retries the protected request', async () => {
    let protectedRequestCount = 0;

    setAuthSession({
      accessToken: 'stale-access-token',
      refreshToken: 'initial-refresh-token',
      user: { id: 'user-1' },
    });

    apiClient.defaults.adapter = vi.fn(async (config) => {
      if (config.url === '/orders') {
        protectedRequestCount += 1;
        const authorizationHeader = String(config.headers?.Authorization || '');

        if (protectedRequestCount === 1) {
          throw buildHttpError(config, 401, { message: 'expired access token' });
        }

        expect(authorizationHeader).toBe('Bearer rotated-access-token');
        return buildResponse(config, 200, { orders: [] });
      }

      return buildResponse(config, 404, { message: 'not found' });
    });

    authRefreshClient.defaults.adapter = vi.fn(async (config) => {
      expect(String(config.headers?.Authorization || '')).toBe(
        'Bearer initial-refresh-token'
      );
      return buildResponse(config, 200, {
        access_token: 'rotated-access-token',
        refresh_token: 'rotated-refresh-token',
        token_type: 'Bearer',
      });
    });

    const response = await apiClient.get('/orders');

    expect(response.status).toBe(200);
    expect(protectedRequestCount).toBe(2);
    expect(getAccessToken()).toBe('rotated-access-token');
    expect(getRefreshToken()).toBe('rotated-refresh-token');
    expect(pushGlobalToast).not.toHaveBeenCalled();
  });

  it('clears the local session when refresh fails', async () => {
    setAuthSession({
      accessToken: 'stale-access-token',
      refreshToken: 'expired-refresh-token',
      user: { id: 'user-1' },
    });

    apiClient.defaults.adapter = vi.fn(async (config) => {
      if (config.url === '/orders') {
        throw buildHttpError(config, 401, { message: 'expired access token' });
      }

      return buildResponse(config, 404, { message: 'not found' });
    });

    authRefreshClient.defaults.adapter = vi.fn(async (config) => {
      throw buildHttpError(config, 401, { message: 'expired refresh token' });
    });

    await expect(apiClient.get('/orders')).rejects.toBeDefined();

    expect(getAccessToken()).toBeNull();
    expect(getRefreshToken()).toBeNull();
    expect(pushGlobalToast).toHaveBeenCalledWith(
      'Necesitas iniciar sesion para continuar.',
      'info'
    );
  });
});
