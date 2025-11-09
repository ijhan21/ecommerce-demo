import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { productsAPI, cartAPI } from '../api';
import { useAuthStore, useCartStore } from '../store';
import { getImageUrl } from '../utils/imageUrl';

const ProductDetailPage = () => {
  const { slug } = useParams();
  const navigate = useNavigate();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const { addItem } = useCartStore();

  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [addingToCart, setAddingToCart] = useState(false);

  useEffect(() => {
    fetchProduct();
  }, [slug]);

  const fetchProduct = async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await productsAPI.getProduct(slug);
      setProduct(data);
      setLoading(false);
    } catch (err) {
      setError('상품 정보를 불러오는데 실패했습니다.');
      setLoading(false);
    }
  };

  const handleQuantityChange = (delta) => {
    const newQuantity = quantity + delta;
    if (newQuantity >= 1 && newQuantity <= 999) {
      setQuantity(newQuantity);
    }
  };

  const handleAddToCart = async () => {
    if (!isAuthenticated) {
      alert('로그인이 필요합니다.');
      navigate('/login');
      return;
    }

    setAddingToCart(true);

    try {
      await addItem(product.id, quantity);
      alert('장바구니에 추가되었습니다.');
      setQuantity(1);
    } catch (err) {
      alert('장바구니 추가에 실패했습니다.');
    } finally {
      setAddingToCart(false);
    }
  };

  const handleBuyNow = async () => {
    if (!isAuthenticated) {
      alert('로그인이 필요합니다.');
      navigate('/login');
      return;
    }

    try {
      await addItem(product.id, quantity);
      navigate('/cart');
    } catch (err) {
      alert('장바구니 추가에 실패했습니다.');
    }
  };

  if (loading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          {error || '상품을 찾을 수 없습니다.'}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 p-8">
          {/* 상품 이미지 */}
          <div>
            {product.image ? (
              <img
                src={getImageUrl(product.image)}
                alt={product.name}
                className="w-full h-96 object-cover rounded-lg"
              />
            ) : (
              <div className="w-full h-96 bg-gray-200 rounded-lg flex items-center justify-center">
                <span className="text-gray-400 text-xl">No Image</span>
              </div>
            )}

            {/* 추가 이미지가 있다면 여기에 썸네일 표시 */}
          </div>

          {/* 상품 정보 */}
          <div>
            {product.category && (
              <div className="text-sm text-gray-500 mb-2">
                {product.category.name}
              </div>
            )}

            <h1 className="text-3xl font-bold text-gray-900 mb-4">
              {product.name}
            </h1>

            {/* 가격 */}
            <div className="mb-6">
              {product.discount_price ? (
                <>
                  <div className="text-gray-400 line-through text-lg">
                    {Number(product.price).toLocaleString()}원
                  </div>
                  <div className="text-red-600 font-bold text-3xl">
                    {Number(product.discount_price).toLocaleString()}원
                  </div>
                  <div className="text-sm text-red-600 mt-1">
                    {Math.round(((product.price - product.discount_price) / product.price) * 100)}% 할인
                  </div>
                </>
              ) : (
                <div className="text-gray-900 font-bold text-3xl">
                  {Number(product.price).toLocaleString()}원
                </div>
              )}
            </div>

            {/* 상품 설명 */}
            <div className="mb-6 text-gray-600 whitespace-pre-wrap">
              {product.description}
            </div>

            {/* 수량 선택 */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                수량
              </label>
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => handleQuantityChange(-1)}
                  className="w-10 h-10 border border-gray-300 rounded hover:bg-gray-100"
                >
                  -
                </button>
                <input
                  type="number"
                  min="1"
                  max="999"
                  value={quantity}
                  onChange={(e) => setQuantity(Math.max(1, Math.min(999, parseInt(e.target.value) || 1)))}
                  className="w-20 text-center border border-gray-300 rounded px-3 py-2"
                />
                <button
                  onClick={() => handleQuantityChange(1)}
                  className="w-10 h-10 border border-gray-300 rounded hover:bg-gray-100"
                >
                  +
                </button>
              </div>
            </div>

            {/* 총 가격 */}
            <div className="mb-6 bg-gray-50 p-4 rounded">
              <div className="flex justify-between items-center">
                <span className="text-lg font-medium">총 금액</span>
                <span className="text-2xl font-bold text-blue-600">
                  {(Number(product.discount_price || product.price) * quantity).toLocaleString()}원
                </span>
              </div>
            </div>

            {/* 버튼 */}
            <div className="flex space-x-4">
              <button
                onClick={handleAddToCart}
                disabled={addingToCart || !product.is_active}
                className="flex-1 bg-gray-200 hover:bg-gray-300 text-gray-800 py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {addingToCart ? '추가 중...' : '장바구니'}
              </button>
              <button
                onClick={handleBuyNow}
                disabled={!product.is_active}
                className="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              >
                바로 구매
              </button>
            </div>

            {!product.is_active && (
              <div className="mt-4 text-center text-red-600">
                현재 판매하지 않는 상품입니다.
              </div>
            )}

            {/* 조회수 */}
            <div className="mt-4 text-sm text-gray-500">
              조회수: {product.view_count || 0}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductDetailPage;
