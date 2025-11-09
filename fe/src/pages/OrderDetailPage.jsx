import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../store';
import { ordersAPI } from '../api';
import { getImageUrl } from '../utils/imageUrl';

const OrderDetailPage = () => {
  const { orderNumber } = useParams();
  const navigate = useNavigate();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }
    fetchOrder();
  }, [isAuthenticated, orderNumber, navigate]);

  const fetchOrder = async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await ordersAPI.getOrder(orderNumber);
      setOrder(data);
      setLoading(false);
    } catch (err) {
      setError('주문 정보를 불러오는데 실패했습니다.');
      setLoading(false);
    }
  };

  const handlePayment = async () => {
    if (!confirm('결제를 진행하시겠습니까?')) return;

    setActionLoading(true);
    try {
      const data = await ordersAPI.payOrder(orderNumber);
      setOrder(data);
      alert('결제가 완료되었습니다.');
    } catch (err) {
      alert(err.response?.data?.detail || '결제에 실패했습니다.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleCancel = async () => {
    if (!confirm('주문을 취소하시겠습니까?')) return;

    setActionLoading(true);
    try {
      const data = await ordersAPI.cancelOrder(orderNumber);
      setOrder(data);
      alert('주문이 취소되었습니다.');
    } catch (err) {
      alert(err.response?.data?.detail || '주문 취소에 실패했습니다.');
    } finally {
      setActionLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      paid: 'bg-blue-100 text-blue-800',
      processing: 'bg-purple-100 text-purple-800',
      shipped: 'bg-indigo-100 text-indigo-800',
      delivered: 'bg-green-100 text-green-800',
      cancelled: 'bg-red-100 text-red-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  if (loading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          {error || '주문을 찾을 수 없습니다.'}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <Link to="/orders" className="text-blue-600 hover:text-blue-700">
          ← 주문 목록으로
        </Link>
      </div>

      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {/* 주문 헤더 */}
        <div className="bg-gray-50 p-6 border-b">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold mb-2">주문 상세</h1>
              <div className="text-gray-600">
                주문번호: {order.order_number}
              </div>
              <div className="text-sm text-gray-500">
                주문일: {new Date(order.created_at).toLocaleString('ko-KR')}
              </div>
            </div>
            <div>
              <span className={`inline-block px-4 py-2 rounded-full text-sm font-medium ${getStatusColor(order.status)}`}>
                {order.status_display}
              </span>
            </div>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* 주문 상품 */}
          <div>
            <h2 className="text-xl font-bold mb-4">주문 상품</h2>
            <div className="space-y-3">
              {order.items && order.items.map((item) => (
                <div key={item.id} className="flex items-center space-x-4 p-4 bg-gray-50 rounded-lg">
                  {item.product?.image ? (
                    <img
                      src={getImageUrl(item.product.image)}
                      alt={item.product_name}
                      className="w-20 h-20 object-cover rounded"
                    />
                  ) : (
                    <div className="w-20 h-20 bg-gray-200 rounded flex items-center justify-center">
                      <span className="text-gray-400 text-xs">No Image</span>
                    </div>
                  )}

                  <div className="flex-grow">
                    <div className="font-semibold">{item.product_name}</div>
                    <div className="text-gray-600">
                      {Number(item.product_price).toLocaleString()}원 × {item.quantity}개
                    </div>
                  </div>

                  <div className="text-xl font-bold">
                    {Number(item.subtotal).toLocaleString()}원
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* 배송 정보 */}
          <div>
            <h2 className="text-xl font-bold mb-4">배송 정보</h2>
            <div className="bg-gray-50 p-4 rounded-lg space-y-2">
              <div className="grid grid-cols-3 gap-4">
                <div className="text-gray-600">받는 사람</div>
                <div className="col-span-2 font-medium">{order.shipping_name}</div>
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-gray-600">전화번호</div>
                <div className="col-span-2 font-medium">{order.shipping_phone}</div>
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-gray-600">주소</div>
                <div className="col-span-2 font-medium">
                  [{order.shipping_postal_code}] {order.shipping_address} {order.shipping_address_detail}
                </div>
              </div>
              {order.note && (
                <div className="grid grid-cols-3 gap-4">
                  <div className="text-gray-600">배송 메모</div>
                  <div className="col-span-2 font-medium">{order.note}</div>
                </div>
              )}
            </div>
          </div>

          {/* 결제 정보 */}
          <div>
            <h2 className="text-xl font-bold mb-4">결제 정보</h2>
            <div className="bg-gray-50 p-4 rounded-lg space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600">상품 금액</span>
                <span className="font-medium">{Number(order.total_price).toLocaleString()}원</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">배송비</span>
                <span className="font-medium">무료</span>
              </div>
              <div className="flex justify-between pt-3 border-t">
                <span className="text-xl font-bold">총 결제금액</span>
                <span className="text-2xl font-bold text-blue-600">
                  {Number(order.total_price).toLocaleString()}원
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">결제 방법</span>
                <span className="font-medium">가상 결제</span>
              </div>
              {order.paid_at && (
                <div className="flex justify-between">
                  <span className="text-gray-600">결제 완료 시간</span>
                  <span className="font-medium">
                    {new Date(order.paid_at).toLocaleString('ko-KR')}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* 액션 버튼 */}
          <div className="flex space-x-4 pt-4 border-t">
            {order.status === 'pending' && (
              <>
                <button
                  onClick={handlePayment}
                  disabled={actionLoading}
                  className="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-medium disabled:opacity-50"
                >
                  {actionLoading ? '처리 중...' : '결제하기'}
                </button>
                <button
                  onClick={handleCancel}
                  disabled={actionLoading}
                  className="flex-1 bg-red-600 hover:bg-red-700 text-white py-3 rounded-lg font-medium disabled:opacity-50"
                >
                  {actionLoading ? '처리 중...' : '주문 취소'}
                </button>
              </>
            )}

            {order.status === 'paid' && (
              <button
                onClick={handleCancel}
                disabled={actionLoading}
                className="flex-1 bg-red-600 hover:bg-red-700 text-white py-3 rounded-lg font-medium disabled:opacity-50"
              >
                {actionLoading ? '처리 중...' : '주문 취소'}
              </button>
            )}

            {(order.status === 'shipped' || order.status === 'delivered') && (
              <div className="flex-1 bg-gray-100 text-gray-600 py-3 rounded-lg font-medium text-center">
                배송 중이거나 배송 완료된 주문은 취소할 수 없습니다
              </div>
            )}

            {order.status === 'cancelled' && (
              <div className="flex-1 bg-gray-100 text-gray-600 py-3 rounded-lg font-medium text-center">
                취소된 주문입니다
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default OrderDetailPage;
