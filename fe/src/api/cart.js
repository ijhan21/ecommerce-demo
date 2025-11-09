import apiClient from './client';

/**
 * 장바구니 관련 API
 */
export const cartAPI = {
  /**
   * 장바구니 조회
   */
  getCart: async () => {
    const response = await apiClient.get('/cart/');
    return response.data;
  },

  /**
   * 장바구니에 상품 추가
   * @param {Object} item - { product_id, quantity }
   */
  addItem: async (item) => {
    const response = await apiClient.post('/cart/add_item/', item);
    return response.data;
  },

  /**
   * 장바구니 아이템 수량 업데이트
   * @param {number} itemId - 장바구니 아이템 ID
   * @param {number} quantity - 변경할 수량
   */
  updateItem: async (itemId, quantity) => {
    const response = await apiClient.patch(`/cart/items/${itemId}/`, { quantity });
    return response.data;
  },

  /**
   * 장바구니 아이템 삭제
   * @param {number} itemId - 장바구니 아이템 ID
   */
  removeItem: async (itemId) => {
    const response = await apiClient.delete(`/cart/items/${itemId}/`);
    return response.data;
  },

  /**
   * 장바구니 비우기
   */
  clearCart: async () => {
    const response = await apiClient.delete('/cart/clear/');
    return response.data;
  },
};
