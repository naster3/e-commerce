import AuthCard from '../../components/auth/AuthCard';
import { useAuthFlow } from '../../app/hooks/useAuthFlow';

/**
 * `login.tsx` queda como punto de entrada de la pantalla.
 * La logica de auth vive en un hook y la UI del formulario en un componente
 * presentacional, para que futuras iteraciones no mezclen estado, requests y
 * markup en un solo archivo largo.
 */
export default function LoginPage() {
  const authFlow = useAuthFlow();

  return (
    <AuthCard
      error={authFlow.error}
      form={authFlow.form}
      isLogin={authFlow.isLogin}
      loading={authFlow.loading}
      onChange={authFlow.onChange}
      onSubmit={authFlow.onSubmit}
      onSwitchMode={authFlow.switchMode}
      success={authFlow.success}
    />
  );
}
