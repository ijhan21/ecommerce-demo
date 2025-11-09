from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F
from .models import Cart, CartItem
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    AddToCartSerializer,
    UpdateCartItemSerializer,
)
from products.models import Product
from config.constants import MAX_CART_ITEM_QUANTITY


class CartViewSet(viewsets.ViewSet):
    """장바구니 ViewSet"""

    permission_classes = [IsAuthenticated]

    def get_or_create_cart(self, user):
        """사용자의 장바구니 가져오기 또는 생성"""
        cart, created = Cart.objects.prefetch_related(
            'items__product__category'
        ).get_or_create(user=user)
        return cart

    def list(self, request):
        """현재 사용자의 장바구니 조회"""
        cart = self.get_or_create_cart(request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def add_item(self, request):
        """장바구니에 상품 추가"""
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        cart = self.get_or_create_cart(request.user)
        product = get_object_or_404(Product, id=product_id, is_active=True)

        # 재고 확인
        if not product.has_sufficient_stock(quantity):
            return Response(
                {
                    'detail': f'재고가 부족합니다. (현재 재고: {product.stock}개)',
                    'available_stock': product.stock
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # 이미 장바구니에 있는 상품인 경우 수량 증가
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={
                'quantity': quantity,
                'price': product.get_price  # 가격 스냅샷
            }
        )

        if not created:
            # 증가 후 총 수량 확인
            new_total_quantity = cart_item.quantity + quantity

            # 재고 확인
            if not product.has_sufficient_stock(new_total_quantity):
                return Response(
                    {
                        'detail': f'재고가 부족합니다. (현재 재고: {product.stock}개, 장바구니: {cart_item.quantity}개)',
                        'available_stock': product.stock,
                        'cart_quantity': cart_item.quantity
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 수량 검증
            if new_total_quantity > MAX_CART_ITEM_QUANTITY:
                return Response(
                    {'detail': f'장바구니 아이템의 최대 수량은 {MAX_CART_ITEM_QUANTITY}개입니다.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 기존 아이템의 수량 증가 (F() 표현식으로 race condition 방지)
            CartItem.objects.filter(id=cart_item.id).update(
                quantity=F('quantity') + quantity
            )
            # DB에서 업데이트된 값 다시 로드
            cart_item.refresh_from_db()

        # 장바구니 다시 조회 (업데이트된 아이템 포함)
        cart.refresh_from_db()
        cart_serializer = CartSerializer(cart)
        return Response(
            cart_serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    @action(detail=False, methods=['patch'], url_path='items/(?P<item_id>[^/.]+)')
    @transaction.atomic
    def update_item(self, request, item_id=None):
        """장바구니 아이템 수량 변경"""
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = self.get_or_create_cart(request.user)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

        cart_item.quantity = serializer.validated_data['quantity']
        cart_item.save()

        cart.refresh_from_db()
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)

    @action(detail=False, methods=['delete'], url_path='items/(?P<item_id>[^/.]+)')
    @transaction.atomic
    def remove_item(self, request, item_id=None):
        """장바구니에서 아이템 제거"""
        cart = self.get_or_create_cart(request.user)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()

        cart.refresh_from_db()
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)

    @action(detail=False, methods=['delete'])
    @transaction.atomic
    def clear(self, request):
        """장바구니 비우기"""
        cart = self.get_or_create_cart(request.user)
        cart.items.all().delete()

        cart.refresh_from_db()
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)
