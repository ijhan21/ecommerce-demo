import django_filters
from django.db.models import Q
from .models import Product


class ProductFilter(django_filters.FilterSet):
    """상품 필터"""

    # 가격 범위 필터
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')

    # 카테고리 필터 (하위 카테고리 포함)
    category = django_filters.NumberFilter(field_name='category__id')

    # 추천 상품 필터
    is_featured = django_filters.BooleanFilter(field_name='is_featured')

    # 판매중 상품 필터
    is_active = django_filters.BooleanFilter(field_name='is_active')

    # 이름 검색
    search = django_filters.CharFilter(method='filter_search')

    class Meta:
        model = Product
        fields = ['category', 'is_featured', 'is_active']

    def filter_search(self, queryset, name, value):
        """상품명, 설명으로 검색 (Q 객체 사용으로 최적화)"""
        return queryset.filter(
            Q(name__icontains=value) | Q(description__icontains=value)
        )
