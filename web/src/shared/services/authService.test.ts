import { beforeEach, describe, expect, it, vi } from 'vitest';
import apiClient from '../apiClient';
import {
  clearAuthSession,
  getAccessToken,
  getRefreshToken,
  getStoredUser,
  setAuthSession,
} from '../authStorage';
import authService from './authService';

vi.mock('../apiClient', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
}));

type MockedApiClient = {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
};

const mockedApiClient = apiClient as unknown as MockedApiClient;

function installWindowMock() {
  const store = new Map<string, string>();

  vi.stubGlobal('window', {
    localStorage: {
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
    },
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(() => true),
  });
}

describe('authService', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    installWindowMock();
    clearAuthSession();
  });

  it('persists the current user returned by /auth/me', async () => {
    mockedApiClient.get.mockResolvedValueOnce({
      data: {
        user: {
          id: 'user-1',
          email: 'user@example.com',
          first_name: 'Ada',
        },
      },
    });

    const user = await authService.getCurrentUser();

    expect(user).toEqual({
      id: 'user-1',
      email: 'user@example.com',
      first_name: 'Ada',
    });
    expect(mockedApiClient.get).toHaveBeenCalledWith('/auth/me');
    expect(getStoredUser()).toEqual({
      id: 'user-1',
      email: 'user@example.com',
      first_name: 'Ada',
    });
  });

  it('logs out with the stored refresh token and always clears local session', async () => {
    setAuthSession({
      accessToken: 'access-token',
      refreshToken: 'refresh-token',
      user: { id: 'user-1' },
    });
    mockedApiClient.post.mockRejectedValueOnce(new Error('network error'));

    await expect(authService.logout()).rejects.toThrow('network error');

    expect(mockedApiClient.post).toHaveBeenCalledWith(
      '/auth/logout',
      { refresh_token: 'refresh-token' },
      expect.objectContaining({ skipAuthRefresh: true })
    );
    expect(getAccessToken()).toBeNull();
    expect(getRefreshToken()).toBeNull();
    expect(getStoredUser()).toBeNull();
  });
});
