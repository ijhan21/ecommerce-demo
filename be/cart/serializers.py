from rest_framework import serializers
from .models import Cart, CartItem
from products.serializers import ProductListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """장바구니 아이템 Serializer"""

    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = CartItem
        fields = [
            'id',
            'product',
            'product_id',
            'quantity',
            'price',
            'subtotal',
            'created_at',
        ]
        read_only_fields = ['created_at', 'price']

    def validate_product_id(self, value):
        """상품 존재 여부 검증"""
        from products.models import Product

        if not Product.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError('유효하지 않거나 판매 중지된 상품입니다.')
        return value

    def validate_quantity(self, value):
        """수량 검증"""
        if value < 1:
            raise serializers.ValidationError('수량은 1개 이상이어야 합니다.')
        if value > 999:
            raise serializers.ValidationError('수량은 999개를 초과할 수 없습니다.')
        return value


class CartSerializer(serializers.ModelSerializer):
    """장바구니 Serializer"""

    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.ReadOnlyField()
    total_items = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = [
            'id',
            'items',
            'total_price',
            'total_items',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class AddToCartSerializer(serializers.Serializer):
    """장바구니 추가용 Serializer"""

    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(default=1, min_value=1, max_value=999)

    def validate_product_id(self, value):
        """상품 존재 여부 검증"""
        from products.models import Product

        if not Product.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError('유효하지 않거나 판매 중지된 상품입니다.')
        return value


class UpdateCartItemSerializer(serializers.Serializer):
    """장바구니 아이템 수량 변경용 Serializer"""

    quantity = serializers.IntegerField(min_value=1, max_value=999)
