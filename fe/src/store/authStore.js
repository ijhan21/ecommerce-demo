import { create } from 'zustand';
import { authAPI } from '../api';

/**
 * 인증 상태 관리 스토어
 */
export const useAuthStore = create((set) => ({
  user: null,
  accessToken: localStorage.getItem('accessToken'),
  refreshToken: localStorage.getItem('refreshToken'),
  isAuthenticated: !!localStorage.getItem('accessToken'),
  loading: false,
  error: null,

  /**
   * 로그인
   */
  login: async (credentials) => {
    set({ loading: true, error: null });
    try {
      const data = await authAPI.login(credentials);
      const { access, refresh, user } = data;

      localStorage.setItem('accessToken', access);
      localStorage.setItem('refreshToken', refresh);

      set({
        user,
        accessToken: access,
        refreshToken: refresh,
        isAuthenticated: true,
        loading: false,
      });

      return data;
    } catch (error) {
      set({
        error: error.response?.data?.detail || '로그인에 실패했습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 회원가입
   */
  register: async (userData) => {
    set({ loading: true, error: null });
    try {
      const data = await authAPI.register(userData);
      set({ loading: false });
      return data;
    } catch (error) {
      set({
        error: error.response?.data || '회원가입에 실패했습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 로그아웃
   */
  logout: async () => {
    set({ loading: true, error: null });
    try {
      const refreshToken = localStorage.getItem('refreshToken');
      if (refreshToken) {
        await authAPI.logout(refreshToken);
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('accessToken');
      localStorage.removeItem('refreshToken');
      set({
        user: null,
        accessToken: null,
        refreshToken: null,
        isAuthenticated: false,
        loading: false,
      });
    }
  },

  /**
   * 현재 사용자 정보 가져오기
   */
  fetchCurrentUser: async () => {
    set({ loading: true, error: null });
    try {
      const user = await authAPI.getCurrentUser();
      set({ user, loading: false });
      return user;
    } catch (error) {
      set({
        error: error.response?.data?.detail || '사용자 정보를 가져올 수 없습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 에러 초기화
   */
  clearError: () => set({ error: null }),
}));
