const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';
const AUTH_TOKEN_KEY = 'auth_token';
const USER_KEY = 'user';

type StoredUser = Record<string, unknown>;

type AuthSessionInput = {
  accessToken?: string | null;
  refreshToken?: string | null;
  user?: StoredUser | null;
};

function getStorage(): Storage | null {
  if (typeof window === 'undefined') {
    return null;
  }
  return window.localStorage;
}

export function getAccessToken(): string | null {
  const storage = getStorage();
  if (!storage) {
    return null;
  }
  return storage.getItem(ACCESS_TOKEN_KEY) || storage.getItem(AUTH_TOKEN_KEY);
}

export function getRefreshToken(): string | null {
  const storage = getStorage();
  if (!storage) {
    return null;
  }
  return storage.getItem(REFRESH_TOKEN_KEY);
}

export function hasAccessToken(): boolean {
  return Boolean(getAccessToken());
}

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
}

export function clearAuthSession() {
  const storage = getStorage();
  if (!storage) {
    return;
  }

  storage.removeItem(ACCESS_TOKEN_KEY);
  storage.removeItem(REFRESH_TOKEN_KEY);
  storage.removeItem(AUTH_TOKEN_KEY);
  storage.removeItem(USER_KEY);
}
