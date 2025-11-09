from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from products.models import Product


class Cart(models.Model):
    """장바구니"""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cart',
        verbose_name='사용자'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        verbose_name = '장바구니'
        verbose_name_plural = '장바구니 목록'

    @property
    def total_price(self):
        """총 금액 계산"""
        return sum(item.subtotal for item in self.items.all())

    @property
    def total_items(self):
        """총 상품 수"""
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f"{self.user.email}의 장바구니"


class CartItem(models.Model):
    """장바구니 아이템"""

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='장바구니'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name='상품'
    )
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='수량'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='가격 스냅샷',
        help_text='장바구니에 추가된 시점의 가격'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='추가일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        verbose_name = '장바구니 아이템'
        verbose_name_plural = '장바구니 아이템 목록'
        unique_together = ['cart', 'product']
        ordering = ['-created_at']

    @property
    def subtotal(self):
        """소계 (스냅샷 가격 × 수량)"""
        return self.price * self.quantity

    def __str__(self):
        return f"{self.cart.user.email} - {self.product.name} ({self.quantity}개)"
