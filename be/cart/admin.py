from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    """장바구니 아이템 인라인"""
    model = CartItem
    extra = 0
    fields = ['product', 'quantity', 'created_at']
    readonly_fields = ['created_at']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """장바구니 관리자 페이지"""

    list_display = ['user', 'total_items', 'total_price', 'created_at', 'updated_at']
    search_fields = ['user__email', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CartItemInline]

    def total_items(self, obj):
        return obj.total_items
    total_items.short_description = '총 상품 수'

    def total_price(self, obj):
        return f"₩{obj.total_price:,.0f}"
    total_price.short_description = '총 금액'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """장바구니 아이템 관리자 페이지"""

    list_display = ['cart', 'product', 'quantity', 'subtotal_display', 'created_at']
    list_filter = ['created_at']
    search_fields = ['cart__user__email', 'product__name']
    readonly_fields = ['created_at', 'updated_at']

    def subtotal_display(self, obj):
        return f"₩{obj.subtotal:,.0f}"
    subtotal_display.short_description = '소계'
