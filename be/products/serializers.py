from rest_framework import serializers
from .models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    """카테고리 Serializer"""

    children = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'parent',
            'children',
            'product_count',
            'created_at',
        ]
        read_only_fields = ['slug', 'created_at']

    def get_children(self, obj):
        """하위 카테고리 목록"""
        if obj.children.exists():
            return CategorySerializer(obj.children.all(), many=True).data
        return []

    def get_product_count(self, obj):
        """카테고리별 상품 수"""
        return obj.products.filter(is_active=True).count()


class ProductImageSerializer(serializers.ModelSerializer):
    """상품 이미지 Serializer"""

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'order', 'created_at']
        read_only_fields = ['created_at']


class ProductListSerializer(serializers.ModelSerializer):
    """상품 목록용 Serializer (간략한 정보)"""

    category_name = serializers.CharField(source='category.name', read_only=True)
    discount_percentage = serializers.ReadOnlyField()
    get_price = serializers.ReadOnlyField()
    is_in_stock = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'category',
            'category_name',
            'price',
            'discount_price',
            'get_price',
            'discount_percentage',
            'image',
            'stock',
            'is_in_stock',
            'is_featured',
            'view_count',
            'created_at',
        ]
        read_only_fields = ['slug', 'view_count', 'created_at']


class ProductDetailSerializer(serializers.ModelSerializer):
    """상품 상세용 Serializer (전체 정보)"""

    category_name = serializers.CharField(source='category.name', read_only=True)
    category_info = CategorySerializer(source='category', read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    discount_percentage = serializers.ReadOnlyField()
    get_price = serializers.ReadOnlyField()
    is_in_stock = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'category',
            'category_name',
            'category_info',
            'price',
            'discount_price',
            'get_price',
            'discount_percentage',
            'image',
            'images',
            'stock',
            'is_in_stock',
            'is_active',
            'is_featured',
            'view_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['slug', 'view_count', 'created_at', 'updated_at']


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """상품 생성/수정용 Serializer (관리자용)"""

    class Meta:
        model = Product
        fields = [
            'name',
            'slug',
            'description',
            'category',
            'price',
            'discount_price',
            'image',
            'stock',
            'is_active',
            'is_featured',
        ]
        read_only_fields = ['slug']

    def validate(self, attrs):
        """할인가 검증"""
        price = attrs.get('price')
        discount_price = attrs.get('discount_price')

        if discount_price and price:
            if discount_price >= price:
                raise serializers.ValidationError({
                    'discount_price': '할인가는 정상가보다 낮아야 합니다.'
                })

        return attrs
