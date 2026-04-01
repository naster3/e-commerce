import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import type { AxiosError } from 'axios';
import { useSearchParams } from 'react-router-dom';
import authService from '../../shared/services/authService';
import { defaultAuthForm, type AuthForm } from '../../shared/types/auth';

type SwitchModeOptions = {
  clearFeedback?: boolean;
};

export const useAuthFlow = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [isLogin, setIsLogin] = useState(searchParams.get('mode') !== 'register');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [form, setForm] = useState<AuthForm>(defaultAuthForm);

  useEffect(() => {
    setIsLogin(searchParams.get('mode') !== 'register');
  }, [searchParams]);

  const switchMode = (nextIsLogin: boolean, options?: SwitchModeOptions) => {
    const clearFeedback = options?.clearFeedback ?? true;

    setIsLogin(nextIsLogin);

    if (clearFeedback) {
      setError('');
      setSuccess('');
    }

    const nextSearchParams = new URLSearchParams(searchParams);

    if (nextIsLogin) {
      nextSearchParams.delete('mode');
    } else {
      nextSearchParams.set('mode', 'register');
    }

    setSearchParams(nextSearchParams, { replace: true });
  };

  const onChange = (field: keyof AuthForm, value: string) => {
    setError('');
    setSuccess('');
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
  };

  const handleLogin = async () => {
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      await authService.login({
        email: form.email,
        password: form.password,
      });

      setSuccess('Sesion iniciada correctamente. Redirigiendo...');

      window.setTimeout(() => {
        window.location.assign('/commerce/profile');
      }, 700);
    } catch (caughtError) {
      const axiosError = caughtError as AxiosError<{ message?: string }>;
      setError(axiosError.response?.data?.message ?? 'No fue posible iniciar sesion.');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async () => {
    if (form.password !== form.confirmPassword) {
      setError('Las contrasenas no coinciden.');
      return;
    }

    if (form.password.length < 6) {
      setError('La contrasena debe tener al menos 6 caracteres.');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');

    try {
      await authService.register({
        email: form.email,
        password: form.password,
        username: form.username || undefined,
        first_name: form.first_name || undefined,
        last_name: form.last_name || undefined,
      });

      setSuccess('Cuenta creada correctamente. Ahora puedes iniciar sesion.');
      setForm((current) => ({
        ...defaultAuthForm,
        email: current.email,
      }));
      switchMode(true, { clearFeedback: false });
    } catch (caughtError) {
      const axiosError = caughtError as AxiosError<{ message?: string }>;
      setError(axiosError.response?.data?.message ?? 'No fue posible crear la cuenta.');
    } finally {
      setLoading(false);
    }
  };

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (isLogin) {
      await handleLogin();
      return;
    }

    await handleRegister();
  };

  return {
    error,
    form,
    isLogin,
    loading,
    onChange,
    onSubmit,
    success,
    switchMode,
  };
};
