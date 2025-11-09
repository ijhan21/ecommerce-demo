from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """주문 아이템 Serializer"""

    product = ProductListSerializer(read_only=True)
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'product_name',
            'product_price',
            'quantity',
            'subtotal',
            'created_at',
        ]
        read_only_fields = ['created_at']


class OrderListSerializer(serializers.ModelSerializer):
    """주문 목록용 Serializer (간략한 정보)"""

    items_count = serializers.IntegerField(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'status',
            'status_display',
            'total_price',
            'items_count',
            'created_at',
        ]
        read_only_fields = ['order_number', 'created_at']


class OrderDetailSerializer(serializers.ModelSerializer):
    """주문 상세용 Serializer (전체 정보)"""

    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'status',
            'status_display',
            'shipping_name',
            'shipping_phone',
            'shipping_address',
            'shipping_address_detail',
            'shipping_postal_code',
            'note',
            'total_price',
            'payment_method',
            'paid_at',
            'items',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['order_number', 'total_price', 'paid_at', 'created_at', 'updated_at']


class OrderCreateSerializer(serializers.Serializer):
    """주문 생성용 Serializer"""

    shipping_name = serializers.CharField(max_length=100)
    shipping_phone = serializers.CharField(max_length=20)
    shipping_address = serializers.CharField(max_length=255)
    shipping_address_detail = serializers.CharField(max_length=255)
    shipping_postal_code = serializers.CharField(max_length=10)
    note = serializers.CharField(required=False, allow_blank=True, default='')
    payment_method = serializers.CharField(max_length=50, default='virtual')

    def validate_shipping_phone(self, value):
        """전화번호 형식 검증"""
        # 간단한 검증 (숫자와 하이픈만 허용)
        import re
        if not re.match(r'^[0-9-]+$', value):
            raise serializers.ValidationError('전화번호는 숫자와 하이픈(-)만 입력 가능합니다.')
        return value

    def validate_shipping_postal_code(self, value):
        """우편번호 형식 검증"""
        import re
        if not re.match(r'^\d{5}$', value):
            raise serializers.ValidationError('우편번호는 5자리 숫자로 입력해주세요.')
        return value
