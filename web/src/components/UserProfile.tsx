import { useCallback, useEffect, useState } from 'react';
import { AxiosError } from 'axios';
import { AUTH_BASE_URL } from '../shared/config';
import {
  clearAuthSession,
  getAccessToken,
  getRefreshToken,
} from '../shared/authStorage';
import apiClient from '../shared/apiClient';

type UserProfileData = {
  id?: string | number;
  username?: string;
  email?: string;
  first_name?: string;
  last_name?: string;
  is_active?: boolean;
  created_at?: string;
  last_login?: string;
};

type MeResponse = {
  user?: UserProfileData;
};

const formatDate = (value?: string): string => {
  if (!value) return 'N/A';
  return new Date(value).toLocaleDateString('es-DO', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
};

const getInitials = (user: UserProfileData | null): string => {
  const first = user?.first_name?.charAt(0) || '';
  const last = user?.last_name?.charAt(0) || '';
  return (first + last).toUpperCase() || 'U';
};

const getDisplayName = (user: UserProfileData | null): string => {
  if (!user) return 'Usuario';
  if (user.first_name && user.last_name) return `${user.first_name} ${user.last_name}`;
  if (user.username) return user.username;
  if (user.email) return user.email.split('@')[0] || 'Usuario';
  return 'Usuario';
};

const UserProfile = () => {
  const [user, setUser] = useState<UserProfileData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchUserData = useCallback(async () => {
    try {
      setLoading(true);
      const token = getAccessToken();
      if (!token) {
        window.location.href = '/commerce/login';
        return;
      }

      const response = await apiClient.get<MeResponse>(`${AUTH_BASE_URL}/me`);
      setUser(response.data.user || null);
      setError(null);
    } catch (err: unknown) {
      const axiosError = err as AxiosError;
      if (axiosError.response?.status === 401) {
        clearAuthSession();
        window.location.href = '/commerce/login';
        return;
      }
      console.error('Error fetching user:', err);
      setError('No se pudo cargar el perfil');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchUserData();
  }, [fetchUserData]);

  const handleLogout = useCallback(async () => {
    const confirmed = window.confirm('¿Seguro que deseas cerrar sesión?');
    if (!confirmed) return;

    try {
      const refreshToken = getRefreshToken();
      await apiClient.post(`${AUTH_BASE_URL}/logout`, { refresh_token: refreshToken });
    } catch (err: unknown) {
      console.error('Logout error:', err);
    } finally {
      clearAuthSession();
      window.location.href = '/commerce/login';
    }
  }, []);

  if (loading) {
    return (
      <section className="mx-auto mt-10 max-w-xl rounded-2xl border border-line bg-surface p-8">
        <p className="text-sm text-slate-500">Cargando perfil...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="mx-auto mt-10 max-w-xl rounded-2xl border border-danger/30 bg-danger/5 p-8">
        <p className="text-sm text-danger">{error}</p>
        <button type="button" className="btn btn-secondary mt-4" onClick={fetchUserData}>
          Reintentar
        </button>
      </section>
    );
  }

  return (
    <section className="mx-auto mt-10 max-w-xl rounded-2xl border border-line bg-surface p-8">
      <div className="flex items-center gap-4">
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary-600 text-xl font-bold text-white">
          {getInitials(user)}
        </div>
        <div>
          <h1 className="text-xl font-semibold text-ink">{getDisplayName(user)}</h1>
          <p className="text-sm text-slate-500">{user?.email || 'Sin email'}</p>
        </div>
      </div>

      <dl className="mt-6 grid grid-cols-1 gap-3 rounded-xl border border-line bg-white p-4 text-sm sm:grid-cols-2">
        <div>
          <dt className="text-slate-500">ID</dt>
          <dd className="font-medium text-ink">{user?.id || 'N/A'}</dd>
        </div>
        <div>
          <dt className="text-slate-500">Usuario</dt>
          <dd className="font-medium text-ink">{user?.username || 'N/A'}</dd>
        </div>
        <div>
          <dt className="text-slate-500">Miembro desde</dt>
          <dd className="font-medium text-ink">{formatDate(user?.created_at)}</dd>
        </div>
        <div>
          <dt className="text-slate-500">Último acceso</dt>
          <dd className="font-medium text-ink">{formatDate(user?.last_login)}</dd>
        </div>
      </dl>

      <div className="mt-6 flex justify-end">
        <button type="button" className="btn btn-secondary" onClick={handleLogout}>
          Cerrar sesión
        </button>
      </div>
    </section>
  );
};

export default UserProfile;
