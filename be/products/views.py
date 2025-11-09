from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import F
from .models import Category, Product, ProductImage
from .serializers import (
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ProductCreateUpdateSerializer,
    ProductImageSerializer,
)
from .filters import ProductFilter


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """카테고리 ViewSet (읽기 전용)"""

    queryset = Category.objects.filter(parent__isnull=True).prefetch_related(
        'children',
        'children__children',
        'products'
    )  # 최상위 카테고리만, N+1 쿼리 방지
    serializer_class = CategorySerializer
    lookup_field = 'slug'

    @action(detail=False, methods=['get'])
    def all(self, request):
        """모든 카테고리 (계층 구조 무시)"""
        categories = Category.objects.all().prefetch_related('children', 'products')
        serializer = self.get_serializer(categories, many=True)
        return Response(serializer.data)


class ProductViewSet(viewsets.ModelViewSet):
    """상품 ViewSet"""

    queryset = Product.objects.filter(is_active=True).select_related('category')
    serializer_class = ProductListSerializer
    lookup_field = 'slug'
    permission_classes = [IsAuthenticatedOrReadOnly]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'price', 'view_count']
    ordering = ['-created_at']

    def get_permissions(self):
        """권한 설정"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        """Queryset 설정"""
        queryset = super().get_queryset()

        # 관리자가 아닌 경우 활성화된 상품만 조회
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)

        # 상세 조회 시 추가 이미지 prefetch
        if self.action == 'retrieve':
            queryset = queryset.prefetch_related('images')

        return queryset

    def get_serializer_class(self):
        """액션별 Serializer 선택"""
        if self.action == 'retrieve':
            return ProductDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return ProductCreateUpdateSerializer
        return ProductListSerializer

    def retrieve(self, request, *args, **kwargs):
        """상품 상세 조회 (조회수 증가)"""
        instance = self.get_object()

        # 조회수 증가 (F() 사용으로 race condition 방지)
        instance.view_count = F('view_count') + 1
        instance.save(update_fields=['view_count'])
        instance.refresh_from_db()

        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """추천 상품 목록"""
        products = self.get_queryset().filter(is_featured=True)[:10]
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def popular(self, request):
        """인기 상품 목록 (조회수 기준)"""
        products = self.get_queryset().order_by('-view_count')[:10]
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """최신 상품 목록"""
        products = self.get_queryset().order_by('-created_at')[:10]
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)
