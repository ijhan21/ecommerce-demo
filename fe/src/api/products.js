import apiClient from './client';

/**
 * 상품 관련 API
 */
export const productsAPI = {
  /**
   * 상품 목록 조회
   * @param {Object} params - { page, category, min_price, max_price, search, ordering }
   */
  getProducts: async (params = {}) => {
    const response = await apiClient.get('/products/', { params });
    return response.data;
  },

  /**
   * 상품 상세 조회
   * @param {string} slug - 상품 slug
   */
  getProduct: async (slug) => {
    const response = await apiClient.get(`/products/${slug}/`);
    return response.data;
  },

  /**
   * 인기 상품 조회
   */
  getPopularProducts: async () => {
    const response = await apiClient.get('/products/popular/');
    return response.data;
  },

  /**
   * 추천 상품 조회
   */
  getFeaturedProducts: async () => {
    const response = await apiClient.get('/products/featured/');
    return response.data;
  },

  /**
   * 최신 상품 조회
   */
  getRecentProducts: async () => {
    const response = await apiClient.get('/products/recent/');
    return response.data;
  },

  /**
   * 카테고리 목록 조회
   */
  getCategories: async () => {
    const response = await apiClient.get('/products/categories/');
    return response.data;
  },

  /**
   * 카테고리 상세 조회
   * @param {string} slug - 카테고리 slug
   */
  getCategory: async (slug) => {
    const response = await apiClient.get(`/products/categories/${slug}/`);
    return response.data;
  },
};
