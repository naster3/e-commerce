import { useState } from 'react';
import type { AxiosError } from 'axios';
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

/**
 * Esta pantalla concentra dos flujos que, a nivel de producto, están
 * fuertemente relacionados:
 * 1. Inicio de sesión para usuarios existentes.
 * 2. Registro de una cuenta nueva para usuarios que todavía no han comprado.
 *
 * Mantener ambos casos en un solo componente reduce ruido en el router y
 * permite compartir casi toda la estructura visual. La diferencia real entre
 * ambos modos está en:
 * - el texto que se muestra al usuario,
 * - los campos adicionales requeridos para el registro,
 * - y el servicio que se invoca al enviar el formulario.
 */
export default function AuthSystem() {
  /**
   * `isLogin` controla la personalidad completa de la pantalla.
   * Cuando es `true`, el componente actúa como login.
   * Cuando es `false`, el componente actúa como registro.
   *
   * Esto permite reutilizar layout, estilos y feedback sin duplicar dos
   * pantallas casi idénticas.
   */
  const [isLogin, setIsLogin] = useState(true);

  /**
   * `loading` evita envíos múltiples mientras el request está en curso y
   * además permite deshabilitar los controles para que la interfaz se sienta
   * más segura y predecible.
   */
  const [loading, setLoading] = useState(false);

  /**
   * `error` guarda un mensaje listo para mostrarse al usuario cuando algo sale
   * mal, ya sea por validación local o por error devuelto desde la API.
   */
  const [error, setError] = useState('');

  /**
   * `success` sirve para comunicar estados positivos temporales:
   * - login correcto antes del redirect,
   * - registro correcto antes de invitar a iniciar sesión.
   */
  const [success, setSuccess] = useState('');

  /**
   * `form` concentra el estado de todos los inputs para mantenerlos
   * controlados. Aunque algunos campos solo se usan en modo registro, se
   * conservan siempre en el mismo objeto para simplificar resets y cambios.
   */
  const [form, setForm] = useState<AuthForm>(defaultForm);

  /**
   * Actualiza un campo concreto del formulario y, al mismo tiempo, limpia los
   * mensajes previos. Esto es importante porque:
   * - un error viejo deja de ser relevante apenas el usuario corrige el input;
   * - un mensaje de éxito tampoco debería quedarse "pegado" mientras el
   *   usuario sigue editando datos.
   */
  const onChange = (field: keyof AuthForm, value: string) => {
    setError('');
    setSuccess('');
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
  };

  /**
   * Flujo de login:
   * 1. Activa el estado de carga.
   * 2. Limpia mensajes anteriores para no mezclar estados.
   * 3. Llama al servicio de autenticación.
   * 4. Si todo sale bien, muestra confirmación breve.
   * 5. Redirige al perfil después de un pequeño retraso para que el usuario
   *    llegue a ver el feedback positivo.
   *
   * El servicio se encarga de persistir la sesión en almacenamiento local.
   */
  const handleLogin = async () => {
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      await authService.login({
        email: form.email,
        password: form.password,
      });

      setSuccess('Sesión iniciada correctamente. Redirigiendo...');

      window.setTimeout(() => {
        window.location.assign('/commerce/profile');
      }, 700);
    } catch (caughtError) {
      const axiosError = caughtError as AxiosError<{ message?: string }>;
      setError(axiosError.response?.data?.message ?? 'No fue posible iniciar sesión.');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Flujo de registro:
   * 1. Ejecuta validaciones rápidas del lado cliente para evitar requests
   *    innecesarios.
   * 2. Si pasa las validaciones, envía la data al backend.
   * 3. Tras éxito, cambia la pantalla a modo login y deja listo el email para
   *    que el usuario continúe con menos fricción.
   *
   * Importante: registrar no implica iniciar sesión automáticamente en este
   * flujo. Eso es deliberado para mantener simple la lógica y evitar estados
   * ambiguos si el backend exige verificación o pasos posteriores.
   */
  const handleRegister = async () => {
    if (form.password !== form.confirmPassword) {
      setError('Las contraseñas no coinciden.');
      return;
    }

    if (form.password.length < 6) {
      setError('La contraseña debe tener al menos 6 caracteres.');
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

      setSuccess('Cuenta creada correctamente. Ahora puedes iniciar sesión.');
      setIsLogin(true);
      setForm((current) => ({
        ...defaultForm,
        email: current.email,
      }));
    } catch (caughtError) {
      const axiosError = caughtError as AxiosError<{ message?: string }>;
      setError(axiosError.response?.data?.message ?? 'No fue posible crear la cuenta.');
    } finally {
      setLoading(false);
    }
  };

  /**
   * `onSubmit` decide qué flujo ejecutar según el modo actual.
   * De esta manera el botón principal y el formulario comparten una sola
   * salida, mientras que la lógica interna se mantiene clara y separada.
   */
  const onSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (isLogin) {
      await handleLogin();
      return;
    }

    await handleRegister();
  };

  return (
    <section className="mx-auto mt-12 max-w-md rounded-2xl border border-line bg-surface p-8 shadow-soft">
      {/**
       * Encabezado del módulo.
       * El título y la descripción cambian con el modo para que el usuario
       * entienda de inmediato si está entrando o creando su cuenta.
       */}
      <div className="space-y-2 text-center">
        <h1 className="font-display text-4xl text-ink">
          {isLogin ? 'Iniciar sesión' : 'Crear cuenta'}
        </h1>
        <p className="text-sm text-muted">
          {isLogin
            ? 'Accede a tus pedidos, favoritos y checkout de forma rápida.'
            : 'Crea tu cuenta para guardar favoritos, revisar pedidos y comprar más rápido.'}
        </p>
      </div>

      {/**
       * Selector de modo.
       * No es navegación real entre rutas, sino un switch visual para alternar
       * la variante del formulario dentro del mismo componente.
       */}
      <div className="mt-6 grid grid-cols-2 gap-2 rounded-full border border-line p-1">
        <button
          type="button"
          className={`rounded-full px-4 py-2 text-sm font-medium transition ${
            isLogin ? 'bg-ink text-white' : 'text-muted hover:text-ink'
          }`}
          onClick={() => {
            setIsLogin(true);
            setError('');
            setSuccess('');
          }}
        >
          Entrar
        </button>
        <button
          type="button"
          className={`rounded-full px-4 py-2 text-sm font-medium transition ${
            !isLogin ? 'bg-ink text-white' : 'text-muted hover:text-ink'
          }`}
          onClick={() => {
            setIsLogin(false);
            setError('');
            setSuccess('');
          }}
        >
          Crear cuenta
        </button>
      </div>

      <form className="mt-6 space-y-4" onSubmit={onSubmit}>
        {/**
         * Estos campos solo existen en registro porque ayudan a construir una
         * cuenta más completa desde el primer contacto.
         */}
        {!isLogin ? (
          <>
            <label className="block space-y-2">
              <span className="text-sm font-medium text-ink">Usuario</span>
              <input
                className="w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink"
                value={form.username}
                onChange={(event) => onChange('username', event.target.value)}
                placeholder="nova.style"
              />
            </label>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block space-y-2">
                <span className="text-sm font-medium text-ink">Nombre</span>
                <input
                  className="w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink"
                  value={form.first_name}
                  onChange={(event) => onChange('first_name', event.target.value)}
                  placeholder="Camila"
                />
              </label>

              <label className="block space-y-2">
                <span className="text-sm font-medium text-ink">Apellido</span>
                <input
                  className="w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink"
                  value={form.last_name}
                  onChange={(event) => onChange('last_name', event.target.value)}
                  placeholder="Rodríguez"
                />
              </label>
            </div>
          </>
        ) : null}

        {/**
         * Email y contraseña se usan en ambos modos.
         * En login son los datos mínimos necesarios para autenticar.
         * En registro son la base de la cuenta que se va a crear.
         */}
        <label className="block space-y-2">
          <span className="text-sm font-medium text-ink">Email</span>
          <input
            type="email"
            required
            autoComplete="email"
            className="w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink"
            value={form.email}
            onChange={(event) => onChange('email', event.target.value)}
            placeholder="tu@email.com"
          />
        </label>

        <label className="block space-y-2">
          <span className="text-sm font-medium text-ink">Contraseña</span>
          <input
            type="password"
            required
            autoComplete={isLogin ? 'current-password' : 'new-password'}
            className="w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink"
            value={form.password}
            onChange={(event) => onChange('password', event.target.value)}
            placeholder="••••••••"
          />
        </label>

        {/**
         * La confirmación de contraseña solo tiene sentido en el modo registro,
         * donde necesitamos reducir errores de digitación antes de enviar la
         * información al backend.
         */}
        {!isLogin ? (
          <label className="block space-y-2">
            <span className="text-sm font-medium text-ink">Confirmar contraseña</span>
            <input
              type="password"
              required
              autoComplete="new-password"
              className="w-full rounded-2xl border border-line bg-white px-4 py-3 outline-none transition focus:border-ink"
              value={form.confirmPassword}
              onChange={(event) => onChange('confirmPassword', event.target.value)}
              placeholder="••••••••"
            />
          </label>
        ) : null}

        {/**
         * Zona de feedback.
         * Solo se renderiza si existe algo relevante que comunicar.
         * El error se prioriza visualmente sobre el éxito para que el usuario
         * detecte el problema antes de volver a intentar.
         */}
        {error ? <p className="rounded-2xl bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p> : null}
        {success ? (
          <p className="rounded-2xl bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{success}</p>
        ) : null}

        {/**
         * CTA principal.
         * El texto cambia según el modo para que la acción sea explícita.
         * Mientras `loading` está activo se deshabilita para evitar doble envío.
         */}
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
