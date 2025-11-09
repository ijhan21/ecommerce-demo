from django.contrib import admin
from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """카테고리 관리자 페이지"""

    list_display = ['name', 'slug', 'parent', 'created_at']
    list_filter = ['parent', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']


class ProductImageInline(admin.TabularInline):
    """상품 이미지 인라인"""
    model = ProductImage
    extra = 1
    fields = ['image', 'order']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """상품 관리자 페이지"""

    list_display = [
        'name',
        'category',
        'price',
        'discount_price',
        'is_active',
        'is_featured',
        'view_count',
        'created_at'
    ]
    list_filter = ['category', 'is_active', 'is_featured', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active', 'is_featured']
    readonly_fields = ['view_count', 'created_at', 'updated_at']
    inlines = [ProductImageInline]

    fieldsets = (
        ('기본 정보', {
            'fields': ('name', 'slug', 'category', 'description')
        }),
        ('가격 정보', {
            'fields': ('price', 'discount_price')
        }),
        ('이미지', {
            'fields': ('image',)
        }),
        ('상태', {
            'fields': ('is_active', 'is_featured')
        }),
        ('통계', {
            'fields': ('view_count',)
        }),
        ('타임스탬프', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    ordering = ['-created_at']


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """상품 이미지 관리자 페이지"""

    list_display = ['product', 'order', 'created_at']
    list_filter = ['product', 'created_at']
    search_fields = ['product__name']
    ordering = ['product', 'order']
