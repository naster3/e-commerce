import type { FormEvent } from 'react';
import type { AuthForm } from '../../shared/types/auth';

type AuthCardProps = {
  error: string;
  form: AuthForm;
  isLogin: boolean;
  loading: boolean;
  onChange: (field: keyof AuthForm, value: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void | Promise<void>;
  onSwitchMode: (nextIsLogin: boolean) => void;
  success: string;
};

const inputClassName =
  'w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink';

export default function AuthCard({
  error,
  form,
  isLogin,
  loading,
  onChange,
  onSubmit,
  onSwitchMode,
  success,
}: AuthCardProps) {
  return (
    <section className="mx-auto mt-12 max-w-md rounded-2xl border border-line bg-surface p-8 shadow-soft">
      <div className="space-y-2 text-center">
        <h1 className="font-display text-4xl text-ink">{isLogin ? 'Iniciar sesion' : 'Crear cuenta'}</h1>
        <p className="text-sm text-muted">
          {isLogin
            ? 'Accede a tus pedidos, favoritos y checkout de forma rapida.'
            : 'Crea tu cuenta para guardar favoritos, revisar pedidos y comprar mas rapido.'}
        </p>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-2 rounded-full border border-line p-1">
        <button
          type="button"
          className={`rounded-full px-4 py-2 text-sm font-medium transition ${
            isLogin ? 'bg-ink text-white' : 'text-muted hover:text-ink'
          }`}
          onClick={() => onSwitchMode(true)}
        >
          Entrar
        </button>
        <button
          type="button"
          className={`rounded-full px-4 py-2 text-sm font-medium transition ${
            !isLogin ? 'bg-ink text-white' : 'text-muted hover:text-ink'
          }`}
          onClick={() => onSwitchMode(false)}
        >
          Crear cuenta
        </button>
      </div>

      <form className="mt-6 space-y-4" onSubmit={onSubmit}>
        {!isLogin ? (
          <>
            <label className="block space-y-2">
              <span className="text-sm font-medium text-ink">Usuario</span>
              <input
                className={inputClassName}
                value={form.username}
                onChange={(event) => onChange('username', event.target.value)}
                placeholder="nova.style"
              />
            </label>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block space-y-2">
                <span className="text-sm font-medium text-ink">Nombre</span>
                <input
                  className={inputClassName}
                  value={form.first_name}
                  onChange={(event) => onChange('first_name', event.target.value)}
                  placeholder="Camila"
                />
              </label>

              <label className="block space-y-2">
                <span className="text-sm font-medium text-ink">Apellido</span>
                <input
                  className={inputClassName}
                  value={form.last_name}
                  onChange={(event) => onChange('last_name', event.target.value)}
                  placeholder="Rodriguez"
                />
              </label>
            </div>
          </>
        ) : null}

        <label className="block space-y-2">
          <span className="text-sm font-medium text-ink">Email</span>
          <input
            type="email"
            required
            autoComplete="email"
            className={inputClassName}
            value={form.email}
            onChange={(event) => onChange('email', event.target.value)}
            placeholder="tu@email.com"
          />
        </label>

        <label className="block space-y-2">
          <span className="text-sm font-medium text-ink">Contrasena</span>
          <input
            type="password"
            required
            autoComplete={isLogin ? 'current-password' : 'new-password'}
            className={inputClassName}
            value={form.password}
            onChange={(event) => onChange('password', event.target.value)}
            placeholder="********"
          />
        </label>

        {!isLogin ? (
          <label className="block space-y-2">
            <span className="text-sm font-medium text-ink">Confirmar contrasena</span>
            <input
              type="password"
              required
              autoComplete="new-password"
              className={inputClassName}
              value={form.confirmPassword}
              onChange={(event) => onChange('confirmPassword', event.target.value)}
              placeholder="********"
            />
          </label>
        ) : null}

        {error ? <p className="rounded-2xl bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p> : null}
        {success ? (
          <p className="rounded-2xl bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{success}</p>
        ) : null}

        <button
          type="submit"
          disabled={loading}
          className="btn-primary w-full justify-center disabled:cursor-not-allowed disabled:opacity-70"
        >
          {loading ? 'Procesando...' : isLogin ? 'Entrar' : 'Crear cuenta'}
        </button>
      </form>
    </section>
  );
}
