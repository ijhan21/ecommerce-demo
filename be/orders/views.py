from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.throttling import UserRateThrottle
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from .models import Order, OrderItem
from .serializers import (
    OrderListSerializer,
    OrderDetailSerializer,
    OrderCreateSerializer,
)
from cart.models import Cart
from config.constants import PRICE_CHANGE_THRESHOLD_PERCENT


class OrderCreateThrottle(UserRateThrottle):
    """주문 생성 Rate Throttle"""
    rate = 'order'


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """주문 ViewSet"""

    permission_classes = [IsAuthenticated]
    lookup_field = 'order_number'

    def get_queryset(self):
        """사용자별 주문 목록 조회 (관리자는 전체 조회)"""
        from django.db.models import Count

        queryset = Order.objects.prefetch_related('items__product').annotate(
            items_count=Count('items')
        )

        if self.request.user.is_staff:
            return queryset
        return queryset.filter(user=self.request.user)

    def get_serializer_class(self):
        """액션별 Serializer 선택"""
        if self.action == 'retrieve':
            return OrderDetailSerializer
        return OrderListSerializer

    @action(detail=False, methods=['post'], throttle_classes=[OrderCreateThrottle])
    @transaction.atomic
    def create_from_cart(self, request):
        """장바구니에서 주문 생성"""
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 사용자의 장바구니 조회
        try:
            cart = Cart.objects.prefetch_related('items__product').get(user=request.user)
        except Cart.DoesNotExist:
            return Response(
                {'detail': '장바구니가 비어있습니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 장바구니 아이템 확인
        cart_items = cart.items.all()
        if not cart_items:
            return Response(
                {'detail': '장바구니가 비어있습니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 총 금액 계산
        total_price = sum(item.subtotal for item in cart_items)

        # 주문 생성
        order = Order.objects.create(
            user=request.user,
            shipping_name=serializer.validated_data['shipping_name'],
            shipping_phone=serializer.validated_data['shipping_phone'],
            shipping_address=serializer.validated_data['shipping_address'],
            shipping_address_detail=serializer.validated_data['shipping_address_detail'],
            shipping_postal_code=serializer.validated_data['shipping_postal_code'],
            note=serializer.validated_data.get('note', ''),
            payment_method=serializer.validated_data.get('payment_method', 'virtual'),
            total_price=total_price,
        )

        # 주문 아이템 생성 및 가격 검증
        order_items = []
        recalculated_total = 0

        for cart_item in cart_items:
            # 상품이 비활성화되었는지 확인
            if not cart_item.product.is_active:
                # 트랜잭션 롤백을 위해 예외 발생
                raise serializers.ValidationError({
                    'detail': f'상품 "{cart_item.product.name}"을(를) 더 이상 구매할 수 없습니다.'
                })

            # 재고 확인
            if not cart_item.product.has_sufficient_stock(cart_item.quantity):
                raise serializers.ValidationError({
                    'detail': f'상품 "{cart_item.product.name}"의 재고가 부족합니다. (현재 재고: {cart_item.product.stock}개)'
                })

            # 현재 상품 가격 확인 (가격 조작 방지)
            current_price = cart_item.product.get_price

            # 가격 변동 체크
            price_diff_percent = abs(current_price - cart_item.price) / cart_item.price * 100 if cart_item.price > 0 else 0
            if price_diff_percent > PRICE_CHANGE_THRESHOLD_PERCENT:
                raise serializers.ValidationError({
                    'detail': f'상품 "{cart_item.product.name}"의 가격이 변경되었습니다. 장바구니를 다시 확인해주세요.'
                })

            # 현재 가격으로 주문 아이템 생성 (조작 방지)
            order_items.append(OrderItem(
                order=order,
                product=cart_item.product,
                product_name=cart_item.product.name,
                product_price=current_price,  # 현재 가격 사용
                quantity=cart_item.quantity,
            ))

            recalculated_total += current_price * cart_item.quantity

        # 주문 아이템 일괄 생성
        OrderItem.objects.bulk_create(order_items)

        # 재고 감소 (F() 표현식으로 race condition 방지)
        from products.models import Product
        for cart_item in cart_items:
            Product.objects.filter(id=cart_item.product.id).update(
                stock=F('stock') - cart_item.quantity
            )

        # 주문 총액 업데이트 (재계산된 가격으로)
        order.total_price = recalculated_total
        order.save(update_fields=['total_price'])

        # 장바구니 비우기
        cart.items.all().delete()

        # 주문 상세 정보 반환
        order_serializer = OrderDetailSerializer(order)
        return Response(order_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def pay(self, request, order_number=None):
        """가상 결제 처리"""
        order = self.get_object()

        # 주문 소유자 확인
        if order.user != request.user:
            return Response(
                {'detail': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # 이미 결제된 주문인지 확인
        if order.status != 'pending':
            return Response(
                {'detail': '결제 대기 상태의 주문만 결제 가능합니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 가상 결제 처리
        order.status = 'paid'
        order.paid_at = timezone.now()
        order.save(update_fields=['status', 'paid_at'])

        order_serializer = OrderDetailSerializer(order)
        return Response(order_serializer.data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancel(self, request, order_number=None):
        """주문 취소"""
        order = self.get_object()

        # 주문 소유자 확인 (관리자는 모든 주문 취소 가능)
        if order.user != request.user and not request.user.is_staff:
            return Response(
                {'detail': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # 배송 시작된 주문은 취소 불가
        if order.status in ['shipped', 'delivered']:
            return Response(
                {'detail': '배송 중이거나 배송 완료된 주문은 취소할 수 없습니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 이미 취소된 주문인지 확인
        if order.status == 'cancelled':
            return Response(
                {'detail': '이미 취소된 주문입니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 재고 복원 (주문 취소 시)
        from products.models import Product
        for order_item in order.items.all():
            Product.objects.filter(id=order_item.product.id).update(
                stock=F('stock') + order_item.quantity
            )

        # 주문 취소
        order.status = 'cancelled'
        order.save(update_fields=['status'])

        order_serializer = OrderDetailSerializer(order)
        return Response(order_serializer.data)

    @action(detail=True, methods=['patch'])
    @transaction.atomic
    def update_status(self, request, order_number=None):
        """주문 상태 변경 (관리자 전용)"""
        # 관리자만 접근 가능
        if not request.user.is_staff:
            return Response(
                {'detail': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )

        order = self.get_object()
        new_status = request.data.get('status')

        # 유효한 상태 값인지 확인
        valid_statuses = [choice[0] for choice in Order.STATUS_CHOICES]
        if new_status not in valid_statuses:
            return Response(
                {'detail': f'유효하지 않은 상태입니다. 가능한 값: {", ".join(valid_statuses)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 상태 업데이트
        order.status = new_status
        order.save(update_fields=['status'])

        order_serializer = OrderDetailSerializer(order)
        return Response(order_serializer.data)
