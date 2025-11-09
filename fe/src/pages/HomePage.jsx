import { Link } from 'react-router-dom';
import { useAuthStore } from '../store';

const HomePage = () => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return (
    <div className="text-center py-12">
      <h1 className="text-4xl font-bold text-gray-900 mb-6">
        쇼핑몰에 오신 것을 환영합니다
      </h1>

      <p className="text-lg text-gray-600 mb-8">
        다양한 상품을 만나보세요
      </p>

      <div className="flex justify-center space-x-4">
        <Link
          to="/products"
          className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium"
        >
          상품 둘러보기
        </Link>

        {!isAuthenticated && (
          <Link
            to="/register"
            className="bg-gray-200 hover:bg-gray-300 text-gray-800 px-6 py-3 rounded-lg font-medium"
          >
            회원가입
          </Link>
        )}
      </div>

      <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-xl font-semibold mb-2">빠른 배송</h3>
          <p className="text-gray-600">주문 후 빠르게 배송해드립니다</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-xl font-semibold mb-2">안전한 결제</h3>
          <p className="text-gray-600">다양한 결제 수단을 지원합니다</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-xl font-semibold mb-2">고객 지원</h3>
          <p className="text-gray-600">언제나 친절하게 도와드립니다</p>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
