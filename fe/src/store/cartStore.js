import { create } from 'zustand';
import { cartAPI } from '../api';

/**
 * 장바구니 상태 관리 스토어
 */
export const useCartStore = create((set, get) => ({
  cart: null,
  items: [],
  totalPrice: 0,
  itemsCount: 0,
  loading: false,
  error: null,

  /**
   * 장바구니 조회
   */
  fetchCart: async () => {
    set({ loading: true, error: null });
    try {
      const data = await cartAPI.getCart();
      set({
        cart: data,
        items: data.items || [],
        totalPrice: data.total_price || 0,
        itemsCount: data.items_count || 0,
        loading: false,
      });
      return data;
    } catch (error) {
      set({
        error: error.response?.data?.detail || '장바구니를 불러올 수 없습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 장바구니에 상품 추가
   */
  addItem: async (productId, quantity = 1) => {
    set({ loading: true, error: null });
    try {
      const data = await cartAPI.addItem({
        product_id: productId,
        quantity,
      });
      set({
        cart: data,
        items: data.items || [],
        totalPrice: data.total_price || 0,
        itemsCount: data.items_count || 0,
        loading: false,
      });
      return data;
    } catch (error) {
      set({
        error: error.response?.data?.detail || '상품을 장바구니에 추가할 수 없습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 장바구니 아이템 수량 업데이트
   */
  updateItem: async (itemId, quantity) => {
    set({ loading: true, error: null });
    try {
      const data = await cartAPI.updateItem(itemId, quantity);
      set({
        cart: data,
        items: data.items || [],
        totalPrice: data.total_price || 0,
        itemsCount: data.items_count || 0,
        loading: false,
      });
      return data;
    } catch (error) {
      set({
        error: error.response?.data?.detail || '수량을 변경할 수 없습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 장바구니 아이템 삭제
   */
  removeItem: async (itemId) => {
    set({ loading: true, error: null });
    try {
      const data = await cartAPI.removeItem(itemId);
      set({
        cart: data,
        items: data.items || [],
        totalPrice: data.total_price || 0,
        itemsCount: data.items_count || 0,
        loading: false,
      });
      return data;
    } catch (error) {
      set({
        error: error.response?.data?.detail || '상품을 삭제할 수 없습니다.',
        loading: false,
      });
      throw error;
    }
  },

  /**
   * 장바구니 비우기
   */
  clearCart: async () => {
    set({ loading: true, error: null });
    try {
      await cartAPI.clearCart();
      set({
        cart: null,
        items: [],
        totalPrice: 0,
        itemsCount: 0,
        loading: false,
      });
    } catch (error) {
      set({
        error: error.response?.data?.detail || '장바구니를 비울 수 없습니다.',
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
