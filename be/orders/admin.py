from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """주문 아이템 인라인"""
    model = OrderItem
    extra = 0
    fields = ['product', 'product_name', 'product_price', 'quantity', 'subtotal_display']
    readonly_fields = ['subtotal_display']

    def subtotal_display(self, obj):
        if obj.pk:
            return f"₩{obj.subtotal:,.0f}"
        return "-"
    subtotal_display.short_description = '소계'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """주문 관리자 페이지"""

    list_display = [
        'order_number',
        'user',
        'status',
        'total_price_display',
        'shipping_name',
        'created_at'
    ]
    list_filter = ['status', 'created_at', 'paid_at']
    search_fields = ['order_number', 'user__email', 'shipping_name', 'shipping_phone']
    readonly_fields = ['order_number', 'created_at', 'updated_at', 'paid_at']
    list_editable = ['status']
    inlines = [OrderItemInline]

    fieldsets = (
        ('주문 정보', {
            'fields': ('order_number', 'user', 'status')
        }),
        ('배송 정보', {
            'fields': (
                'shipping_name',
                'shipping_phone',
                'shipping_address',
                'shipping_address_detail',
                'shipping_postal_code',
                'note'
            )
        }),
        ('결제 정보', {
            'fields': ('total_price', 'payment_method', 'paid_at')
        }),
        ('타임스탬프', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    ordering = ['-created_at']

    def total_price_display(self, obj):
        return f"₩{obj.total_price:,.0f}"
    total_price_display.short_description = '총 금액'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """주문 아이템 관리자 페이지"""

    list_display = ['order', 'product_name', 'product_price', 'quantity', 'subtotal_display', 'created_at']
    list_filter = ['created_at']
    search_fields = ['order__order_number', 'product_name']
    readonly_fields = ['created_at']

    def subtotal_display(self, obj):
        return f"₩{obj.subtotal:,.0f}"
    subtotal_display.short_description = '소계'
