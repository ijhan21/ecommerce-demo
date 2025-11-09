"""
애플리케이션 전역 상수 정의
"""

# 장바구니 제약사항
MAX_CART_ITEM_QUANTITY = 999

# 주문 관련 상수
PRICE_CHANGE_THRESHOLD_PERCENT = 10  # 가격 변동 허용 임계값 (%)

# 파일 업로드 제약사항
MAX_IMAGE_SIZE_MB = 5  # 이미지 파일 최대 크기 (MB)
ALLOWED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp', 'gif']

# 주문 상태
ORDER_STATUS_PENDING = 'pending'
ORDER_STATUS_PAID = 'paid'
ORDER_STATUS_PROCESSING = 'processing'
ORDER_STATUS_SHIPPED = 'shipped'
ORDER_STATUS_DELIVERED = 'delivered'
ORDER_STATUS_CANCELLED = 'cancelled'

ORDER_STATUS_CHOICES = [
    (ORDER_STATUS_PENDING, '결제 대기'),
    (ORDER_STATUS_PAID, '결제 완료'),
    (ORDER_STATUS_PROCESSING, '처리 중'),
    (ORDER_STATUS_SHIPPED, '배송 중'),
    (ORDER_STATUS_DELIVERED, '배송 완료'),
    (ORDER_STATUS_CANCELLED, '취소'),
]
