import { useCallback, useEffect, useState } from 'react';
import { AxiosError } from 'axios';
import { Link, useNavigate } from 'react-router-dom';
import SectionHeading from '../SectionHeading';
import {
  clearAuthSession,
  getAccessToken,
  getRefreshToken,
} from '../../shared/authStorage';
import apiClient from '../../shared/apiClient';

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
  const navigate = useNavigate();
  const [user, setUser] = useState<UserProfileData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchUserData = useCallback(async () => {
    try {
      setLoading(true);
      const token = getAccessToken();
      if (!token) {
        navigate('/commerce/login', { replace: true });
        return;
      }

      const response = await apiClient.get<MeResponse>('/auth/me');
      setUser(response.data.user || null);
      setError(null);
    } catch (err: unknown) {
      const axiosError = err as AxiosError;
      if (axiosError.response?.status === 401) {
        clearAuthSession();
        navigate('/commerce/login', { replace: true });
        return;
      }
      console.error('Error fetching user:', err);
      setError('No se pudo cargar el perfil');
    } finally {
      setLoading(false);
    }
  }, [navigate]);

  useEffect(() => {
    void fetchUserData();
  }, [fetchUserData]);

  const handleLogout = useCallback(async () => {
    const confirmed = window.confirm('Seguro que deseas cerrar sesion?');
    if (!confirmed) return;

    try {
      const refreshToken = getRefreshToken();
      await apiClient.post('/auth/logout', { refresh_token: refreshToken });
    } catch (err: unknown) {
      console.error('Logout error:', err);
    } finally {
      clearAuthSession();
      navigate('/commerce/login', { replace: true });
    }
  }, [navigate]);

  if (loading) {
    return (
      <div className="container-shell py-10">
        <section className="hero-panel mx-auto max-w-4xl p-8 md:p-10">
          <p className="text-sm text-slate-500">Cargando perfil...</p>
        </section>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container-shell py-10">
        <section className="surface mx-auto max-w-4xl border-danger/30 bg-danger/5 p-8 md:p-10">
          <p className="eyebrow text-danger">Perfil</p>
          <h1 className="mt-3 text-3xl font-semibold text-ink">No se pudo cargar tu cuenta.</h1>
          <p className="mt-2 text-sm text-danger">{error}</p>
          <button type="button" className="btn btn-secondary mt-5" onClick={fetchUserData}>
            Reintentar
          </button>
        </section>
      </div>
    );
  }

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-10">
      <section className="hero-panel p-6 md:p-8">
        <div className="grid gap-8 lg:grid-cols-[1fr_0.78fr] lg:items-end">
          <div className="space-y-5">
            <SectionHeading
              eyebrow="Commerce / Perfil"
              title="Tu cuenta privada vive dentro del mismo universo visual de la tienda."
              description="Revisamos los datos del usuario con un lenguaje mas editorial, pero sin perder la utilidad de una vista operativa."
            />
            <div className="flex flex-wrap gap-3">
              <Link to="/commerce/orders" className="btn btn-secondary">
                Ver ordenes
              </Link>
              <button type="button" className="btn btn-danger" onClick={handleLogout}>
                Cerrar sesion
              </button>
            </div>
          </div>

          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
            <p className="eyebrow text-white/55">Miembro</p>
            <div className="mt-4 flex items-center gap-4">
              <div className="flex h-16 w-16 items-center justify-center rounded-full bg-white/10 text-xl font-bold text-white">
                {getInitials(user)}
              </div>
              <div>
                <p className="text-2xl font-semibold">{getDisplayName(user)}</p>
                <p className="mt-1 text-sm text-white/68">{user?.email || 'Sin email'}</p>
              </div>
            </div>
            <p className="mt-5 text-sm text-white/68">
              Miembro desde {formatDate(user?.created_at)}.
            </p>
          </div>
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="surface p-6">
          <p className="eyebrow">Datos de la cuenta</p>
          <h2 className="mt-2 text-xl font-semibold text-ink">Identidad y acceso.</h2>
          <dl className="mt-5 grid grid-cols-1 gap-4 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-slate-500">ID</dt>
              <dd className="mt-1 font-medium text-ink">{user?.id || 'N/A'}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Usuario</dt>
              <dd className="mt-1 font-medium text-ink">{user?.username || 'N/A'}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Miembro desde</dt>
              <dd className="mt-1 font-medium text-ink">{formatDate(user?.created_at)}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Ultimo acceso</dt>
              <dd className="mt-1 font-medium text-ink">{formatDate(user?.last_login)}</dd>
            </div>
          </dl>
        </div>

        <div className="surface p-6">
          <p className="eyebrow">Estado</p>
          <h2 className="mt-2 text-xl font-semibold text-ink">Resumen rapido.</h2>
          <div className="mt-5 space-y-4 text-sm text-slate-600">
            <div className="rounded-[1.15rem] border border-[#eee4d8] bg-[#fbf7f0] p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#7c7064]">
                Cuenta
              </p>
              <p className="mt-2 font-medium text-ink">
                {user?.is_active ? 'Activa y disponible para comprar' : 'Inactiva'}
              </p>
            </div>
            <div className="rounded-[1.15rem] border border-[#eee4d8] bg-[#fbf7f0] p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#7c7064]">
                Correo principal
              </p>
              <p className="mt-2 break-all font-medium text-ink">{user?.email || 'Sin email'}</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default UserProfile;
