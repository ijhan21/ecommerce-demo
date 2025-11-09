import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore, useCartStore } from '../store';
import { ordersAPI } from '../api';
import { getImageUrl } from '../utils/imageUrl';

const CheckoutPage = () => {
  const navigate = useNavigate();
  const { user, isAuthenticated } = useAuthStore();
  const { items, totalPrice, fetchCart } = useCartStore();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [formData, setFormData] = useState({
    shipping_name: user?.username || '',
    shipping_phone: '',
    shipping_address: '',
    shipping_address_detail: '',
    shipping_postal_code: '',
    note: '',
    payment_method: 'virtual',
  });

  const [validationErrors, setValidationErrors] = useState({});

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    if (items.length === 0) {
      alert('장바구니가 비어있습니다.');
      navigate('/cart');
    }
  }, [isAuthenticated, items, navigate]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    setValidationErrors({});
    setError(null);
  };

  const validateForm = () => {
    const errors = {};

    if (!formData.shipping_name.trim()) {
      errors.shipping_name = '받는 사람을 입력해주세요.';
    }

    if (!formData.shipping_phone.trim()) {
      errors.shipping_phone = '전화번호를 입력해주세요.';
    } else if (!/^[0-9-]+$/.test(formData.shipping_phone)) {
      errors.shipping_phone = '전화번호는 숫자와 하이픈(-)만 입력 가능합니다.';
    }

    if (!formData.shipping_postal_code.trim()) {
      errors.shipping_postal_code = '우편번호를 입력해주세요.';
    } else if (!/^\d{5}$/.test(formData.shipping_postal_code)) {
      errors.shipping_postal_code = '우편번호는 5자리 숫자로 입력해주세요.';
    }

    if (!formData.shipping_address.trim()) {
      errors.shipping_address = '주소를 입력해주세요.';
    }

    if (!formData.shipping_address_detail.trim()) {
      errors.shipping_address_detail = '상세주소를 입력해주세요.';
    }

    return errors;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const errors = validateForm();
    if (Object.keys(errors).length > 0) {
      setValidationErrors(errors);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const order = await ordersAPI.createFromCart(formData);
      alert('주문이 완료되었습니다.');
      navigate(`/orders/${order.order_number}`);
    } catch (err) {
      setError(err.response?.data?.detail || '주문 처리 중 오류가 발생했습니다.');
      if (err.response?.data) {
        setValidationErrors(err.response.data);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">주문/결제</h1>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 주문 정보 입력 폼 */}
        <div className="lg:col-span-2">
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* 배송 정보 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold mb-4">배송 정보</h2>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    받는 사람 *
                  </label>
                  <input
                    type="text"
                    name="shipping_name"
                    value={formData.shipping_name}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  {validationErrors.shipping_name && (
                    <p className="mt-1 text-sm text-red-600">{validationErrors.shipping_name}</p>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    전화번호 *
                  </label>
                  <input
                    type="tel"
                    name="shipping_phone"
                    value={formData.shipping_phone}
                    onChange={handleChange}
                    placeholder="010-1234-5678"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  {validationErrors.shipping_phone && (
                    <p className="mt-1 text-sm text-red-600">{validationErrors.shipping_phone}</p>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    우편번호 *
                  </label>
                  <input
                    type="text"
                    name="shipping_postal_code"
                    value={formData.shipping_postal_code}
                    onChange={handleChange}
                    placeholder="12345"
                    maxLength="5"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  {validationErrors.shipping_postal_code && (
                    <p className="mt-1 text-sm text-red-600">{validationErrors.shipping_postal_code}</p>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    주소 *
                  </label>
                  <input
                    type="text"
                    name="shipping_address"
                    value={formData.shipping_address}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  {validationErrors.shipping_address && (
                    <p className="mt-1 text-sm text-red-600">{validationErrors.shipping_address}</p>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    상세주소 *
                  </label>
                  <input
                    type="text"
                    name="shipping_address_detail"
                    value={formData.shipping_address_detail}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  {validationErrors.shipping_address_detail && (
                    <p className="mt-1 text-sm text-red-600">{validationErrors.shipping_address_detail}</p>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    배송 메모
                  </label>
                  <textarea
                    name="note"
                    value={formData.note}
                    onChange={handleChange}
                    rows="3"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="배송 시 요청사항을 입력해주세요."
                  />
                </div>
              </div>
            </div>

            {/* 결제 방법 */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold mb-4">결제 방법</h2>

              <div className="space-y-2">
                <label className="flex items-center space-x-3 p-3 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50">
                  <input
                    type="radio"
                    name="payment_method"
                    value="virtual"
                    checked={formData.payment_method === 'virtual'}
                    onChange={handleChange}
                    className="w-4 h-4"
                  />
                  <span>가상 결제 (테스트용)</span>
                </label>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading || items.length === 0}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white py-4 rounded-lg font-bold text-lg disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? '처리 중...' : `${Number(totalPrice).toLocaleString()}원 결제하기`}
            </button>
          </form>
        </div>

        {/* 주문 요약 */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow p-6 sticky top-4">
            <h2 className="text-xl font-bold mb-4">주문 상품</h2>

            <div className="space-y-3 mb-4 max-h-96 overflow-y-auto">
              {items.map((item) => (
                <div key={item.id} className="flex items-center space-x-3 pb-3 border-b">
                  {item.product.image ? (
                    <img
                      src={getImageUrl(item.product.image)}
                      alt={item.product.name}
                      className="w-16 h-16 object-cover rounded"
                    />
                  ) : (
                    <div className="w-16 h-16 bg-gray-200 rounded"></div>
                  )}
                  <div className="flex-grow">
                    <div className="font-medium text-sm">{item.product.name}</div>
                    <div className="text-sm text-gray-600">
                      {Number(item.price).toLocaleString()}원 × {item.quantity}
                    </div>
                  </div>
                  <div className="font-bold text-sm">
                    {Number(item.subtotal).toLocaleString()}원
                  </div>
                </div>
              ))}
            </div>

            <div className="space-y-2 pt-4 border-t">
              <div className="flex justify-between text-gray-600">
                <span>상품 금액</span>
                <span>{Number(totalPrice).toLocaleString()}원</span>
              </div>
              <div className="flex justify-between text-gray-600">
                <span>배송비</span>
                <span>무료</span>
              </div>
              <div className="flex justify-between text-xl font-bold pt-2 border-t">
                <span>총 결제금액</span>
                <span className="text-blue-600">
                  {Number(totalPrice).toLocaleString()}원
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CheckoutPage;
