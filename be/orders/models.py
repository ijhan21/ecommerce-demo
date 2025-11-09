from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from products.models import Product
import uuid


class Order(models.Model):
    """주문"""

    STATUS_CHOICES = [
        ('pending', '결제 대기'),
        ('paid', '결제 완료'),
        ('processing', '처리 중'),
        ('shipped', '배송 중'),
        ('delivered', '배송 완료'),
        ('cancelled', '취소됨'),
    ]

    # 주문 번호 (UUID)
    order_number = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        verbose_name='주문번호'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders',
        verbose_name='주문자'
    )

    # 주문 상태
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='주문 상태'
    )

    # 배송 정보
    shipping_name = models.CharField(max_length=100, verbose_name='수령인')
    shipping_phone = models.CharField(max_length=20, verbose_name='연락처')
    shipping_address = models.CharField(max_length=255, verbose_name='배송 주소')
    shipping_address_detail = models.CharField(max_length=255, verbose_name='상세 주소')
    shipping_postal_code = models.CharField(max_length=10, verbose_name='우편번호')

    # 주문 메모
    note = models.TextField(blank=True, verbose_name='배송 메모')

    # 가격 정보 (주문 시점의 가격 저장)
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='총 금액'
    )

    # 결제 정보 (가상 결제)
    payment_method = models.CharField(
        max_length=50,
        default='virtual',
        verbose_name='결제 방법'
    )
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='결제 시각')

    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='주문일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        verbose_name = '주문'
        verbose_name_plural = '주문 목록'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"주문 {self.order_number}"


class OrderItem(models.Model):
    """주문 아이템"""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='주문'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        verbose_name='상품'
    )

    # 주문 시점의 상품 정보 저장
    product_name = models.CharField(max_length=200, verbose_name='상품명')
    product_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='상품 가격'
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='수량'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='등록일')

    class Meta:
        verbose_name = '주문 아이템'
        verbose_name_plural = '주문 아이템 목록'
        ordering = ['created_at']

    @property
    def subtotal(self):
        """소계"""
        return self.product_price * self.quantity

    def __str__(self):
        return f"{self.order.order_number} - {self.product_name}"
