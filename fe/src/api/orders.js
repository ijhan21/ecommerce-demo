import apiClient from './client';

/**
 * 주문 관련 API
 */
export const ordersAPI = {
  /**
   * 주문 목록 조회
   * @param {Object} params - { page, status }
   */
  getOrders: async (params = {}) => {
    const response = await apiClient.get('/orders/', { params });
    return response.data;
  },

  /**
   * 주문 상세 조회
   * @param {string} orderNumber - 주문 번호
   */
  getOrder: async (orderNumber) => {
    const response = await apiClient.get(`/orders/${orderNumber}/`);
    return response.data;
  },

  /**
   * 장바구니에서 주문 생성
   * @param {Object} orderData - { shipping_name, shipping_phone, shipping_address, ... }
   */
  createFromCart: async (orderData) => {
    const response = await apiClient.post('/orders/create_from_cart/', orderData);
    return response.data;
  },

  /**
   * 주문 결제
   * @param {string} orderNumber - 주문 번호
   */
  payOrder: async (orderNumber) => {
    const response = await apiClient.post(`/orders/${orderNumber}/pay/`);
    return response.data;
  },

  /**
   * 주문 취소
   * @param {string} orderNumber - 주문 번호
   */
  cancelOrder: async (orderNumber) => {
    const response = await apiClient.post(`/orders/${orderNumber}/cancel/`);
    return response.data;
  },
};
