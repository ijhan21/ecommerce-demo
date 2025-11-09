from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """커스텀 User 모델"""

    email = models.EmailField(unique=True, verbose_name='이메일')
    phone_number = models.CharField(max_length=20, blank=True, verbose_name='전화번호')

    # 주소 정보
    address = models.CharField(max_length=255, blank=True, verbose_name='주소')
    address_detail = models.CharField(max_length=255, blank=True, verbose_name='상세주소')
    postal_code = models.CharField(max_length=10, blank=True, verbose_name='우편번호')

    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='가입일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    # 이메일을 username으로 사용
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = '사용자'
        verbose_name_plural = '사용자 목록'
        ordering = ['-created_at']

    def __str__(self):
        return self.email
