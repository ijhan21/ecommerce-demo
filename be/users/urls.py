from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from .views import UserViewSet, LogoutView

router = DefaultRouter()
router.register('', UserViewSet, basename='user')

urlpatterns = [
    # JWT 인증 엔드포인트
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('auth/logout/', LogoutView.as_view(), name='token_blacklist'),

    # 사용자 관련 엔드포인트
    path('', include(router.urls)),
]
