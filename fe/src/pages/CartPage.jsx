import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore, useCartStore } from '../store';
import { getImageUrl } from '../utils/imageUrl';

const CartPage = () => {
  const navigate = useNavigate();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const {
    items,
    totalPrice,
    loading,
    error,
    fetchCart,
    updateItem,
    removeItem,
    clearCart,
  } = useCartStore();

  const [updating, setUpdating] = useState({});

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }
    fetchCart();
  }, [isAuthenticated, navigate, fetchCart]);

  const handleQuantityChange = async (itemId, newQuantity) => {
    if (newQuantity < 1 || newQuantity > 999) return;

    setUpdating({ ...updating, [itemId]: true });
    try {
      await updateItem(itemId, newQuantity);
    } catch (err) {
      alert('수량 변경에 실패했습니다.');
    } finally {
      setUpdating({ ...updating, [itemId]: false });
    }
  };

  const handleRemoveItem = async (itemId) => {
    if (!confirm('이 상품을 장바구니에서 삭제하시겠습니까?')) return;

    try {
      await removeItem(itemId);
    } catch (err) {
      alert('상품 삭제에 실패했습니다.');
    }
  };

  const handleClearCart = async () => {
    if (!confirm('장바구니를 비우시겠습니까?')) return;

    try {
      await clearCart();
    } catch (err) {
      alert('장바구니 비우기에 실패했습니다.');
    }
  };

  const handleCheckout = () => {
    if (items.length === 0) {
      alert('장바구니가 비어있습니다.');
      return;
    }
    navigate('/checkout');
  };

  if (loading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          {error}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold">장바구니</h1>
        {items.length > 0 && (
          <button
            onClick={handleClearCart}
            className="text-red-600 hover:text-red-700 font-medium"
          >
            전체 삭제
          </button>
        )}
      </div>

      {items.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500 text-lg mb-4">장바구니가 비어있습니다.</p>
          <Link
            to="/products"
            className="inline-block bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium"
          >
            쇼핑 계속하기
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* 장바구니 아이템 목록 */}
          <div className="lg:col-span-2 space-y-4">
            {items.map((item) => (
              <div
                key={item.id}
                className="bg-white rounded-lg shadow p-6 flex items-center space-x-4"
              >
                {/* 상품 이미지 */}
                <Link to={`/products/${item.product.slug}`} className="flex-shrink-0">
                  {item.product.image ? (
                    <img
                      src={getImageUrl(item.product.image)}
                      alt={item.product.name}
                      className="w-24 h-24 object-cover rounded"
                    />
                  ) : (
                    <div className="w-24 h-24 bg-gray-200 rounded flex items-center justify-center">
                      <span className="text-gray-400 text-xs">No Image</span>
                    </div>
                  )}
                </Link>

                {/* 상품 정보 */}
                <div className="flex-grow">
                  <Link
                    to={`/products/${item.product.slug}`}
                    className="font-semibold text-lg hover:text-blue-600"
                  >
                    {item.product.name}
                  </Link>

                  <div className="text-gray-600 mt-1">
                    {Number(item.price).toLocaleString()}원
                  </div>

                  {/* 수량 조절 */}
                  <div className="flex items-center space-x-3 mt-3">
                    <button
                      onClick={() => handleQuantityChange(item.id, item.quantity - 1)}
                      disabled={updating[item.id]}
                      className="w-8 h-8 border border-gray-300 rounded hover:bg-gray-100 disabled:opacity-50"
                    >
                      -
                    </button>
                    <span className="w-12 text-center font-medium">
                      {item.quantity}
                    </span>
                    <button
                      onClick={() => handleQuantityChange(item.id, item.quantity + 1)}
                      disabled={updating[item.id]}
                      className="w-8 h-8 border border-gray-300 rounded hover:bg-gray-100 disabled:opacity-50"
                    >
                      +
                    </button>
                  </div>
                </div>

                {/* 소계 및 삭제 버튼 */}
                <div className="flex flex-col items-end space-y-3">
                  <div className="text-xl font-bold">
                    {Number(item.subtotal).toLocaleString()}원
                  </div>
                  <button
                    onClick={() => handleRemoveItem(item.id)}
                    className="text-red-600 hover:text-red-700 text-sm"
                  >
                    삭제
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* 주문 요약 */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-6 sticky top-4">
              <h2 className="text-xl font-bold mb-4">주문 요약</h2>

              <div className="space-y-3 mb-6">
                <div className="flex justify-between text-gray-600">
                  <span>상품 금액</span>
                  <span>{Number(totalPrice).toLocaleString()}원</span>
                </div>
                <div className="flex justify-between text-gray-600">
                  <span>배송비</span>
                  <span>무료</span>
                </div>
                <div className="border-t pt-3 flex justify-between text-xl font-bold">
                  <span>총 결제금액</span>
                  <span className="text-blue-600">
                    {Number(totalPrice).toLocaleString()}원
                  </span>
                </div>
              </div>

              <button
                onClick={handleCheckout}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-medium mb-3"
              >
                주문하기
              </button>

              <Link
                to="/products"
                className="block w-full text-center border border-gray-300 hover:bg-gray-50 text-gray-700 py-3 rounded-lg font-medium"
              >
                쇼핑 계속하기
              </Link>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CartPage;
