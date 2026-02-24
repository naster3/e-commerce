import { useState } from 'react';
import { AxiosError } from 'axios';
import authService from '../../../shared/services/authService';

type AuthForm = {
  email: string;
  password: string;
  username: string;
  first_name: string;
  last_name: string;
  confirmPassword: string;
};

const defaultForm: AuthForm = {
  email: '',
  password: '',
  username: '',
  first_name: '',
  last_name: '',
  confirmPassword: '',
};

const AuthSystem = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [form, setForm] = useState<AuthForm>(defaultForm);

  const onChange = (field: keyof AuthForm, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    setError('');
    setSuccess('');
  };

  const handleLogin = async () => {
    try {
      setLoading(true);
      setError('');
      await authService.login({
        email: form.email,
        password: form.password,
      });

      setSuccess('Inicio de sesión exitoso');
      window.setTimeout(() => {
        window.location.href = '/commerce/profile';
      }, 700);
    } catch (err: unknown) {
      const axiosError = err as AxiosError<{ message?: string }>;
      setError(axiosError.response?.data?.message || 'No se pudo iniciar sesión');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async () => {
    if (form.password !== form.confirmPassword) {
      setError('Las contraseñas no coinciden');
      return;
    }
    if (form.password.length < 8) {
      setError('La contraseña debe tener al menos 8 caracteres');
      return;
    }

    try {
      setLoading(true);
      setError('');
      await authService.register({
        email: form.email,
        password: form.password,
        username: form.username || undefined,
        first_name: form.first_name || undefined,
        last_name: form.last_name || undefined,
      });
      setSuccess('Registro exitoso, ahora puedes iniciar sesión');
      setIsLogin(true);
      setForm(defaultForm);
    } catch (err: unknown) {
      const axiosError = err as AxiosError<{ message?: string }>;
      setError(axiosError.response?.data?.message || 'No se pudo registrar');
    } finally {
      setLoading(false);
    }
  };

  const onSubmit = () => {
    if (isLogin) {
      void handleLogin();
      return;
    }
    void handleRegister();
  };

  return (
    <section className="mx-auto mt-12 max-w-md rounded-2xl border border-line bg-surface p-8">
      <h1 className="text-2xl font-semibold text-ink">{isLogin ? 'Iniciar sesión' : 'Registro'}</h1>
      <p className="mt-2 text-sm text-slate-500">
        {isLogin ? 'Accede a tu cuenta para continuar.' : 'Crea tu cuenta para comprar.'}
      </p>

      <div className="mt-4 flex gap-2">
        <button
          type="button"
          className={`btn ${isLogin ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setIsLogin(true)}
        >
          Login
        </button>
        <button
          type="button"
          className={`btn ${!isLogin ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setIsLogin(false)}
        >
          Register
        </button>
      </div>

      <div className="mt-6 space-y-3">
        {!isLogin && (
          <>
            <input
              className="input"
              placeholder="Username"
              value={form.username}
              onChange={(e) => onChange('username', e.target.value)}
            />
            <div className="grid grid-cols-2 gap-3">
              <input
                className="input"
                placeholder="Nombre"
                value={form.first_name}
                onChange={(e) => onChange('first_name', e.target.value)}
              />
              <input
                className="input"
                placeholder="Apellido"
                value={form.last_name}
                onChange={(e) => onChange('last_name', e.target.value)}
              />
            </div>
          </>
        )}

        <input
          className="input"
          placeholder="Email"
          type="email"
          value={form.email}
          onChange={(e) => onChange('email', e.target.value)}
        />
        <input
          className="input"
          placeholder="Password"
          type="password"
          value={form.password}
          onChange={(e) => onChange('password', e.target.value)}
        />

        {!isLogin && (
          <input
            className="input"
            placeholder="Confirm Password"
            type="password"
            value={form.confirmPassword}
            onChange={(e) => onChange('confirmPassword', e.target.value)}
          />
        )}
      </div>

      {error && <p className="mt-4 text-sm text-danger">{error}</p>}
      {success && <p className="mt-4 text-sm text-success">{success}</p>}

      <button type="button" className="btn btn-primary mt-6 w-full" onClick={onSubmit} disabled={loading}>
        {loading ? 'Procesando...' : isLogin ? 'Entrar' : 'Crear cuenta'}
      </button>
    </section>
  );
};

export default AuthSystem;
