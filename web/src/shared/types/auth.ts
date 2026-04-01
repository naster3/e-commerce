export type AuthForm = {
  email: string;
  password: string;
  username: string;
  first_name: string;
  last_name: string;
  confirmPassword: string;
};

export const defaultAuthForm: AuthForm = {
  email: '',
  password: '',
  username: '',
  first_name: '',
  last_name: '',
  confirmPassword: '',
};
