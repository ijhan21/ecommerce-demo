from django.db import models
from django.core.validators import MinValueValidator, FileExtensionValidator
from django.core.exceptions import ValidationError
from slugify import slugify
from config.constants import MAX_IMAGE_SIZE_MB, ALLOWED_IMAGE_EXTENSIONS


def validate_image_size(image):
    """이미지 파일 크기 검증"""
    if image.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
        raise ValidationError(f'이미지 파일 크기는 {MAX_IMAGE_SIZE_MB}MB를 초과할 수 없습니다.')


class Category(models.Model):
    """상품 카테고리"""

    name = models.CharField(max_length=100, unique=True, verbose_name='카테고리명')
    slug = models.SlugField(max_length=100, unique=True, blank=True, verbose_name='슬러그')
    description = models.TextField(blank=True, verbose_name='설명')

    # 계층 구조 (optional - 하위 카테고리)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='상위 카테고리'
    )

    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        verbose_name = '카테고리'
        verbose_name_plural = '카테고리 목록'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name, allow_unicode=True)
            slug = base_slug
            counter = 1
            # 고유한 slug 생성
            while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """상품"""

    name = models.CharField(max_length=200, verbose_name='상품명')
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name='슬러그')
    description = models.TextField(verbose_name='상품 설명')

    # 카테고리
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='카테고리'
    )

    # 가격
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='가격'
    )

    # 할인가 (optional)
    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        verbose_name='할인가'
    )

    # 메인 이미지
    image = models.ImageField(
        upload_to='products/%Y/%m/%d/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_IMAGE_EXTENSIONS),
            validate_image_size,
        ],
        verbose_name='메인 이미지'
    )

    # 재고 관리
    stock = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name='재고 수량'
    )

    # 상품 상태
    is_active = models.BooleanField(default=True, verbose_name='판매중')
    is_featured = models.BooleanField(default=False, verbose_name='추천상품')

    # 조회수
    view_count = models.PositiveIntegerField(default=0, verbose_name='조회수')

    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='등록일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        verbose_name = '상품'
        verbose_name_plural = '상품 목록'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['-view_count']),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name, allow_unicode=True)
            slug = base_slug
            counter = 1
            # 고유한 slug 생성
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def get_price(self):
        """실제 판매 가격 (할인가 우선)"""
        return self.discount_price if self.discount_price else self.price

    @property
    def discount_percentage(self):
        """할인율 계산"""
        if self.discount_price and self.discount_price < self.price:
            return int((1 - self.discount_price / self.price) * 100)
        return 0

    @property
    def is_in_stock(self):
        """재고 있는지 확인"""
        return self.stock > 0

    def has_sufficient_stock(self, quantity):
        """충분한 재고가 있는지 확인"""
        return self.stock >= quantity

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """상품 추가 이미지"""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='상품'
    )
    image = models.ImageField(
        upload_to='products/%Y/%m/%d/',
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_IMAGE_EXTENSIONS),
            validate_image_size,
        ],
        verbose_name='이미지'
    )
    order = models.PositiveIntegerField(default=0, verbose_name='정렬순서')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='등록일')

    class Meta:
        verbose_name = '상품 이미지'
        verbose_name_plural = '상품 이미지 목록'
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.product.name} - 이미지 {self.order}"
