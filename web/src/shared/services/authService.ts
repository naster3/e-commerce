import axios from 'axios';
import { AUTH_BASE_URL } from '../config';
import { setAuthSession } from '../authStorage';

export type AuthUser = Record<string, unknown>;

export type LoginPayload = {
  email: string;
  password: string;
};

export type RegisterPayload = {
  email: string;
  password: string;
  username?: string;
  first_name?: string;
  last_name?: string;
};

export type LoginResponse = {
  access_token: string;
  refresh_token: string;
  user: AuthUser;
};

const authService = {
  async login(payload: LoginPayload): Promise<LoginResponse> {
    const response = await axios.post<LoginResponse>(`${AUTH_BASE_URL}/login`, payload);
    setAuthSession({
      accessToken: response.data.access_token,
      refreshToken: response.data.refresh_token,
      user: response.data.user,
    });
    return response.data;
  },

  async register(payload: RegisterPayload): Promise<unknown> {
    const response = await axios.post(`${AUTH_BASE_URL}/register`, payload);
    return response.data;
  },
};

export default authService;
