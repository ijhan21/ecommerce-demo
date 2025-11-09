import apiClient from './client';

/**
 * 사용자 인증 관련 API
 */
export const authAPI = {
  /**
   * 로그인
   * @param {Object} credentials - { email, password }
   */
  login: async (credentials) => {
    const response = await apiClient.post('/users/auth/login/', credentials);
    return response.data;
  },

  /**
   * 회원가입
   * @param {Object} userData - { email, username, password, password_confirm, ... }
   */
  register: async (userData) => {
    const response = await apiClient.post('/users/', userData);
    return response.data;
  },

  /**
   * 로그아웃
   * @param {string} refreshToken
   */
  logout: async (refreshToken) => {
    const response = await apiClient.post('/users/auth/logout/', {
      refresh: refreshToken,
    });
    return response.data;
  },

  /**
   * 토큰 갱신
   * @param {string} refreshToken
   */
  refresh: async (refreshToken) => {
    const response = await apiClient.post('/users/auth/refresh/', {
      refresh: refreshToken,
    });
    return response.data;
  },

  /**
   * 토큰 검증
   * @param {string} token
   */
  verify: async (token) => {
    const response = await apiClient.post('/users/auth/verify/', {
      token,
    });
    return response.data;
  },

  /**
   * 현재 사용자 정보 조회
   */
  getCurrentUser: async () => {
    const response = await apiClient.get('/users/me/');
    return response.data;
  },

  /**
   * 비밀번호 변경
   * @param {Object} passwords - { old_password, new_password, new_password_confirm }
   */
  changePassword: async (passwords) => {
    const response = await apiClient.post('/users/change-password/', passwords);
    return response.data;
  },
};
